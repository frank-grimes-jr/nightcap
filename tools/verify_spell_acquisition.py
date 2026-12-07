"""Read-only verification of existing, current-era class-hub acquisition paths.

Absence from the hub is not proof of a missing spell. This checks the approved
stock pool and THJ rows already listed there, not every low-level spell in PEQ.
The capture cannot prove client purchase/scribing or dynamic zone state.
"""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
CLASSES = 'WAR CLR PAL RNG SHD DRU MNK BRD ROG SHM NEC WIZ MAG ENC BST BER'.split()
GATES = {'min_expansion', 'max_expansion', 'content_flags', 'content_flags_disabled'}
FIELDS = {
    'spells': {'id', 'name'},
    'scrolls': {'id', 'scrolleffect', 'itemtype', 'classes'},
    'merchants': GATES | {'merchantid', 'slot', 'item', 'min_status', 'max_status',
        'probability', 'bucket_name', 'level_required', 'faction_required', 'classes_required'},
    'npcs': {'id', 'merchant_id', 'class'},
    'spawnentry': GATES | {'npcID', 'spawngroupID', 'chance', 'min_time', 'max_time', 'condition_value_filter'},
    'spawn2': GATES | {'id', 'spawngroupID', 'version', '_condition', 'cond_value', 'zone'},
}


def validate_data(data):
    for table, fields in FIELDS.items():
        rows = data.get(table)
        if not isinstance(rows, list) or not rows:
            raise ValueError(f'Missing or empty capture table: {table}')
        for row in rows:
            if not isinstance(row, dict) or not fields <= row.keys():
                raise ValueError(f'Incomplete capture row: {table}')
            text_fields = {'name', 'zone', 'content_flags', 'content_flags_disabled', 'bucket_name'}
            for field in fields - text_fields:
                if type(row[field]) is not int:
                    raise ValueError(f'Invalid numeric capture field: {table}.{field}')
        if 'id' in fields and len({r['id'] for r in rows}) != len(rows):
            raise ValueError(f'Duplicate capture identity: {table}')


def parse_catalog(text):
    rows = re.findall(r'\{(\d+), \{([\d,]+)\}\}', text)
    levels = {int(i): list(map(int, v.split(','))) for i, v in rows}
    if len(levels) < 10000 or len(levels) != len(rows) or any(
            len(v) != 16 or any(not 0 <= n <= 255 for n in v) for v in levels.values()):
        raise ValueError('Incomplete or malformed original class catalog')
    return levels


def ungated(row, expansion):
    return (row['min_expansion'] == -1 or 0 <= row['min_expansion'] <= expansion) and (
        row['max_expansion'] == -1 or row['max_expansion'] >= expansion) and not (
        row['content_flags'] or row['content_flags_disabled'])


def verify_context(context, era):
    if not isinstance(context, dict) or not context.get('zones') or not context.get('rules'):
        raise ValueError('Missing public era/zone context')
    zones = [z for z in context['zones'] if z['short_name'] == 'ecommons' and z['version'] == 0]
    if len(zones) != 1:
        raise ValueError('Missing or ambiguous East Commonlands zone')
    zone = zones[0]
    needed = GATES | {'min_status', 'min_level', 'max_level', 'expansion', 'flag_needed', 'ruleset'}
    if not needed <= zone.keys():
        raise ValueError('Incomplete East Commonlands zone gates')
    if (not ungated(zone, era['expansion']) or zone['min_status'] > 0
            or zone['min_level'] > 1 or zone['max_level'] < era['max_level']
            or zone['expansion'] > era['expansion'] or zone['flag_needed']):
        raise ValueError('East Commonlands is not an unrestricted current-era hub')
    # apply-era.ps1 owns default ruleset 1; zero zone assignment inherits it.
    ruleset = zone['ruleset'] or 1
    for name, expected in [('Expansion:CurrentExpansion', era['expansion']),
                           ('Character:MaxLevel', era['max_level'])]:
        defaults = [r for r in context['rules'] if r['ruleset_id'] == 1 and r['rule_name'] == name]
        overrides = [r for r in context['rules'] if r['ruleset_id'] == ruleset and r['rule_name'] == name]
        effective = overrides or defaults
        if len(effective) != 1 or effective[0]['rule_value'] != str(expected):
            raise ValueError(f'Effective hub rule differs from era: {name}')
    return dict(zone='ecommons', zone_id=zone['id'], ruleset=ruleset,
        expansion=era['expansion'], max_level=era['max_level'])


