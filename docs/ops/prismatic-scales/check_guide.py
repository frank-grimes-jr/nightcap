"""Compare the built guide with recipes, per-kill chances and the search index."""
from collections import defaultdict
from importlib.util import spec_from_file_location, module_from_spec
import json
import math
from pathlib import Path
import re
import sys

wiki, fixture = map(Path, sys.argv[1:])
sys.path.insert(0, str(wiki))
from loot_model import drop_probability
# Avoid confusing the two catalog modules.
spec = spec_from_file_location("scales", Path(__file__).resolve().parents[2] / "items/classic-prismatic/catalog.py")
catalog = module_from_spec(spec)
spec.loader.exec_module(catalog)

if not __debug__:
    raise SystemExit("Enable assertions")
page = (wiki / 'dist/tradeskills.html').read_text(encoding='utf8').split('<h2 id="prismatic">')[1]
names = {11602: 'White Dragon Scales', 11622: 'Red Dragon Scales',
         10036: 'Black Sapphire', 10033: 'Fire Emerald', 10032: 'Star Ruby'}
for _, name, _, material, gem in catalog.FAMILIES:
    assert f'Prismatic Scale of {name}</th><td>{names[material]}</td><td>{names[gem]}</td>' in page
for text in ('Jeweler’s Kit', 'one Normal augment', 'type 7 socket', 'either wrist', 'level 53',
             'Tessa', 'Della', '/loc -1614, -169, 4', '/loc -1718, -334, 4', '11602', '11622'):
    assert text in page, text

pools = defaultdict(list)
for row in fixture.read_text().splitlines():
    npc, _, pool, limit, minimum, probability, item, chance, multiplier = row.split()
    pools[int(npc), pool, int(limit), int(minimum), float(probability)].append(
        dict(item_id=int(item), chance=float(chance), multiplier=int(multiplier)))

for npc, dragon, item in [(73057, 'Lady Vox', 11602), (32040, 'Lord Nagafen', 11622),
                          (86014, 'Gorenaire', 11602), (91093, 'Talendor', 11622),
                          (91090, 'Zordakalicus Ragefire', 11622)]:
    # All five use ordinary four-attempt mixed pools for these materials.
    miss = math.prod(1 - drop_probability(rows, {item: 1}, limit, minimum, prob, 1, 4)
                     for (n, _, limit, minimum, prob), rows in pools.items() if n == npc
                     and any(r['item_id'] == item for r in rows))
    assert 0 < miss < 1
    rate = f'{100*(1-miss):.1f}%'
    print(dragon, names[item], rate)
    row, = re.findall(r'<th scope="row">' + dragon + r'<br>[^<]+</th>(.*?)</tr>', page)
    assert row == f'<td>{names[item].split()[0]}</td><td>{rate}</td>'

index = {p['slug']: p for p in json.loads((wiki / 'dist/search-index.json').read_bytes())}
for term in [*names.values(), 'Gorenaire', 'Talendor', 'Ragefire', 'Prismatic Scale of Dodging']:
    assert term in index['tradeskills']['text'], term
for other in ('index', 'changes', 'classic-raid-augments', 'features', 'tunnel', 'equipment',
              'travel', 'recent-changes', 'kunark-raids'):
    assert 'href="tradeskills.html#prismatic"' in (wiki / f'dist/{other}.html').read_text(encoding='utf8')
