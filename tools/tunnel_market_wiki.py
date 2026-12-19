"""Stage the market guide on a private copy of the current player wiki."""
import argparse
import json
from pathlib import Path

LINK = '<a href="tunnel.html#market">Tunnel traders</a>'
SECTION = """<h2 id="market">Tunnel traders</h2>
<p>Ten traders sell equipment. Six traders buy it. Each trader changes both offers every three hours and when the world restarts.</p>
<p>Everyone can trade Classic items. Complete <a href="personal-progression.html">The Road to Kunark</a> on this character to see the second offer. Kunark prices are higher for both sales and purchases.</p>
<p>Watch the auction channel for item links and prices in platinum. Each offer lasts for one trade across all players.</p>
<ul><li><strong>WTS</strong> means the trader sells the item. Empty your cursor. Hail a seller such as Rellan and select <strong>Buy one</strong>.</li>
<li><strong>WTB</strong> means the trader buys the item. Put one unmodified copy on your cursor. Hail a buyer such as Harlon and select <strong>Sell one from cursor</strong>.</li></ul>
<p>If a link expires, hail the trader again. Do not give the trader items or coins through the trade window.</p>
"""


def update(wiki):
    pending = {}
    for slug in ('tunnel', 'features', 'index', 'recent-changes'):
        path = wiki / 'articles' / (slug + '.json')
        article = json.loads(path.read_bytes())
        body = article['body']
        if 'docs/economy/tunnel-market.md' in article['sources']:
            raise ValueError(f'Already staged on {slug}')
        if slug == 'tunnel':
            body = body.replace('<h2 id="class-courts">', SECTION + '<h2 id="class-courts">', 1)
            body = body.replace('Classic stock and prices are unchanged.', 'Classic class merchants keep their original stock and prices.')
        elif slug == 'features':
            body = body.replace('<li id="hub">', '<li>' + LINK +
                                ' buy and sell different equipment every three hours. Complete The Road to Kunark for Kunark offers.</li><li id="hub">', 1)
        elif slug == 'index':
            body = body.replace('Find trainers, merchants and services.', 'Find trainers, merchants and services. ' +
                                LINK + ' change offers every three hours.', 1)
        else:
            body = ('<h2 id="market">December 19, 2026 - Commonlands market</h2><p>' + LINK +
                    ' buy and sell Classic and Kunark gear. Watch the auction channel for new offers and prices.</p>' + body)
        if body == article['body']:
            raise ValueError(f'Review changed source for {slug}')
        article.update(body=body, updated='2026-12-19', status='Not released')
        article['sources'].append('docs/economy/tunnel-market.md')
        pending[path] = article
    for path, article in pending.items():
        path.write_text(json.dumps(article, ensure_ascii=False, indent=2)+'\n', encoding='utf-8', newline='\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('wiki', type=Path)
    update(parser.parse_args().wiki)
