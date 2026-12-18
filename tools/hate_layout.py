"""Hate terrain successor; retain classic encounter and earned-reward identities."""
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'docs/dungeons/hate-layout-20261029'


def apply_catalog(dungeons):
    legacy = copy.deepcopy(next(d for d in dungeons if d['zone_id'] == 76))
    successor = next(d for d in dungeons if d['zone_id'] == 76)
    successor['zone_id'] = 186
    successor['zone'] = 'hateplaneb'
    poses={r['spawn_id']:r for r in population()}
    for boss in successor['bosses']:
        p=poses[boss['spawn_id']]
        boss['spawn'].update(zone='hateplaneb',x=p['x'],y=p['y'],z=p['z'],
                             heading=p['heading'],pathgrid=p['grid_id'],managed_private=True)
    # Index 19 continues to own the same tasks and six exclusive item IDs.
    # Spawn/NPC/objective identities are scoped by zone/run and remain stable.
    return legacy


def population():
    return json.loads((HERE / 'population.json').read_text())['rows']


def deployed_population():
    """Keep the historical 176-row migration intact. Rebuild the October 30 layout."""
    rows = population()
    originals = {r["spawn_id"]: r for r in rows}
    placements = json.loads((HERE.parent / "hate-grind/deployed-placements.json").read_bytes())
    for spawn, x, y, z in placements["bosses"]:
        originals[spawn].update(x=x, y=y, z=z)
    sources = {}
    for source, x, y, z, heading in placements["additions"]:
        spawn = 9400000 + source
        sources[spawn] = source
        rows.append(dict(originals[source], spawn_id=spawn, grid_id=0, x=x, y=y, z=z, heading=heading))
    if len(sources) != 47 or len({r["spawn_id"] for r in rows}) != 223:
        raise ValueError("Review the deployed Hate population")
    return rows, sources


def book_pose():
    return json.loads((HERE / 'population.json').read_text())['book_pose']
