"""Validate the isolated Kunark gear migration against before/after exports."""
import csv
from pathlib import Path
import re
import sys

from check_equipment import read_snapshot, counts


def check(root):
    old_routes, old = read_snapshot(root, 1)
    classic, _ = read_snapshot(root, 0)
    routes, current = read_snapshot(root / 'current', 1)
    assert len(routes) == 1046 and len(current) == 4001
    assert not any(r[2] == 108048 for paths in routes.values() for r in paths)
    assert any(r[2] == 108510 for paths in routes.values() for r in paths)
    changes = {}
    for suffix in ('gear', 'peak'):
        sql = (Path(__file__).resolve().parents[3] / 'server-mods' / 'sql' /
               f'2026-12-13-kunark-qa-{suffix}.sql').read_text()
        gear = sql.split("INSERT INTO gear VALUES")[1].split(';')[0]
        for row in re.findall(r'\((\d+),(\d+),(\d+),(\d+)\)', gear):
            base, focus, worn, chest = map(int, row)
            assert base not in changes and base not in classic and base in routes
            assert bool(focus) != bool(worn)
            changes[base] = (focus, worn, chest)
    assert len(changes) == 45 and sum(c for f, w, c in changes.values()) == 18
    for base, (focus, worn, chest) in changes.items():
        for off in (0, 200000, 400000, 600000):
            item = base + off
            assert int(current[item]['focuseffect']) == (focus or -1)
            assert int(current[item]['worneffect']) == (worn or -1)
            if chest:
                assert current[item]['slots'] == '131072'
                assert current[item]['augslot3type'] == '22'
    for key in old.keys() & current.keys():
        changed = {k for k in old[key] if old[key][k] != current[key][k]}
        if key % 200000 in changes:
            assert changed <= {'focuseffect', 'worneffect', 'augslot3type'}, (key, changed)
        else:
            assert not changed, (key, changed)
    assert counts(routes, current, 1, 'outside') == (114, 70, 70, 15, 10, 1, 22)
    assert counts(routes, current, 1, 'peak') == (55, 90, 125, 25, 20, 1, 18)
    assert counts(routes, current, 1, 'bosses')[-1] == 32
    with (root / 'Trophies.csv').open() as f:
        drops = list(csv.DictReader(f))
    assert len(drops) == 9
    assert {int(r['Item_ID']) for r in drops} == set(range(963220, 963229))
    assert len({r['NPC_ID'] for r in drops}) == 9
    for row in drops:
        assert (row['Chance'], row['Lore'], row['TypeMask'], row['Slots']) == ('20', '-1', '2097152', '131072')
        assert all(int(row[k]) % 5 == 0 for k in ('HP','Mana','Healing','SpellDamage','Attack','AC'))
    print('Verified original Peak, 180 definitions, 72 sockets and nine trophies')


if __name__ == '__main__':
    check(Path(sys.argv[1]))
