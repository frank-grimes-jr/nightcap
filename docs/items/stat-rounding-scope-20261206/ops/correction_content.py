"""Explicit correction vectors over the retained full-row/cache verifier."""
from baseline_content import *
import correction_sql


class Policy(Policy):
    def __init__(self, path):
        self.data = read(path)
        proof = read(path.parent/'projection.json')
        correction_sql.generate(self.data, proof)  # Validate all bindings.
        self.columns = self.data['columns']
        hashes = {r['id']: r for r in proof['items']}
        self.rows = {r['id']: dict(r, after_hash=hashes[r['id']]['after_hash'])
                     for r in self.data['items']}
        self.ids = sorted(self.rows)
        self.deltas = {r['id']: {f:(r['before'][f],r['after'][f]) for f in FIELDS
                               if r['before'][f] != r['after'][f]}
                       for r in self.data['items']}

    def verify(self, sql, state, db='peq'):
        value = super().verify(sql, state, db)
        summary = self.data['summary']
        assert value['records'] == summary['records']
        assert value['outside_records'] == summary['untouched_definitions']
        assert value['outside_sha256'] == summary['outside_sha256'], 'Outside item fingerprint drift'
        return value


def contracts(before, after, policy):
    assert set(before) == set(after) == {'schema','content'}
    assert before['schema'] == after['schema'] and len(before['schema']) == 51
    assert len(before['content']) == len(after['content']) == 671
    changed = 0
    for left, right in zip(before['content'], after['content'], strict=True):
        assert left['label'] == right['label'] and left['expected'] == right['expected']
        expected = left['sql']
        if re.fullmatch(r'(?:vigil/|compact/)?items/\d+', left['label']):
            clauses = expected.split(' OR ')
            for i, clause in enumerate(clauses):
                ids = re.findall(r'`id` <=> (\d+)(?= AND |\))', clause)
                assert len(ids) == 1
                row = policy.rows.get(int(ids[0]))
                if row:
                    for field, (old,new) in policy.deltas[row['id']].items():
                        pattern = r'(`'+field+r'` <=> )(-?\d+)(?= AND |\))'
                        matches = re.findall(pattern, clause)
                        if not matches: continue
                        assert len(matches) == 1 and int(matches[0][1]) == old
                        clause = re.sub(pattern, lambda m:m[1]+str(new), clause)
                    clauses[i] = clause
            expected = ' OR '.join(clauses)
        assert right['sql'] == expected, 'Contract changed outside exact correction'
        changed += expected != left['sql']
    assert changed
    return dict(schema=51,content=671,changed_item_checks=changed)


def lantern_pair(before, after, policy):
    assert before.keys() == after.keys()
    assert len(before['items']) == 128
    assert {r['id'] for r in before['items']} == set(range(964000,964128))
    expected = dict(before, items=[])
    for row in before['items']:
        target = dict(row)
        for field, (old,new) in policy.deltas.get(row['id'], {}).items():
            if field in row:
                assert row[field] == old
                target[field] = new
        expected['items'].append(target)
    assert after == expected, 'Lantern changed outside exact correction'
