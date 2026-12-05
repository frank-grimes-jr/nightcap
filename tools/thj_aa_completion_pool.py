"""Build the THJ AA rank pool from the archived builder and Nightcap catalog."""
import argparse
from collections import Counter
from copy import deepcopy
import gzip
import json
from pathlib import Path

from aa_tbs_policy import compile_policy, header
from wpm_migration import migration

ROOT = Path(__file__).resolve().parents[1]
RELEASE = ROOT / 'docs/releases/thj-aa-completion'
BASE = ROOT / 'tools/fixtures/aa-thj-behaviors-catalog.json.gz'
FIXTURE = 'tools/fixtures/thj-aa-completion-catalog.json.gz'
ARCHIVE = ROOT / 'docs/releases/thj-all-class-aa-20261019/thj-ranks.json'
CUSTOM = ROOT / 'config/thj-aa-custom-catalog.json'
CORE = {
    32, 47, 57, 68, 133, 151, 157, 180, 200, 201, 218, 249, 267, 282,
    300, 308, 334, 376, 415, 446, 452, 516, 548, 555, 612, 614, 616,
    625, 676, 697, 710, 963, 967, 1240, 2202, 3818, 3837, 6000, 6001,
    6002, 8506, 11080,
}
GLYPHS = {585, 586, 587, 588, 589, 5000, 5002, 5003, 5004, 7016, 7017, 7018, 7019}
GRANTS = {182, 453, 466, *range(471, 488), 511, 575, 600, 2000, 3203, 3204,
          3205, 3208, 3209, 3210, 3218, 3219, 8081, 8130}
CUSTOM_CAPS = {16001: 1, 17785: 1, 17786: 5, 30203: 1, 30204: 3}
ALIAS_CAPS = {30: 6, 150: 6, 310: 6, 311: 6}
FURY_RANKS = ((113, 114, 115, 443, 444, 445), (937, 938, 939, 946, 947, 948),
              (940, 941, 942, 949, 950, 951))
# Additional archived class eligibility, in the database mask convention.
# The Enchanter Pet Discipline and Wizard Destructive Fury variants already
# cover those classes through their own earned identities.
CLASS_ADDITIONS = {78: 1, 125: 32, 176: 32, 210: 128, 250: 32 | 128,
                   271: 256, 341: 4 | 8 | 16 | 64 | 128 | 256 | 16384, 364: 32,
                   434: 1 | 64 | 32768, 1200: 32, 1215: 32, 1405: 16384,
                   1433: 128, 1664: 1024 | 2048 | 4096 | 8192,
                   2066: 1024 | 16384, 3512: 32, 3818: 32, 8325: 32768,
                   9503: 16384}
KEYS = {'aa_ability': ('id',), 'aa_ranks': ('id',),
        'aa_rank_effects': ('rank_id', 'slot'), 'aa_rank_prereqs': ('rank_id', 'aa_id')}


def key(row, fields):
    return tuple(row[field] for field in fields)


