"""Apply the proposed helmet description only in a private copy of the player wiki."""
import argparse
import json
from pathlib import Path


def stage(root):
    pages = {}
    for slug in ('equipment', 'recent-changes'):
        path = root / 'articles' / (slug + '.json')
        page = json.loads(path.read_bytes())
        body = page['body']
        if slug == 'equipment':
            heading = '<h2 id="winged-helmet">Winged Helm of the Dawn</h2>'
            description = ('<p>This Paladin helm has an open face and a short gold nose guard. '
                           'White feathers curve above the silver crown.</p>')
            old = ('<p>This Paladin helm covers your face with a silver mask. '
                   'A gold sun marks the brow between two shorter wings.</p>')
            if body.count(heading + old) != 1 or description in body:
                raise ValueError('Review the current helmet section')
            page['body'] = body.replace(heading + old, heading + description)
        else:
            if not body.startswith('<h2 id="dawn-mask">') or 'id="dawn-white-wings"' in body:
                raise ValueError('Review the latest public helmet entry')
            # Retain the other entries for December 19, including Vigil.
            page['body'] = (
                '<h2 id="dawn-white-wings">December 19, 2026 - Winged Helm of the Dawn</h2>'
                '<p>The <a href="equipment.html#winged-helmet">Winged Helm of the Dawn</a> '
                'shows your face again and has curved white wings.</p>' + body[body.index('<h2 ', 1):])
        page['updated'] = max(page['updated'], '2026-12-19')
        page['sources'].append('docs/helmets/dawn-white-wings.md')
        pages[path] = page
    for path, page in pages.items():
        path.write_bytes((json.dumps(page, ensure_ascii=False, indent=2) + '\n').encode())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('private_wiki', type=Path)
    stage(parser.parse_args().private_wiki)
