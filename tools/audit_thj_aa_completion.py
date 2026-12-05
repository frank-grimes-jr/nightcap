"""Account for every archived THJ family, rank and eligible original class."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import io
import json

from aa_tbs_policy import compile_policy
import thj_aa_completion_pool as pool

CLASSES = 'WAR CLR PAL RNG SHD DRU MNK BRD ROG SHM NEC WIZ MAG ENC BST BER'.split()
ALIASES = {251: (150,), 309: (30, 310, 311), 316: (144,),
           914: (30200,), 1246: (30203,), 3724: (30204,)}
CLASS_VARIANTS = {125: 3202, 398: 397}
UNVERIFIED = {488, 572, 573, 574, 590, 591, 592, 593, 594, 595, 704, 1687, 3600}


def report():
    source = json.loads(pool.ARCHIVE.read_text())['abilities']
    policy = json.loads((pool.ROOT / 'config/aa-policy.json').read_text())
    catalog = json.loads(gzip.decompress((pool.ROOT / policy['catalog']).read_bytes()))
    abilities = {row['id']: row for row in catalog['aa_ability']}
    ranks = {row['id']: row for row in catalog['aa_ranks']}
    legal = defaultdict(dict)
    for row in compile_policy(catalog, policy):
        legal[row['ability_id']][row['ordinal']] = row
    assert len(source) == len({f['id'] for f in source}) == 566
    seen = set()
    counts = Counter()
    stream = io.StringIO(newline='')
    out = csv.writer(stream, lineterminator='\n')
    out.writerow(['THJ family', 'THJ name', 'THJ classes', 'THJ ranks', 'disposition',
                  'Nightcap families', 'THJ rank IDs', 'Nightcap rank IDs by family and ordinal'])
    for f in sorted(source, key=lambda f: f['id']):
        aid = f['id']
        ids = [r['id'] for r in f['ranks']]
        assert len(ids) == len(set(ids)) == f['rank_count'] and not seen.intersection(ids), aid
        seen.update(ids)
        ordinals = [r['ordinal'] for r in f['ranks']]
        expected_ordinals = {164: [2, 3], 6001: [*range(1, 12), 17]}.get(aid, list(range(1, len(ids) + 1)))
        assert ordinals == expected_ordinals, aid
        candidate_ordinals = [12 if aid == 6001 and n == 17 else n for n in ordinals]
        families = ALIASES.get(aid, (aid,))
        if aid in CLASS_VARIANTS:
            families = (aid, CLASS_VARIANTS[aid])
        want = 65535 if f['classes'] == 'ALL' else sum(1 << CLASSES.index(c) for c in f['classes'].split())
        if aid in UNVERIFIED:
            assert not legal[aid] and abilities[aid]['grant_only'], aid
            category = 'grant route unverified'
        elif aid == 25:
            assert not legal[aid], aid
            category = 'retired by THJ'
        elif aid == 331:
            assert abilities[aid]['name'] == 'Origin' and legal[aid][1]['rank_id'] == 1000
            category = 'Bazaar travel excluded'
        elif aid in ALIASES:
            assert not legal[aid], aid
            category = 'equivalent or remapped family'
        elif aid in pool.GRANTS:
            assert abilities[aid]['grant_only'] and not abilities[aid]['charges'], aid
            category = 'verified grant route'
        elif aid == 17785:
            category = 'free login grant'
        elif aid in pool.GLYPHS:
            assert abilities[aid]['charges'] == 1 and not abilities[aid]['grant_only'], aid
            assert ranks[ids[0]]['cost'] == f['ranks'][0]['cost'] > 0
            category = 'charged purchase'
        else:
            assert not abilities[aid]['grant_only'] and not abilities[aid]['charges'], aid
            category = 'ordinary'
        implemented = aid not in UNVERIFIED | {25, 331}
        groups = []
        for family in families:
            mapped = [legal[family][n]['rank_id'] for n in candidate_ordinals if n in legal[family]]
            groups.append(' '.join(map(str, mapped)))
        if implemented:
            for ordinal, archived in zip(candidate_ordinals, ids):
                mask = 0
                for family in families:
                    row = legal[family].get(ordinal)
                    assert row, (aid, family, ordinal)
                    mask |= row['classes']
                    if family == aid:
                        expected = 7861 if (aid, archived) == (6001, 7340) else archived
                        assert row['rank_id'] == expected, (aid, ordinal, archived, row['rank_id'])
                assert mask & want == want, (aid, ordinal, want & ~mask)
        out.writerow([aid, f['name'], f['classes'], len(ids), category,
                      ' '.join(map(str, families)), ' '.join(map(str, ids)), ' / '.join(groups)])
        counts[category] += 1
    assert len(seen) == 2085
    return stream.getvalue(), counts


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    output, counts = report()
    path = pool.RELEASE / 'coverage.csv'
    if args.check:
        if path.read_text(encoding='utf8') != output:
            raise SystemExit('Stale coverage.csv')
    else:
        path.write_text(output, encoding='utf8', newline='\n')
    print(json.dumps(dict(families=566, archived_ranks=2085, dispositions=counts)))
