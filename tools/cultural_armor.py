"""Validate an explicit catalog of finished cultural armor recipe outputs.

This module is a pure planner. It does not discover eligible recipes by name,
change item definitions, connect to a database, or enable disabled recipes.
"""
import argparse
import json
from pathlib import Path

# Worn armor only; jewelry, weapons, held items and ammunition are excluded.
ARMOR_SLOTS = sum(1 << bit for bit in (0, 2, 3, 5, 6, 7, 8, 9, 10, 12, 17, 18, 19, 20))
IDENTITY = ('itemclass', 'itemtype', 'slots', 'classes', 'races', 'deity')


def index(rows, label):
    result = {}
    for row in rows:
        key = row['id']
        if type(key) is not int or key in result:
            raise ValueError(f'Invalid or duplicate {label} identity: {key}')
        result[key] = row
    return result


def armor(item):
    return (all(type(item[f]) is int and item[f] >= 0 for f in
                (*IDENTITY, 'bagslots', 'damage', 'augtype'))
            and item['classes'] > 0 and item['races'] > 0
            and item['itemclass'] == 0 and item['itemtype'] == 10
            and item['slots'] > 0 and not item['slots'] & ~ARMOR_SLOTS
            and item['bagslots'] == 0 and item['damage'] == 0
            and item['augtype'] == 0)


def plan(snapshot, catalog, expansion=0):
    try:
        return _plan(snapshot, catalog, expansion)
    except (KeyError, TypeError) as error:
        raise ValueError(f'Malformed cultural armor capture/catalog: {error}') from error


def _plan(snapshot, catalog, expansion):
    if type(expansion) is not int or expansion < 0:
        raise ValueError('Invalid expansion')
    recipes = index(snapshot['recipe'], 'recipe')
    entries = index(snapshot['entry'], 'entry')
    items = index(snapshot['item'], 'item')
    components = {r['item_id'] for r in entries.values() if r['componentcount'] > 0}
    containers = {}
    for row in entries.values():
        if row['iscontainer']:
            containers.setdefault(row['recipe_id'], set()).add(row['item_id'])
    seen = set()
    changes = []
    for approved in catalog:
        rid, eid = approved['recipe_id'], approved['entry_id']
        bid, aid = approved['base_item_id'], approved['ascended_item_id']
        if any(type(v) is not int or v <= 0 for v in (rid, eid, bid, aid)):
            raise ValueError('Invalid catalog identity')
        if eid in seen:
            raise ValueError(f'Duplicate catalog entry: {eid}')
        seen.add(eid)
        if not 0 < bid < 200000 or aid != bid + 600000:
            raise ValueError(f'Invalid ordinary Ascended identity: {eid}')
        try:
            recipe, output, base, target = recipes[rid], entries[eid], items[bid], items[aid]
        except KeyError as error:
            raise ValueError(f'Missing catalog dependency: {eid}') from error
        if (recipe['enabled'] != 1 or recipe['quest'] != 0
                or recipe['replace_container'] != 0
                or recipe['content_flags'] not in (None, '')
                or recipe['content_flags_disabled'] not in (None, '')
                or recipe['min_expansion'] not in (-1, None) and recipe['min_expansion'] > expansion
                or recipe['max_expansion'] not in (-1, None) and recipe['max_expansion'] < expansion):
            raise ValueError(f'Unavailable recipe: {rid}')
        if (output['recipe_id'] != rid or output['item_id'] not in (bid, aid)
                or output['successcount'] <= 0
                or any(output[f] != 0 for f in ('failcount', 'componentcount', 'salvagecount', 'iscontainer'))):
            raise ValueError(f'Not the approved pure success output: {eid}')
        if (not approved['container_ids']
                or any(type(v) is not int or v <= 0 for v in approved['container_ids'])
                or len(set(approved['container_ids'])) != len(approved['container_ids'])
                or containers.get(rid, set()) != set(approved['container_ids'])):
            raise ValueError(f'Container drift: {rid}')
        if (not armor(base) or not armor(target) or bid in components or aid in components
                or base['Name'] != approved['name']
                or target['Name'] != base['Name'] + ' (Ascended)'
                or any(base[f] != target[f] for f in IDENTITY)):
            raise ValueError(f'Not the approved finished armor identity: {bid}')
        if output['item_id'] != aid:
            changes.append(dict(entry_id=eid, recipe_id=rid, old=bid, new=aid))
    return sorted(changes, key=lambda row: row['entry_id'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot', type=Path)
    parser.add_argument('catalog', type=Path)
    parser.add_argument('--expansion', type=int, default=0)
    args = parser.parse_args()
    print(json.dumps(plan(json.loads(args.snapshot.read_text(encoding='utf-8')),
                          json.loads(args.catalog.read_text(encoding='utf-8')),
                          args.expansion), indent=2))


if __name__ == '__main__':
    main()
