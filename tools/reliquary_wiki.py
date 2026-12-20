"""Apply Reliquary copy once to a *private* wiki source. Never publish directly."""
import argparse
import json
from pathlib import Path
import re

LINK = '<a href="equipment.html#reliquary">Packwell\'s Reliquary</a>'
GUIDE = """<h2 id="reliquary">Packwell's Reliquary</h2>
<p>Buy this bag from Bartholomew Packwell in the East Commonlands tunnel. The base price is 100 platinum. You can own one Reliquary. It holds 40 items up to Giant size and reduces their weight by 100%.</p>
<ol><li>Carry the Reliquary in a main inventory slot. Open the bag and move in one click item or stack at a time. Automatic loot, Sort Bags and Sell All skip it, even in the first slot.</li>
<li>Empty your cursor. Open <strong>Clickies</strong> in Inventory or type <code>/clickies</code>. If the button is missing, close EverQuest completely and select <strong>Play</strong> in the launcher.</li>
<li>Select <strong>Refresh</strong> after moving items or using one elsewhere. Check the charges and reuse timer. Select <strong>Use</strong> to activate one item on your current target. Equip items that require it and click them from their equipment slot.</li>
<li>Choose <strong>+ Fav</strong> to save a favorite. Cycle <strong>Edit</strong> through Travel, Battle, Escape and Utility. Use the plus or minus beside an item to change the selected list. The same item can appear in several lists.</li></ol>
<p>Shortcuts follow the usual targeting, charge and cooldown rules. Switching lists never casts a spell.</p>
<h3 id="relic-journal">Collector's Journal</h3>
<p>Opening or refreshing Clickies records the items in your Reliquary. The Journal keeps each discovery date even after you remove the item. Normal, Polished, Exalted and Ascended versions of the same relic share one entry. You still need the item to use it.</p>
<h3 id="relic-hunts">Relic Hunts</h3>
<p>Open <strong>Hunts</strong> for clues. Find the three items in each set and record them in any order. Keep the items. Complete <strong>The Road to Kunark</strong> to reveal the second trail. Refresh to count earlier discoveries. See <a href="titles.html#relic-titles">all eight title rewards</a>.</p>
"""
TITLES = """<h2 id="relic-titles">Collector's Journal and Relic Hunts</h2>
<p>Earn eight cosmetic suffixes with """+LINK+""". Put click items in the bag, then open <code>/clickies</code> or select <strong>Refresh</strong>. Each distinct relic counts once per character. Choose an earned suffix in the Titles window.</p>
<table><thead><tr><th scope="col">Discoveries</th><th scope="col">Suffix</th></tr></thead><tbody>
<tr><th scope="row">3</th><td>the Trinket Hunter</td></tr>
<tr><th scope="row">6</th><td>the Collector</td></tr>
<tr><th scope="row">10</th><td>the Curator</td></tr>
<tr><th scope="row">15</th><td>the Antiquarian</td></tr>
<tr><th scope="row">20</th><td>the Relic Keeper</td></tr>
<tr><th scope="row">30</th><td>the Master of Curiosities</td></tr>
</tbody></table>
<p>Complete the Classic <a href="equipment.html#relic-hunts">Relic Hunt</a> to earn <strong>the Veil Seeker</strong>. Complete the Kunark hunt to earn <strong>the Lakewatcher</strong>.</p>"""


def update(root):
    changed = {}
    for slug in ('index', 'equipment', 'commands', 'tunnel', 'features', 'recent-changes', 'titles', 'advanced-loot'):
        path = root / 'articles' / (slug + '.json')
        article = json.loads(path.read_bytes())
        body = article['body']
        if "Packwell's Reliquary" in body or (slug != 'titles' and 'Sale Satchel' not in body):
            raise ValueError('Review predecessor for '+slug)
        short = '<p>Use <code>/clickies</code> with '+LINK+' to save shortcuts, check cooldowns and track Relic Hunts.</p>'
        if slug == 'equipment':
            body = body.replace('<h2 id="selling">', GUIDE+'<h2 id="selling">', 1)
        elif slug == 'titles':
            article['summary'] = 'Choose a title and earn cosmetic rewards for combat, skills, adventures and relic collecting.'
            body = body.replace('You never need to run a command or open a window to earn a title.',
                                'For relic titles, open or refresh Clickies to register your discoveries.')
            body = body.replace('<h2 id="kill-credit">', TITLES+'<h2 id="kill-credit">', 1)
        elif slug == 'advanced-loot':
            anchor = 'Other inventory slots take the overflow.'
            body = body.replace(anchor, anchor+' Automatic loot always skips '+LINK+'. Fill it by hand.', 1)
        elif slug == 'commands':
            anchor = '<tr><th scope="row"><code>#sellall'
            row = ('<tr><th scope="row"><code>/clickies</code></th><td>Carry '+LINK+
                   ' in a main slot. Empty your cursor to open Clickies. Refresh to record discoveries and update timers.</td></tr>')
            body = body.replace(anchor, row+anchor, 1)
        elif slug == 'recent-changes':
            body = ('<h2 id="relic-hunts">December 19, 2026 - Clickies and Relic Hunts</h2>'
                    '<p>Game update 2026121905 adds '+LINK+' to the East Commonlands tunnel. '
                    'Open Clickies in Inventory or type <code>/clickies</code> to use items, save favorites and earn eight title suffixes.</p>'+body)
        elif slug == 'features':
            body = re.sub('(<h2 id="custom-world">[^<]+</h2>)', r'\1'+short, body, count=1)
        elif slug == 'tunnel':
            body = body.replace('Sell All only checks that bag.', 'Sell All only checks that bag. '
                                'He also sells '+LINK+' for 100 platinum before merchant adjustments.', 1)
        else:
            body = body.replace('before you sell.</p>', 'before you sell.</p><p>Store click items in '+LINK+
                                ' and type <code>/clickies</code> to use them.</p>', 1)
        if "Packwell's Reliquary" not in body:
            raise ValueError('Missing anchor for '+slug)
        article['body'] = body
        article['updated'] = '2026-12-19'
        article['sources'].append('docs/ops/packwell-reliquary.md')
        article.setdefault('keywords', []).extend(['clickies', 'Reliquary', 'Relic Hunts'])
        changed[path] = json.dumps(article, ensure_ascii=False, indent=2)+'\n'
    for path, text in changed.items():
        path.write_bytes(text.encode())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('wiki', type=Path)
    update(parser.parse_args().wiki)
