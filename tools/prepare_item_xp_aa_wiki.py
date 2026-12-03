"""Add clearly unreleased Item Attunement guidance to a selected wiki source."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ('<h2 id="item-attunement-candidate">Item Attunement AA — not released</h2>'
         '<p><strong>Not released:</strong> The candidate Item Attunement AA converts unspent AA points '
         'into experience for the item training in your Power Source slot. Unlock its single rank for '
         'free in General, then make a hotkey. Each activation permanently spends one AA point and '
         'applies the normal experience needed to earn one focused AA point at your current level. '
         'Your current AA allocation does not change that rate. It has no reuse time.</p>'
         '<p>Put an eligible item below its final quality in the Power Source slot first. '
         'Failed training spends no points. Progress carries through intermediate qualities; '
         'excess at Ascended (or Hunt Ascension) is lost. Converted points are not refunded by '
         'releasing a class or resetting AAs. Use <code>#itemxp</code> to compare progress before '
         'and after. Combat training and the item’s normal requirements remain.</p>')


def update(wiki):
    changes = {
        'item-upgrades': GUIDE,
        'multiclass': ('<h2 id="item-attunement-candidate">Spend AA points on item training — not released</h2>'
            '<p><strong>Not released:</strong> Item Attunement is a free-to-unlock General AA. '
            'Its hotkey permanently spends one unspent AA point per use to train the item in your '
            'Power Source slot, at your current level’s focused-AA experience rate. '
            '<a href="item-upgrades.html#item-attunement-candidate">Requirements, progress and limits</a>.</p>'),
        'features': ('<h3 id="item-attunement-candidate">AA points for item training — not released</h3>'
            '<p><strong>Not released:</strong> Spend one unspent AA point per Item Attunement activation '
            'to train your Power Source item. <a href="item-upgrades.html#item-attunement-candidate">'
            'Conversion and requirements</a>.</p>'),
        'recent-changes': ('<h2 id="item-attunement-candidate">December 3, 2026 — Item Attunement candidate</h2>'
            '<p><strong>Not released:</strong> A new General AA converts one unspent AA point per '
            'activation into Power Source item experience at the character’s current focused-AA rate. '
            'Source and automated verification are available; deployment, signed client text and '
            'player acceptance are pending. <a href="item-upgrades.html#item-attunement-candidate">'
            'Candidate instructions</a>.</p>'),
    }
    for name, section in changes.items():
        path = wiki/'articles'/f'{name}.json'
        article = json.loads(path.read_text(encoding='utf-8'))
        if 'id="item-attunement-candidate"' in article['body']:
            raise ValueError(f'{name}: candidate section already exists')
        article['body'] = section+'\n'+article['body'] if name == 'recent-changes' else article['body']+'\n'+section
        article['sources'].append('docs/releases/item-attunement-20261203/README.md; source candidate only, not deployed')
        article.setdefault('keywords', []).append('Item Attunement')
        article['updated'] = '2026-12-03'
        path.write_text(json.dumps(article, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--wiki', type=Path, default=ROOT/'wiki')
    update(parser.parse_args().wiki)
