"""Compare private QA direct-drop catalogs before and after progression."""
from pathlib import Path
import csv
import sys
from collections import Counter
from progression import floors, STATS


def catalog(root, era):
    with (root / f'items{era}.tsv').open(encoding='utf8') as f:
        return {int(r['id']): r for r in csv.DictReader(f, delimiter='\t')}


def verify(old, new):
    before, after = catalog(old, 1), catalog(new, 1)
    classic = catalog(old, 0)
    assert classic == catalog(new, 0)
    assert before.keys() == after.keys()
    expected = {i: dict(zip(STATS, stats)) for i, _, _, _, *stats in floors()}
    assert len(expected) == 484 and expected.keys() <= after.keys()
    assert not expected.keys() & classic.keys()
    for era in (0, 1):
        file = f'routes{era}.tsv'
        rows = set((old / file).read_text(encoding='utf8').splitlines())
        assert rows == set((new / file).read_text(encoding='utf8').splitlines())
        if era:
            assert not any(r.startswith('veeshan\t') and int(r.split('\t')[-1]) in expected for r in rows)
    changed = Counter()
    for i, row in before.items():
        want = row.copy()
        for stat, value in expected.get(i, {}).items():
            if value > int(row[stat]):
                assert value % 5 == 0
                want[stat] = str(value)
                changed[stat] += 1
        assert after[i] == want, (i, want, after[i])
        if row != want:
            changed['items'] += 1
    print('Classic unchanged', len(classic), 'Kunark checked', len(after), changed)
    for start in range(4515, 4578, 7):
        print(before[start]['name'], *[
            tuple(sum(int(data[i+600000][k]) for i in range(start, start+7)) for k in STATS)
            for data in (before, after)])


if __name__ == '__main__':
    verify(*map(Path, sys.argv[1:]))