def verify(data, catalog, matrix, stock, policy, era, context):
    validate_data(data)
    levels = parse_catalog(catalog)
    if policy['expansion'] != era['expansion'] or policy['max_level'] != era['max_level']:
        raise ValueError('Hub catalog requires review for requested era')
    cap, expansion = era['max_level'], era['expansion']
    if cap != 50 or expansion != 0:
        raise ValueError('Only the reviewed Classic hub policy is supported')
    verified_context = verify_context(context, era)
    if {r['merchant_id'] for r in policy['merchants']} != set(range(99300, 99316)):
        raise ValueError('Incomplete class merchant policy')
    if {r['class_name'] for r in matrix} != set(CLASSES):
        raise ValueError('Comparison matrix must cover all sixteen classes')
    spells = {r['id']: r for r in data['spells']}
    items = {r['id']: r for r in data['scrolls']}
    listings = defaultdict(list)
    for row in data['merchants']:
        listings[row['merchantid'], row['item']].append(row)
    requests = defaultdict(set)
    # Approved item identities remain obligations even if their merchant row vanished.
    if not stock.get('stock'):
        raise ValueError('Missing approved stock pool')
    for item in stock['stock']:
        if item['original_class_levels'] != levels.get(item['spell_id']):
            raise ValueError(f'Approved stock/catalog drift: {item["item_id"]}')
        for c, level in enumerate(item['original_class_levels'], 1):
            if 1 <= level <= cap:
                requests[c, item['spell_id'], item['item_id']].add('approved_stock')
    thj_pairs = set()
    for row in matrix:
        c, ident = CLASSES.index(row['class_name']) + 1, int(row['id'])
        level = levels.get(ident, [255] * 16)[c - 1]
        if 1 <= level <= cap:
            books = [i for i in items.values() if i['scrolleffect'] == ident and listings[99299 + c, i['id']]]
            for book in books:
                requests[c, ident, book['id']].add('thj_existing_hub')
                thj_pairs.add((c, ident))
    unreviewed = []
    for row in data['merchants']:
        if 99300 <= row['merchantid'] <= 99315:
            c = row['merchantid'] - 99299
            book = items.get(row['item'])
            ident = book['scrolleffect'] if book else None
            level = levels.get(ident, [255] * 16)[c - 1]
            if 1 <= level <= cap:
                requests[c, ident, row['item']].add('current_hub')
            else:
                unreviewed.append(dict(merchant=row['merchantid'], slot=row['slot'],
                    item=row['item'], spell=ident, canonical_level=level,
                    reason='Not in canonical current-level class pool; review custom access separately'))
    rows = []
    for (c, ident, item_id), sources in sorted(requests.items()):
        level, merchant, bit = levels[ident][c - 1], 99299 + c, 1 << (c - 1)
        reasons = []
        item = items.get(item_id)
        if ident not in spells:
            reasons.append('missing_spell_definition')
        if not item or item['itemtype'] != 20 or item['scrolleffect'] != ident or not item['classes'] & bit:
            reasons.append('missing_or_ineligible_scroll')
        valid_listings = [m for m in listings[merchant, item_id] if ungated(m, expansion)
            and m['min_status'] <= 0 <= m['max_status'] and m['probability'] == 100
            and not m['bucket_name'] and m['level_required'] <= level
            and m['faction_required'] <= -100 and m['classes_required'] & bit]
        if not valid_listings:
            reasons.append('no_unrestricted_listing')
        npcs = {n['id'] for n in data['npcs'] if n['merchant_id'] == merchant and n['class'] == 41}
        entries = [e for e in data['spawnentry'] if e['npcID'] in npcs
            and ungated(e, expansion) and e['chance'] == 100 and e['min_time'] == e['max_time'] == 0
            and e['condition_value_filter'] == 1]
        groups = {e['spawngroupID'] for e in entries}
        # Ambiguous groups with another possible NPC are not unconditional evidence.
        groups = {g for g in groups if all(e in entries for e in data['spawnentry'] if e['spawngroupID'] == g)}
        spawns = [s for s in data['spawn2'] if s['spawngroupID'] in groups and ungated(s, expansion)
            and s['zone'] == 'ecommons' and s['version'] == 0 and s['_condition'] == 0]
        if not spawns:
            reasons.append('no_unconditional_ecommons_spawn')
        rows.append(dict(class_name=CLASSES[c - 1], spell=ident,
            name=spells.get(ident, {}).get('name'), level=level, scroll=item_id,
            merchant=merchant, sources=sorted(sources), passed=not reasons, reasons=reasons,
            slots=sorted(m['slot'] for m in valid_listings), spawn_ids=sorted(s['id'] for s in spawns)))
    return dict(status='PASS' if not unreviewed and all(r['passed'] for r in rows) else 'REVIEW',
        scope='Static existing Classic hub paths; not player purchase, scribing or casting acceptance',
        thj_class_spell_pairs=len(thj_pairs), checked_class_item_pairs=len(rows),
        classes=dict(Counter(r['class_name'] for r in rows)), rows=rows,
        failures=[r for r in rows if not r['passed']], unreviewed_hub_entries=unreviewed,
        verified_context=verified_context,
        limitations=['Nonhub acquisitions and undocumented spells require separate review.',
            'Capture omits runtime dynamic spawn state and client behavior.',
            'Independent SELECTs do not form a locked multi-table snapshot.'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', type=Path, required=True)
    parser.add_argument('--matrix', type=Path, required=True)
    parser.add_argument('--context', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    source = json.loads(args.capture.read_bytes())
    if source.get('spawnentry_scope') != 'all_entries_in_merchant_groups':
        raise ValueError('Capture must include competing nonmerchant spawn-group entries')
    context = json.loads(args.context.read_bytes())
    if context['environment'] != source['environment']:
        raise ValueError('Capture/context environments differ')
    with args.matrix.open(encoding='utf8', newline='') as handle:
        matrix = list(csv.DictReader(handle))
    catalog = ROOT / 'server-mods/code/common/spell_class_catalog.h'
    stock = ROOT / 'docs/pok/hub-stock-audit.json'
    policy = ROOT / 'docs/pok/catalog-policy.json'
    era = ROOT / 'era.json'
    report = verify(source['data'], catalog.read_text(), matrix,
        json.loads(stock.read_bytes()), json.loads(policy.read_bytes()), json.loads(era.read_bytes()), context['data'])
    report.update(environment=source['environment'], captured_utc=source['captured_utc'],
        sha256={name: hashlib.sha256(path.read_bytes()).hexdigest() for name, path in
            [('capture', args.capture), ('matrix', args.matrix), ('catalog', catalog),
             ('stock', stock), ('policy', policy), ('era', era), ('context', args.context)]})
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf8')
    print(json.dumps({k: report[k] for k in ('status', 'environment', 'thj_class_spell_pairs', 'checked_class_item_pairs', 'classes')}))
    print(json.dumps(dict(failures=len(report['failures']))))
    if report['status'] != 'PASS':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
