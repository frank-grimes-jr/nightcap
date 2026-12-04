"""Deterministic, offline Classic stock proposal. No database/runtime writes."""
import collections
import gzip
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import starter_retune
import thj_stock_scaling as stock_model

FIELDS = ('hp', 'mana', 'healamt', 'spelldmg', 'heroic_str')
LABELS = ('', ' (Polished)', ' (Exalted)', ' (Ascended)')


def flags(value):
    return {v.strip() for v in (value or '').split(',') if v.strip()}


def gate(row, enabled, prefix=''):
    minimum, maximum = int(row[prefix+'min_expansion']), int(row[prefix+'max_expansion'])
    return (minimum in (-1,0) and maximum >= -1 and
            flags(row[prefix+'content_flags']) <= enabled and
            not (flags(row[prefix+'content_flags_disabled']) & enabled))


def route_reason(row, zones, enabled, player_level=None):
    if row['zone'] not in zones:
        return 'missing zone'
    zone = zones[row['zone']]
    if row['zone'] in ('cshome','arena','tutoriala','tutorialb','shadowrest'):
        return 'service or tutorial zone'
    if zone['expansion'] != 0 or zone['version'] != 0 or zone['min_status'] > 0:
        return 'nonpublic or nonclassic zone'
    if not gate(zone, enabled) or not all(gate(row, enabled, p+'_') for p in ('s','e','lt','ld','l')):
        return 'era or content flag gate'
    if any(row[k] <= 0 for k in ('chance','probability','spawn_chance','lt_multiplier','ld_multiplier')):
        return 'nonpositive route probability'
    if row['condition']:
        return 'unverified spawn condition'
    minimum, maximum = row['trivial_min_level'], row['trivial_max_level']
    if minimum < 0 or maximum < 0 or minimum > 50 or (maximum and maximum < max(1,minimum)):
        return 'player loot level gate'
    if player_level is not None and (player_level < max(1,minimum) or (maximum and player_level > maximum)):
        return 'player loot level gate'
    if not 1 <= row['npc_level'] <= 65:
        return 'source level outside reviewed range'
    if 'fabled' in row['npc_name'].lower():
        return 'fabled source'
    if ((row['npc_min_level'] and row['npc_level'] < row['npc_min_level']) or
            (row['npc_max_level'] and row['npc_level'] > row['npc_max_level'])):
        return 'NPC loot level gate'
    return None


