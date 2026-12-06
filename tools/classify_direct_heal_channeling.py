"""Read-only review model of stock direct-heal eligibility; never unlocks spells.

Gameplay is covered separately by compiled extracted-source tests. This report
models the pure-effect whitelist first, which excludes native beneficial-spell
special cases involving dispels, sight, harmony and defensive procs.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
HP = {0, 79, 101, 147}
CURES = {35, 36, 116, 369}


def classify(row, levels):
    effects = [(row[f'effectid{i}'], row[f'effect_base_value{i}'], row[f'formula{i}']) for i in range(1, 13)]
    if not any(effect in HP and base > 0 for effect, base, _ in effects):
        return None
    if levels[7] != 255:
        return 'bard'
    if row['IsDiscipline'] or (not row['mana'] and (row['EndurCost'] or row['EndurUpkeep'])):
        return 'discipline_or_combat_skill'
    if row['buffduration'] or row['buffdurationformula']:
        return 'duration_heal_or_buff'
    if row['RecourseLink']:
        return 'recourse'
    for effect, base, formula in effects:
        if effect in (254, 148, 149) or (effect == 10 and base == 0 and formula == 100):
            continue
        if effect in HP and base > 0:
            continue
        if effect in CURES and base <= 0:
            continue
        return 'mixed_or_harmful_effect'
    # After whitelist filtering, the only remaining native beneficial special
    # case is magic-resist targeted spells with these spell-affect indexes.
    if row['goodEffect'] == 1 and row['targettype'] in (5, 8, 9, 10, 14) and row['resisttype'] == 1 and row['SpellAffectIndex'] in (12, 14, 27, 43):
        return 'not_beneficial'
    if not row['goodEffect'] and row['targettype'] not in (3, 40, 41):
        return 'not_beneficial'
    return 'eligible'


def report(capture, extra, beneficial, catalog):
    levels = {int(i): list(map(int, values.split(','))) for i, values in re.findall(r'\{(\d+), \{([\d,]+)\}\}', catalog.read_text())}
    supplements = {r['id']: r for r in json.loads(extra.read_text())}
    metadata = {r['id']: r for r in json.loads(beneficial.read_text())}
    spells = json.loads(capture.read_text())['data']['spells']
    rows = []
    for spell in spells:
        sid = spell['id']
        if sid not in levels:
            continue
        row = dict(spell, **{k:v for k,v in supplements[sid].items() if k != 'id'}, **{k:v for k,v in metadata[sid].items() if k != 'id'})
        status = classify(row, levels[sid])
        if status:
            rows.append(dict(id=sid, name=row['name'], status=status, original_class_levels=levels[sid], cast_time=row['cast_time'], targettype=row['targettype'], recourse=row['RecourseLink']))
    return dict(scope='Review model: canonical stock positive-HP spells, all captured levels/expansions; eligibility does not grant availability. Original spell-gem client delivery and incoming melee gates evaluated at runtime.', inputs={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (capture, extra, beneficial, catalog)}, counts=dict(Counter(r['status'] for r in rows)), spells=rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('capture', 'extra', 'beneficial', 'output'):
        parser.add_argument('--'+key, type=Path, required=True)
    args = parser.parse_args()
    result = report(args.capture, args.extra, args.beneficial, ROOT/'server-mods/code/common/spell_class_catalog.h')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf8')
    print(json.dumps(result['counts']))
