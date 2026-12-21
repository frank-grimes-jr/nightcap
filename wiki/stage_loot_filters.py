"""Overlay the finder on a fresh copy of the complete retained wiki."""
import argparse
import json
from pathlib import Path
import shutil

from changes.article import read_topics


HERE = Path(__file__).resolve().parent
FILES = ('loot_finder.py', 'assets/loot-finder.css', 'assets/loot-finder-model.js',
         'assets/loot-finder.js', 'test_loot_finder.cjs', 'loot_model.py',
         'test_loot_model.py', 'test_loot_browser.cjs')


def replace(body, before, after):
    if body.count(before) != 1:
        raise ValueError(f'Review the current article before replacing {before!r}')
    return body.replace(before, after)


def edit(slug, body):
    if slug == 'index':
        return replace(body, 'Find equipment and its drop sources.',
                       'Find equipment by stat and see where it drops.')
    if slug == 'features':
        return replace(body, 'Filter equipment by class, slot, quality and drop zone.',
                       'Search by item name, class, slot, stat, quality and zone.')
    if slug == 'changes':
        # Preserve all successor comparisons, including the new trophy rules.
        row, = [custom for group in read_topics().values() for rows in group.values()
                for _, target, _, custom in rows if target == 'loot-finder']
        return replace(body, 'Search the wiki by class, slot, zone, quality or enemy. '
                       'Compare the chance per kill with the separate quality roll.', row)
    if slug == 'recent-changes':
        body = replace(body, 'Choose a dragon in the <a href="loot-finder.html">Loot Finder</a> '
                       'to see its drops and rates.', 'Open the <a href="kunark-raids.html#dragon-loot">'
                       'dragon list</a> to see drops and rates.')
        return ('<h2 id="loot-filters-update">December 21, 2026 · Loot finder</h2>'
                '<p>Use the <a href="loot-finder.html">Loot finder</a> to compare items by stat. '
                'Combine a stat with an item name, class, slot, quality or zone. '
                'Select an item to compare NPC levels, classes and locations by zone.</p>' + body)
    raise ValueError(slug)


def stage(base, destination):
    source = base / 'wiki'
    if (source/'loot_capture.py').read_text(encoding='utf8') != (HERE/'loot_capture.py').read_text(encoding='utf8'):
        raise ValueError('Review the active loot capture before pairing')
    if destination.is_relative_to(base):
        raise ValueError('Use a separate directory for the copy')
    shutil.copytree(base, destination, ignore=shutil.ignore_patterns('dist', '__pycache__'))
    wiki = destination / 'wiki'
    for name in FILES:
        shutil.copyfile(HERE/name, wiki/name)
    # Preserve the full site's Type 7 and trophy paragraphs and its own coverage links.
    finder = wiki / 'articles/loot-finder.json'
    current = json.loads(finder.read_bytes())
    edited = json.loads((HERE/'articles/loot-finder.json').read_bytes())
    intro, _ = current['body'].split('<h2 id="how-to-use">')
    _, coverage = current['body'].split('<p>Trakanon drops')
    controls, _ = edited['body'].split('<p>Each percentage')
    current.update(summary=edited['summary'], updated=edited['updated'], keywords=edited['keywords'])
    current['body'] = (intro + controls +
                       '<p>For a specific dragon, select its name in the '
                       '<a id="loot-dragon" href="kunark-raids.html#dragon-loot">Kunark raid guide</a>. '
                       '<strong>Per kill</strong> shows the chance for that encounter.</p>'
                       '<p>Trakanon drops' + coverage)
    finder.write_bytes((json.dumps(current, ensure_ascii=False, indent=2)+'\n').encode())
    for slug in ('index', 'features', 'changes', 'recent-changes'):
        path = wiki / 'articles' / (slug+'.json')
        data = json.loads(path.read_bytes())
        data['body'] = edit(slug, data['body'])
        data['updated'] = '2026-12-21'
        path.write_bytes((json.dumps(data, ensure_ascii=False, indent=2)+'\n').encode())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path, help='Verified paired directory containing wiki and fixtures')
    parser.add_argument('destination', type=Path, help='New private directory outside the source tree')
    args = parser.parse_args()
    stage(args.base.resolve(), args.destination.resolve())