def changes(base, row, tier, source_level):
    """Only increase bounded authored fields; leave higher/negative values intact."""
    result = {}
    for field, primary in (('healamt','awis'), ('spelldmg','aint')):
        value = int(base[primary])
        if value > 0 and int(row[field]) >= 0:
            floor = (5 if value < 5 else 10 if value < 10 else 15) + 5*tier
            if row[field] < floor:
                result[field] = floor
    pool = (10 if source_level <= 25 else 20 if source_level <= 40 else 30) + 10*tier
    if max(base['awis'], base['aint']) > 0 and base['mana'] == 0 and row['mana'] == 0:
        result['mana'] = pool
    if (base['asta'] >= 3 or base['ac'] >= 8) and base['hp'] == 0 and row['hp'] == 0:
        result['hp'] = pool
    heroic = int(row['heroic_str'])
    # Native option D: reward original strength-bearing stock equipment without
    # multiplying Monk skills or changing weapon damage/delay. Negative values
    # remain intentional penalties; stronger existing heroics are preserved.
    if int(base.get('astr', 0)) >= 5 and heroic >= 0:
        floor = (5, 5, 10, 10)[tier]
        if heroic < floor:
            result['heroic_str'] = floor
    if tier == 3 and 5 <= heroic < 20 and heroic % 5:
        result['heroic_str'] = max(result.get('heroic_str', heroic), ((heroic+4)//5)*5)
    # Friendly authored values on verified stock only. This final rounding adds
    # at most four to any positive value after the role floor, never reduces it.
    for field in ('hp','mana','healamt','spelldmg'):
        value=result.get(field,row[field])
        if value > 0 and value % 5:
            result[field]=((value+4)//5)*5
    for field, value in result.items():
        low, high = stock_model.bounds(field)
        if not low <= value <= high or value < row[field] or value % 5:
            raise ValueError(f'Invalid authored target: {row["id"]}/{field}')
    return result


def generate(data, extra=None, acquisition=None):
    items = {int(r['id']): r for r in data['items']}
    if len(items) != len(data['items']):
        raise ValueError('Duplicate item IDs')
    roster=json.loads((ROOT/'docs/items/classic-equipment-paths/policy.json').read_bytes())['families']
    extra_ids=set()
    verified={}
    if extra is not None:
        if len({r['id'] for r in extra['items']})!=len(extra['items']):raise ValueError('Duplicate extra item IDs')
        for row in extra['items']:
            if row['id'] in items and items[row['id']]!=row:raise ValueError('Conflicting current item captures')
            items[row['id']]=row
        extra_ids={int(k) for k,v in roster.items() if v['category'] in ('crafted_armor','crafted_jewelry','class_quest','ro_quest')}
        for key,entry in (acquisition or {}).get('families',{}).items():
            if int(key) in extra_ids and entry.get('acquisition_verified') is True and entry.get('category')==roster[key]['category']:
                verified[int(key)]=entry
    zones = {r['short_name']: r for r in data['zones']}
    enabled = {r['flag_name'] for r in data['content_flags'] if r['enabled']}
    routes = collections.defaultdict(list)
    rejected_routes = collections.Counter()
    for row in data['routes']:
        reason = route_reason(row, zones, enabled)
        if reason:
            rejected_routes[reason] += 1
        else:
            routes[row['item']].append(row)
    stock = stock_model.stock()
    excluded = []
    included = []
    policy, before, after, provenance = {}, {}, {}, {}
    for ident in sorted({r['item'] for r in data['routes']}|extra_ids):
        reason = None
        if ident not in routes and ident not in verified:
            reason = 'missing current crafted or quest acquisition proof' if ident in extra_ids else 'no verified Classic route'
        elif ident not in stock:
            reason = 'not pinned stock'
        elif ident in starter_retune.APPROVED_IDS or ident in stock_model.EPICS:
            reason = 'protected starter or epic family'
        elif ident not in items:
            reason = 'missing Normal row'
        else:
            base, normal = stock[ident], items[ident]
            family = [items.get(ident+200000*t) for t in range(4)]
            if normal['Name'] != base['Name'] or any(r is None or r['Name'] != base['Name']+LABELS[t] for t,r in enumerate(family)):
                reason = 'missing or malformed family identity'
            elif 'fabled' in normal['Name'].lower():
                reason = 'fabled item family'
            elif any(r['reqlevel'] > 50 or r['minstatus'] > 0 for r in family):
                reason = 'item level or status gate'
            elif any(r['itemclass'] != 0 or r['augtype'] != 0 or r['itemtype'] == 54 or r['slots'] <= 0 for r in family):
                reason = 'not ordinary wearable equipment'
            elif any(r['slots'] != normal['slots'] or r['classes'] != normal['classes'] for r in family):
                reason = 'family equipment restriction drift'
            elif any(int(normal[f]) != int(base[f]) for f in stock_model.FIELDS):
                reason = 'Normal numeric drift'
            else:
                try:
                    if any(int(family[t][f]) != int(v) for t in (1,2,3) for f,v in stock_model.tier_target(base,t).items()):
                        reason = 'quality numeric drift'
                except ValueError:
                    reason = 'stock model outside native bounds'
        if reason:
            excluded.append({'base_id':ident, 'reason':reason})
            continue
        included.append(ident)
        source = min(routes[ident], key=lambda r:(r['npc_level'], r['zone'], r['npc'], json.dumps(r,sort_keys=True))) if ident in routes else None
        categories=(['stock_drop'] if source else [])+([roster[str(ident)]['category']] if ident in verified else [])
        if ident in verified and (source is None or source['npc_level']>25):
            source={'kind':'verified crafted or quest acquisition','npc_level':25,'proof':verified[ident]}
        for tier, row in enumerate(family):
            delta = changes(base, row, tier, source['npc_level'])
            if not delta:
                continue
            key = str(row['id'])
            policy[key] = delta
            before[key] = dict(row)
            after[key] = dict(row, **delta)
            assert {f for f in row if row[f] != after[key][f]} == set(delta)
            provenance[key] = {'base_id':ident,'quality':tier,'source':source,'acquisition_categories':categories}
    result = {'status':'candidate; not deployed', 'captured_utc':data['captured_utc'],
              'fields':list(FIELDS), 'policy':policy, 'before':before, 'after':after,
              'provenance':provenance, 'included_families':included, 'excluded_families':excluded}
    summary = {'status':result['status'], 'eligible_families':len(included),
               'changed_families':len({v['base_id'] for v in provenance.values()}),
               'changed_definitions':len(policy),
               'changed_fields':dict(sorted(collections.Counter(f for d in policy.values() for f in d).items())),
               'family_exclusions':dict(sorted(collections.Counter(r['reason'] for r in excluded).items())),
               'route_exclusions':dict(sorted(rejected_routes.items()))}
    summary['changed_families_by_category']={category:len({v['base_id'] for v in provenance.values() if category in v['acquisition_categories']}) for category in ('stock_drop','crafted_armor','crafted_jewelry','class_quest','ro_quest')}
    return result, summary


def encoded(value):
    return (json.dumps(value,sort_keys=True,indent=2,ensure_ascii=False)+'\n').encode('utf-8')


def main():
    capture = HERE/'production.json.gz'
    extra_path=HERE/'equipment-paths.json.gz';review_path=HERE/'equipment-paths-review.json'
    extra=json.loads(gzip.decompress(extra_path.read_bytes()));review=json.loads(review_path.read_bytes())
    for path in (extra_path,capture,HERE/'equipment-path-routes.json.gz'):
        if review.get('source_sha256',{}).get(path.relative_to(ROOT).as_posix())!=hashlib.sha256(path.read_bytes()).hexdigest():
            raise ValueError('Current acquisition proof fingerprint missing or stale: '+path.name)
    result, summary = generate(json.loads(gzip.decompress(capture.read_bytes())),extra,review)
    sources = [capture, Path(__file__), ROOT/'tools/thj_stock_scaling.py', ROOT/'tools/starter_retune.py',
               ROOT/'tools/thj_item_parity.py', ROOT/'tools/fixtures/thj-stock-equipment.json.gz',
               ROOT/'config/thj-item-parity.json', ROOT/'docs/items/stock-worn-atk/worksheet-check.csv',
               extra_path,review_path,HERE/'equipment-path-routes.json.gz',ROOT/'docs/items/classic-equipment-paths/policy.json']
    summary['source_sha256'] = {p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    raw = encoded(result)
    summary['policy_sha256'] = hashlib.sha256(raw).hexdigest()
    (HERE/'item-policy.json').write_bytes(raw)
    (HERE/'item-policy-summary.json').write_bytes(encoded(summary))
    print(json.dumps({k:v for k,v in summary.items() if k != 'source_sha256'},sort_keys=True))


if __name__ == '__main__':
    main()
