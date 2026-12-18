"""Apply Reliquary copy once to a *private* wiki source. Never publish directly."""
import argparse
import json
from pathlib import Path
import re

LINK = '<a href="equipment.html#reliquary">Packwell\'s Reliquary</a>'
GUIDE = """<h2 id="reliquary">Packwell's Reliquary</h2>
<p><strong>Test feature.</strong> Buy the 40-slot Reliquary from Bartholomew Packwell in the East Commonlands tunnel. The base price is 100 platinum. It holds Giant items and removes their carried weight. You can own one.</p>
<ol><li>Carry the Reliquary in a main inventory slot. Open the bag normally and put items with click effects inside. Automatic loot, Sort Bags and Sell All leave it alone.</li>
<li>Empty your cursor. Press <strong>Clickies</strong> in Inventory or type <code>/clickies</code>. Select <strong>Refresh</strong> after changing the contents.</li>
<li>Check charges and reuse time. Select <strong>Use</strong> for one item on your current target. Ordinary casting rules apply. Equip an item first if its effect requires it.</li>
<li>Choose <strong>+ Fav</strong> to keep an item in Favorites. Cycle <strong>Edit</strong> to choose Travel, Battle, Escape or Utility. Use the plus or minus button beside an item to change that loadout. The same item can belong to several. Changing tabs never casts anything.</li></ol>
<h3>Collector's Journal</h3>
<p>Open or refresh the window to record the items inside. Discoveries stay on that character even after the item is gone. Different qualities of the same relic count once. A journal entry cannot cast an effect.</p>
<p>Earn titles at 3 (Trinket Hunter), 6 (Collector), 10 (Curator), 15 (Antiquarian), 20 (Relic Keeper) and 30 (Master of Curiosities) discoveries.</p>
<h3>Relic Hunts</h3>
<p>Open Hunts to read Packwell's clues. Find the items and register them in your Reliquary. Keep the items. Completing all three Classic clues awards the Veil Seeker title. Complete The Road to Kunark to reveal the other three clues and pursue the Lakewatcher title.</p>
"""


def update(root):
    changed = {}
    for slug in ('index', 'equipment', 'commands', 'tunnel', 'features', 'recent-changes'):
        path = root / 'articles' / (slug + '.json')
        article = json.loads(path.read_bytes())
        body = article['body']
        if "Packwell's Reliquary" in body or 'Sale Satchel' not in body:
            raise ValueError('Review predecessor for '+slug)
        short = '<p><strong>Test feature.</strong> '+LINK+' stores click items, tracks cooldowns and offers Relic Hunts.</p>'
        if slug == 'equipment':
            body = body.replace('<h2 id="selling">', GUIDE+'<h2 id="selling">', 1)
        elif slug == 'commands':
            anchor = '<tr><th scope="row"><code>#sellall'
            row = ('<tr><th scope="row"><code>/clickies</code></th><td>Test feature. Open '+LINK+
                   ' to use click items, save loadouts and read the journal.</td></tr>')
            body = body.replace(anchor, row+anchor, 1)
        elif slug == 'recent-changes':
            body = '<h2 id="relic-hunts">December 18, 2026 - Relic Hunts</h2>'+short+body
        elif slug == 'features':
            body = re.sub('(<h2 id="custom-world">[^<]+</h2>)', r'\1'+short, body, count=1)
        elif slug == 'tunnel':
            body = body.replace('Sell All only checks that bag.', 'Sell All only checks that bag. '
                                'Packwell also offers '+LINK+' for click items on test.', 1)
        else:
            body = body.replace('before you sell.</p>', 'before you sell.</p>'+short, 1)
        if "Packwell's Reliquary" not in body:
            raise ValueError('Missing anchor for '+slug)
        article['body'] = body
        article['updated'] = '2026-12-18'
        article['sources'].append('docs/ops/packwell-reliquary.md')
        article.setdefault('keywords', []).extend(['clickies', 'Reliquary', 'Relic Hunts'])
        changed[path] = json.dumps(article, ensure_ascii=False, indent=2)+'\n'
    for path, text in changed.items():
        path.write_bytes(text.encode())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('wiki', type=Path)
    update(parser.parse_args().wiki)
