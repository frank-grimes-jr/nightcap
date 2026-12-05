"""Prove authored after-contract changes are exactly the pinned rounding policy."""
import re

from item_stat_rounding import FIELDS, apply

PREFIX = 'SELECT COUNT(*) FROM `items` WHERE '


def validate(before, after, policy):
    assert set(before) == set(after) == {'schema','content'}
    assert before['schema'] == after['schema'], 'Schema contract changed'
    assert len(before['content']) == len(after['content'])
    changes = []
    for left,right in zip(before['content'],after['content'],strict=True):
        assert set(left) == set(right) == {'label','sql','expected'}
        assert left['label'] == right['label'] and left['expected'] == right['expected']
        is_item = re.fullmatch(r'(?:vigil/|compact/)?items/\d+',left['label'])
        if not is_item:
            assert left['sql'] == right['sql'], 'Non-item contract changed'
            continue
        assert left['sql'].startswith(PREFIX)
        clauses = left['sql'][len(PREFIX):].split(' OR ')
        assert len(clauses) == int(left['expected'])
        updated = []
        for clause in clauses:
            assert clause.startswith('(') and clause.endswith(')')
            ids = re.findall(r'`id` <=> (\d+)(?= AND |\))',clause)
            assert len(ids) == 1
            ident = int(ids[0])
            if ident in policy.rows:
                row = policy.rows[ident]
                rounded = apply(row)
                for field in FIELDS:
                    pattern = r'(`'+field+r'` <=> )(-?\d+)(?= AND |\))'
                    matches = re.findall(pattern,clause)
                    if not matches:
                        continue
                    assert len(matches) == 1 and int(matches[0][1]) == row[field], 'Compiled item preimage drift'
                    if rounded[field] != row[field]:
                        clause,count = re.subn(pattern,lambda match:match[1]+str(rounded[field]),clause)
                        assert count == 1
            updated.append(clause)
        expected = PREFIX+' OR '.join(updated)
        assert right['sql'] == expected, 'After-contract exceeds exact policy delta'
        if expected != left['sql']:
            changes.append(left['label'])
    assert changes, 'Candidate contract did not cover any rounded item'
    return dict(schema=len(before['schema']),content=len(before['content']),changed_item_checks=len(changes),
                preserved_content_checks=len(before['content'])-len(changes),labels=changes)
