"""Stage travel copy in a private wiki tree. Preserve the current release's anchors."""
import argparse
import json
from pathlib import Path
import re

GUIDE = '<a href="travel.html#kunark-routes">Kunark travel</a>'
NOTICE = '<strong>Test feature.</strong> '
ROUTES = """<h2 id="kunark-routes">Kunark routes from the tunnel</h2>
<p><strong>Test feature.</strong> Complete The Road to Kunark on the character you want to take there. Hail a guide in East Commonlands.</p>
<ul><li><strong>Khalure</strong> offers druid rings in Dreadlands, Skyfire Mountains and Emerald Jungle.</li>
<li><strong>Khaleid</strong> offers wizard spires in the same three zones. The spires and rings have different arrival points.</li>
<li><strong>Merrin</strong> offers Field of Bone. Use <a href="travel.html#recall">Nightcap Recall</a> to return to the tunnel.</li></ul>
<p>These routes go to public zones. Watch for nearby enemies. Approach a crystal to unlock its <a href="waypoints.html">waypoint</a>.</p>"""
BROWSE = """<p><strong>Test feature.</strong> Hail the Waypoint Master in the East Commonlands tunnel. Choose Antonica, Kunark, Odus, Faydwer or Planes. Only groups with available destinations appear. The number beside each group counts your available destinations.</p>
<p>Select a zone to travel. Select <strong>All continents</strong> to go back. You can still say the full zone name.</p>
<p>Look under Antonica for Kael and Chapterhouse. Look under Faydwer for Ocean of Tears and Odus for Erud’s Crossing.</p>"""


def update(wiki):
    pending = {}
    slugs = ['travel', 'waypoints', 'features', 'index', 'tunnel', 'recent-changes']
    if (wiki / 'articles/kunark.json').exists():
        slugs.extend(['kunark', 'kunark-travel'])
    for slug in slugs:
        path = wiki / 'articles' / (slug + '.json')
        article = json.loads(path.read_bytes())
        body = article['body']
        if 'docs/ops/kunark-travel.md' in article['sources']:
            raise ValueError(f'Already staged on {slug}')
        if slug == 'travel':
            body = re.sub(r'(<h2 id="druid-rings">.*?</h2>)<p>Khalure.*?</p>',
                          r'\1<p>Khalure offers Classic druid rings. After The Road to Kunark, you can also travel to Dreadlands.</p>', body)
            body = body.replace('Khaleid offers eight Classic Wizard Spire destinations from the tunnel travel area.',
                                'Khaleid offers eight regular Classic routes. At level 46, you can also choose Plane of Sky or Plane of Fear.')
            body = body.replace('<h2 id="knowledge-bridge">', ROUTES+'<h2 id="knowledge-bridge">')
            body = body.replace('<h2 id="waypoint-travel">Travel to places you have discovered</h2>',
                                '<h2 id="waypoint-travel">Travel to places you have discovered</h2>'
                                '<p>'+NOTICE+'Choose a continent to see your <a href="waypoints.html">attuned destinations</a>.</p>')
            if 'id="kunark-routes"' not in body or 'Plane of Fear' not in body or 'Choose a continent' not in body:
                raise ValueError('Review travel headings and routes')
            article.setdefault('keywords', []).extend(['Khalure', 'Khaleid', 'Merrin', 'Field of Bone', 'Skyfire Mountains', 'Emerald Jungle'])
        elif slug == 'waypoints':
            body = body.replace('</p>', '</p>'+BROWSE, 1)
        elif slug == 'features':
            body = body.replace('Complete the current discovery catalog to earn the Explorer title; progress is personal.',
                                'The original 74 destinations earn the Explorer title. The 26 Kunark destinations earn the Kunark Pathfinder title.')
            body = body.replace('</p>', '</p><p>'+NOTICE+GUIDE+' adds tunnel routes. The Waypoint Master groups your discoveries by continent.</p>', 1)
        elif slug == 'tunnel':
            body = body.replace('</p>', '</p><p>'+NOTICE+'For '+GUIDE+', visit Khalure for rings, Khaleid for spires or Merrin for Field of Bone.</p>', 1)
        elif slug == 'index':
            body = body.replace('Find routes and return options.', 'Find city routes, Kunark travel and waypoints by continent.')
            if 'waypoints by continent' not in body:
                body = body.replace('<h2>Make Norrath your own.', '<p>'+NOTICE+GUIDE+' and waypoints by continent.</p><h2>Make Norrath your own.')
        elif slug == 'kunark':
            body = body.replace('Find the Dreadlands ring and keyless dungeon entrances.',
                                'Find tunnel routes, crystals and keyless dungeon entrances.')
            body = body.replace('for the Dreadlands ring.', 'for the Dreadlands ring. See '+GUIDE+' for more routes on test.')
        elif slug == 'kunark-travel':
            body = body.replace('Merrin handles city travel.', 'Merrin handles city travel.</p><p>'+NOTICE+'See '+GUIDE+
                                ' for Field of Bone and both routes to Dreadlands, Skyfire Mountains and Emerald Jungle.')
            body = body.replace('to return to an attuned destination.', 'to return to an attuned destination. '
                                'On test, choose a continent from the <a href="waypoints.html">waypoint menu</a>.')
        elif slug == 'recent-changes':
            body = ('<h2 id="tunnel-routes">December 18, 2026 - Tunnel travel</h2><p>'+NOTICE+GUIDE+
                    ' adds destinations for Khalure, Khaleid and Merrin. The <a href="waypoints.html">Waypoint Master</a> groups destinations by continent.</p>'+body)
        if body == article['body']:
            raise ValueError('Review the previous article for '+slug)
        article['body'] = body
        article['updated'] = '2026-12-18'
        article['sources'].append('docs/ops/kunark-travel.md')
        pending[path] = json.dumps(article, ensure_ascii=False, indent=2)+'\n'
    for path, text in pending.items():
        path.write_bytes(text.encode('utf-8'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('wiki', type=Path)
    update(parser.parse_args().wiki)
