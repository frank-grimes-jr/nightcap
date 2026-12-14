"""Run from the repository root. Optional evidence directory contains results.csv."""
import csv
import sys
from collections import Counter
from pathlib import Path

from combat import ROOT, migration, records


def verify():
    reviewed = {int(r['id']) for r in csv.DictReader((ROOT/'progression.csv').open())
                if r['group'] in ('class', 'raid')}
    reviewed.update([1628, 5636, 5638, 10821, 10845, 10851, 10912, 10913, 24616, 24617, 24629, 24648])
    data = records()
    assert len(reviewed) == 122
    assert {i for t,i,n in data if t == 'items'} == {i+j for i in reviewed for j in (200000,400000,600000)}
    dragons = {108509,108510,108511,108512,108513,108517}
    pets = {563,564,578,579,593,594,610,611}
    assert {i for t,i,n in data if t == 'npc_types'} == dragons | pets
    for (table, key, name), changes in data.items():
        if key in dragons:
            assert set(changes) == {'hp_regen_rate','CR','FR'}
            assert all(0 < new < old for old,new in changes.values())
            assert changes['hp_regen_rate'][1] >= 0.49 * changes['hp_regen_rate'][0]
        elif key in pets:
            assert name.startswith('Sum') and set(changes) == {'hp','mindmg','maxdmg'}
            for col, (old,new) in changes.items():
                step, factor = (50,1.25) if col == 'hp' else (5,1.20)
                assert new == round(old*factor/step)*step
        else:
            for col, (old,new) in changes.items():
                assert new > old
                if col == 'focuseffect':
                    assert old <= 0 and new == 2341 and key % 200000 in (4582,11668,10913)
                if col in ('hp','mana','healamt','spelldmg','attack'):
                    assert (new-old) % 5 == 0
    for direction in (False, True):
        script = migration(direction)
        assert script.count('IF ROW_COUNT()<>1') == len(data)
        assert 'ROLLBACK' in script and '@kunark_qa_host' in script
    print('Verified 122 upgrade families, six original dragons and eight elemental pets')


def trials(path):
    with (path/'results.csv').open() as f:
        rows = list(csv.DictReader(f))
    assert Counter(r['series'] for r in rows) == dict(baseline=504,primary=24,active=36,half=36,delayed=108)
    groups = Counter(tuple(r[k] for k in ('series','profile','gear','boss','mode','heal','seed')) for r in rows)
    assert len(groups) == 708 and set(count for count in groups.values()) == {1}
    for r in rows:
        assert int(r['seed']) in (1,2,3) and int(r['aa']) == 200
        assert 0 <= float(r['remaining_pct']) <= 100 and float(r['seconds']) > 0
        assert r['result'] in ('npc_death','timeout','player_death')
    with (path/'extended.csv').open() as f:
        extended = list(csv.DictReader(f))
    assert len(extended) == 72
    for r in extended:
        assert r['profile'] in ('Wizard','Monk') and r['gear'] in ('Peak','Raid')
        assert int(r['aa']) == 200 and 0 < float(r['seconds']) <= 900
        r['series'] = 'extended'
    with (ROOT/'combat-results.csv').open() as f:
        report = list(csv.DictReader(f))
    assert len(report) == 260
    keys = ('boss','profile','gear','mode','heal','series')
    seen = set()
    for match in report:
        key = tuple(match[k] for k in keys)
        assert key not in seen
        seen.add(key)
        samples = [r for r in rows + extended if tuple(r[k] for k in keys) == key]
        assert sorted(r['seed'] for r in samples) == ['1','2','3']
        for label,result in zip(('wins','deaths','timeouts'),('npc_death','player_death','timeout')):
            assert int(match[label]) == sum(r['result']==result for r in samples)
        for label in ('seconds','remaining_pct','dps','spell','net','hps','incoming'):
            vals = [float(r[label]) for r in samples if r[label]]
            if vals:
                assert float(match[label]) == round(sorted(vals)[1],1)
            else:
                assert not match[label]
    print('Verified 780 trials across 260 conditions')


if __name__ == '__main__':
    verify()
    if len(sys.argv) > 1:
        trials(Path(sys.argv[1]))
