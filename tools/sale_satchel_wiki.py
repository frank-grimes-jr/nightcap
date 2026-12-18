"""Apply the Sale Satchel instructions to a private copy of the matching wiki source."""
import argparse
import json
from pathlib import Path
import re

LINK = '<a href="equipment.html#selling">Sale Satchel</a>'
GUIDE = """<h2 id="selling">Sell loot from a Sale Satchel</h2>
<ol><li>Buy a <strong>Sale Satchel</strong> from Bartholomew Packwell in the East Commonlands tunnel. It has 200 slots for items up to Giant size. It gives no weight reduction. You can own one.</li>
<li>Carry one satchel in a general inventory slot. Move the loot you want to sell into it by hand. Automatic loot and Sort Bags skip this bag.</li>
<li>Empty your cursor and open a merchant window. Select <strong>Sell All...</strong> at the bottom right or type <code>#sellall</code>.</li>
<li>Check the number of items, the slots that will stay full and the exact payment. Each unit in a stack counts as one item. A charged item counts once. <strong>If you sell gear, you lose its socketed augments too.</strong></li>
<li>Select <strong>Sell</strong> within 30 seconds or select <strong>Cancel</strong> to keep everything. If the contents or price change, review the sale again.</li></ol>
<p>Sell All keeps the satchel, loose inventory and all other bags. It skips containers, food, drink, spell reagents, casting focus items, evolving items and items with no sale value. Use the ordinary Sell button for individual sales.</p>"""


def update(root):
    changes = {}
    for slug in ['index','features','equipment','commands','tunnel','recent-changes']:
        path = root/'articles'/(slug+'.json')
        doc = json.loads(path.read_text(encoding='utf-8'))
        body = doc['body']
        if 'Sale Satchel' in body:
            raise ValueError(f'Already updated {slug}')
        if slug == 'equipment':
            body, n = re.subn('<h2 id="selling">.*?</p>',GUIDE,body,count=1,flags=re.S)
            if n != 1:
                raise ValueError('Missing selling section')
        elif slug == 'commands':
            body = body.replace('Immediately sell eligible carried items. <strong>Bank valuables first.</strong>',
                                'At a merchant, review your Sale Satchel and confirm the price before you sell. ')
        elif slug == 'tunnel':
            body = body.replace('Bank valuables before using Sell All.',
                                'Buy a '+LINK+' from Bartholomew Packwell. Sell All only checks that bag.')
        elif slug == 'features':
            body, n = re.subn('(<h2 id="custom-world">[^<]+</h2>)',
                              r'\1<p>The '+LINK+' keeps sale items separate. Review the price at a merchant before you sell.</p>',body,count=1)
            if not n:
                raise ValueError('Missing gear section')
        elif slug == 'index':
            paragraph = '<p>Use the '+LINK+' to review loot and prices before you sell.</p>'
            if '<h2 id="equipment">Equipment</h2>' in body:
                body = body.replace('<h2 id="equipment">Equipment</h2>','<h2 id="equipment">Equipment</h2>'+paragraph,1)
            else:
                body = body.replace('</p>', '</p>'+paragraph,1)
        elif slug == 'recent-changes':
            body = ('<h2 id="sale-satchel">December 17, 2026 - Sale Satchel</h2>'
                    '<p>Sell All now checks only the '+LINK+'. Confirm the count and payment at a merchant. '
                    'Food, drink and spell supplies stay in the bag.</p>\n'+body)
        if 'Sale Satchel' not in body or 'Bank valuables before using Sell All' in body:
            raise ValueError('Unexpected guide text in '+slug)
        doc['body'] = body
        doc['updated'] = '2026-12-17'
        doc['sources'].append('docs/ops/sale-satchel.md')
        if 'Sale Satchel' not in doc.setdefault('keywords', []):
            doc['keywords'].append('Sale Satchel')
        changes[path] = json.dumps(doc,ensure_ascii=False,indent=2)+'\n'
    for path,text in changes.items():
        path.write_text(text,encoding='utf-8',newline='\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('wiki',type=Path)
    update(parser.parse_args().wiki)