def core_catalog(before, archive):
    tables = deepcopy(before)
    abilities = {a['id']: a for a in tables['aa_ability']}
    ranks = {r['id']: r for r in tables['aa_ranks']}
    effects = {(e['rank_id'], e['effect_id']): e for e in tables['aa_rank_effects']}
    for family, additional in CLASS_ADDITIONS.items():
        assert not (abilities[family]['classes'] & additional)
        abilities[family]['classes'] |= additional
    # All three legal Combat Fury identities deliver the same all-skill bonus.
    # Preserve the stronger 40/75 early native values on previously legal ranks.
    # Native rank costs and links remain unchanged.
    fury = {rid: value for chain in FURY_RANKS for rid, value in zip(chain, (15, 40, 75, 146, 172, 198))}
    selected_fury = []
    for effect in tables['aa_rank_effects']:
        if effect['rank_id'] in fury:
            assert effect['effect_id'] == 169
            if effect['slot'] != 1:
                continue
            effect.update(base1=fury[effect['rank_id']], base2=-1)
        selected_fury.append(effect)
    tables['aa_rank_effects'] = selected_fury
    # The disabled THJ Bard/Beastlord chain has its own original rank identities.
    assert abilities[3837]['classes'] == 16512 and not abilities[3837]['enabled']
    abilities[3837]['enabled'] = 1
    # Preserve every existing ordinal. The builder labels its last LoH row
    # rank 17; apply its spell to the twelfth available rank without splicing
    # existing ranks out of the chain or stranding previously saved players.
    assert archive[6001]['ranks'][-1]['id'] == 7340 and ranks[7340]['spell'] == 16028
    ranks[7861]['spell'] = ranks[7340]['spell']
    # The first three Hunter ranks are already legal at zero cost. Only price
    # newly opened ranks, with the published 1/2/3/4/5 point progression.
    for rank in archive[6002]['ranks'][3:]:
        ranks[rank['id']]['cost'] = rank['cost']
    for rid in (4916, 4917):
        ranks[rid]['recast_time'] = ranks[4915]['recast_time']
    # Preserve the original IDs, cumulative effect values and 100-point tails.
    for rank in archive[334]['ranks'][13:]:
        rid, ordinal = rank['id'], rank['ordinal']
        prev = archive[334]['ranks'][ordinal-2]['id']
        assert rid not in ranks and ranks[prev]['next_id'] not in ranks
        ranks[prev]['next_id'] = rid
        ranks[rid] = dict(ranks[13894], id=rid, prev_id=prev, next_id=-1, cost=rank['cost'])
        tables['aa_ranks'].append(ranks[rid])
        tables['aa_rank_effects'].append(dict(effects[13894, 327], rank_id=rid, base1=ordinal))
    for rank in archive[516]['ranks']:
        focus = effects[rank['id'], 142]
        assert focus['base1'] == 60
        focus['base1'] = 30
    for family, effect, levels in (
        (218, 346, [50, 52, 54, 56, 58, 60, 62]),
        (555, 345, [48, 50, 52, 54, 56, 58, 60, 62]),
    ):
        for rank, level in zip(archive[family]['ranks'], levels):
            effects[rank['id'], effect]['base1'] = level
    selected = {rank['id'] for family in CORE for rank in archive[family]['ranks']}
    kept = []
    for dep in tables['aa_rank_prereqs']:
        if dep['rank_id'] in selected:
            if dep['aa_id'] in (1685, 982):
                # Alaran language and the absent Hastened Feral Attacks line.
                # Frenzied Swipes still requires Feral Swipe.
                continue
            if dep['aa_id'] in (391, 398):
                dep['points'] = min(dep['points'], archive[dep['aa_id']]['rank_count'])
        kept.append(dep)
    tables['aa_rank_prereqs'] = kept
    return tables


def build():
    before = json.loads(gzip.decompress(BASE.read_bytes()))
    prev = json.loads((RELEASE / 'policy-before.json').read_text())
    archive = {r['id']: r for r in json.loads(ARCHIVE.read_text())['abilities']}
    core = core_catalog(before, archive)
    tables = deepcopy(core)
    custom = json.loads(CUSTOM.read_text())
    for table, fields in KEYS.items():
        existing = {key(row, fields) for row in tables[table]}
        for row in custom.get(table, []):
            ident = key(row, fields)
            if ident in existing:
                raise ValueError(f'Conflicting custom {table} record {ident}')
            existing.add(ident)
            tables[table].append(row)
        tables[table].sort(key=lambda row: key(row, fields))
    policy = deepcopy(prev)
    requested = {family: archive[family]['rank_count'] for family in CORE | GLYPHS | GRANTS}
    requested.update(CUSTOM_CAPS)
    requested.update(ALIAS_CAPS)
    policy.update(id='thj-aa-completion', catalog=FIXTURE,
                  notes='THJ AA completion candidate. See docs/releases/thj-aa-completion.',
                  charged_exceptions=sorted(GLYPHS), grant_only_exceptions=sorted(GRANTS),
                  minimum_levels={'16001': 50})
    policy['deferred_abilities'] = sorted(set(prev['deferred_abilities']) - requested.keys())
    policy['rank_caps'].update({str(f): cap for f, cap in requested.items()})
    policy['later_exceptions'] = sorted(set(prev['later_exceptions']) | requested.keys())
    old = Counter(r['ability_id'] for r in compile_policy(before, prev))
    provisional = Counter(r['ability_id'] for r in compile_policy(tables, policy))
    for family, depth in provisional.items():
        if family not in requested and depth != old[family]:
            policy['rank_caps'][str(family)] = old[family]
    rows = compile_policy(tables, policy)
    actual = Counter(r['ability_id'] for r in rows)
    for family, cap in requested.items():
        if actual[family] != cap:
            raise ValueError(f'Family {family} resolved {actual[family]} of {cap}')
    if any(actual[f] != old[f] for f in (actual.keys() | old.keys()) - requested.keys()):
        raise ValueError('Unreviewed family changed')
    policy['later_exceptions'] = sorted({row['ability_id'] for row in rows
                                         if row['expansion'] > policy['expansion_max']})
    policy['rank_caps'] = dict(sorted(policy['rank_caps'].items(), key=lambda pair: int(pair[0])))
    return before, core, tables, policy


