"""Compare the direct-drop snapshots and all 276 item definitions after install."""
from collections import Counter
from pathlib import Path
import csv
import sys
from earned import floors, STATS


def catalog(root, era):
    with (root / f'items{era}.tsv').open(encoding='utf8') as f:
        return {int(row['id']): row for row in csv.DictReader(f, delimiter='\t')}


def values(path):
    return {i: stats for i, *stats in
            (list(map(int, line.split())) for line in path.read_text().splitlines())}


def verify(old, new):
    classic = catalog(old, 0)
    assert classic == catalog(new, 0)
    expected = {i: stats for i, _, _, _, *stats in floors()}
    assert len(expected) == 276 and not expected.keys() & classic.keys()
    for era in (0, 1):
        def routes(root):
            return set((root / f'routes{era}.tsv').read_text(encoding='utf8').splitlines())
        previous, actual = routes(old), routes(new)
        assert previous <= actual
        additions = actual - previous
        if era == 0:
            assert not additions
        else:
            assert len(additions) == 3 and all(x.startswith('dalnir\t') and x.endswith('\t1613') for x in additions)
            assert {r.split('\t')[1] for r in additions} == {'104014', '104037', '104040'}
            assert not any(r.startswith('veeshan\t') and int(r.split('\t')[-1]) in expected for r in actual)
    before = values(new.parent / 'before.tsv')
    after = values(new / 'after.tsv')
    assert before.keys() == after.keys() == expected.keys()
    changed = Counter()
    for i, v in expected.items():
        assert after[i] == [max(a, b) for a, b in zip(before[i], v)]
        for field, x, y in zip(STATS, before[i], after[i]):
            if x != y:
                assert y % 5 == 0
                changed[field] += 1
    previous, actual = catalog(old, 1), catalog(new, 1)
    assert actual.keys() - previous.keys() == {1613, 201613, 401613, 601613}
    for i, row in previous.items():
        want = row.copy()
        if i in expected:
            want.update(dict(zip(STATS, map(str, after[i]))))
        assert want == actual[i], i
    print('Classic', len(classic), 'Kunark', len(actual), 'changed', sum(before[i]!=after[i] for i in before), changed)
    for base in (4968,4976,4984):
        print(base, [tuple(map(sum,zip(*(d[i+600000] for i in range(base,base+8))))) for d in [before,after]])


if __name__ == '__main__':
    verify(*map(Path,sys.argv[1:]))