def groups(before, after):
    changes = []
    for table, fields in KEYS.items():
        old = {key(r, fields): r for r in before[table]}
        new = {key(r, fields): r for r in after[table]}
        for ident in sorted(old.keys() | new.keys()):
            if old.get(ident) != new.get(ident):
                changes.append(dict(table=table, key=dict(zip(fields, ident)),
                                    before=[old[ident]] if ident in old else [],
                                    after=[new[ident]] if ident in new else []))
    return changes


def outputs():
    before, core, tables, policy = build()
    delta = groups(before, core)
    # Later Volatile Mana Blaze ranks have the same ten-tick shared immunity.
    # Only the native formula field differs from the released rank-one contract.
    for sid in (11069, 11070):
        pre = dict(id=sid, buffdurationformula=3, buffduration=10)
        delta.append(dict(table='spells_new', key={'id': sid}, before=[pre],
                          after=[dict(pre, buffdurationformula=4)]))
    forward = 'DROP PROCEDURE IF EXISTS nightcap_thj_aa_pool;\n' + migration(delta, 'nightcap_thj_aa_pool')
    # A legacy account that already holds unpaid high Hunter ranks needs its
    # historical spend reviewed before introducing nonzero refund values.
    guard = """ IF EXISTS (SELECT 1 FROM aa_ability WHERE first_rank_id BETWEEN 18978 AND 18989)
 OR EXISTS (SELECT 1 FROM aa_ranks WHERE (prev_id BETWEEN 18978 AND 18989 OR next_id BETWEEN 18978 AND 18989)
 AND id<>13894 AND id NOT BETWEEN 18978 AND 18989)
 OR EXISTS (SELECT 1 FROM aa_rank_effects WHERE rank_id BETWEEN 18978 AND 18989 AND slot<>1)
 OR EXISTS (SELECT 1 FROM aa_rank_prereqs WHERE rank_id BETWEEN 18978 AND 18989)
 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Unexpected Mystical Attuning rank reference'; END IF;
 IF EXISTS (SELECT 1 FROM aa_ranks WHERE id=6549 AND cost=0)
 AND EXISTS (SELECT 1 FROM character_alternate_abilities WHERE aa_id=6546 AND aa_value>3)
 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Existing unpriced Hunter ranks require ownership reconciliation'; END IF;"""
    forward = forward.replace(' START TRANSACTION;', ' START TRANSACTION;\n' + guard)
    # The previous zone does not select one Combat Fury rank across held
    # classes. Restore its original skill bonuses and class masks while leaving
    # every saved purchase resolvable at the price actually paid.
    rollback = 'DROP PROCEDURE IF EXISTS nightcap_thj_aa_pool_revert;\n' + migration(
        after_play_rollback(core, before), 'nightcap_thj_aa_pool_revert')
    return {ROOT / FIXTURE: gzip.compress((json.dumps(tables, separators=(',', ':'))+'\n').encode(), mtime=0),
            ROOT / 'config/aa-policy.json': (json.dumps(policy, indent=2)+'\n').encode(),
            ROOT / 'server-mods/code/common/nightcap_aa_policy.h':
                header(compile_policy(tables, policy), policy, tables).encode(),
            RELEASE / 'pool-forward.sql': forward.encode(),
            RELEASE / 'pool-rollback-after-play.sql': rollback.encode()}


def after_play_rollback(core, before):
    fury_ids = {rid for chain in FURY_RANKS for rid in chain}
    return [g for g in groups(core, before)
            if (g['table'] == 'aa_ability' and g['key']['id'] in CLASS_ADDITIONS) or
               (g['table'] == 'aa_rank_effects' and g['key']['rank_id'] in fury_ids)]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    for path, data in outputs().items():
        if args.check:
            saved = path.read_bytes()
            same = gzip.decompress(saved) == gzip.decompress(data) if path.suffix == '.gz' else saved.replace(b'\r\n', b'\n') == data
            if not same:
                raise SystemExit(f'Stale artifact: {path.name}')
        else:
            path.write_bytes(data)
