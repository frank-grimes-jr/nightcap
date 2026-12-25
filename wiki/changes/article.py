"""Render the player comparisons in the current simple wiki shell."""
from html import escape
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
DATE = '2026-12-25'


def read_topics():
    return json.loads((HERE / 'topics.json').read_bytes())


def anchor(title):
    return re.sub('[^a-z0-9]+', '-', title.lower()).strip('-')


def markup(text):
    # Plain text in the data file. Only the renderer can emit markup.
    return re.sub(r'(?<!\w)([#/][a-z]+)\b', r'<code>\1</code>', escape(text))


def article():
    index = ['<nav id="categories" class="change-index" aria-label="Change categories">']
    sections = []
    guides = set()
    keywords = ['RoF2', 'Nightcap changes', 'server differences', 'custom changes']
    seen = set()
    for group, categories in read_topics().items():
        index.append(f'<div><strong>{escape(group)}</strong><ul>')
        for title, rows in categories.items():
            name = anchor(title)
            if not rows or not name or name in seen:
                raise ValueError(title)
            seen.add(name)
            keywords.append(title + ' changes')
            index.append(f'<li><a href="#{name}">{escape(title)}</a></li>')
            sections.append(
                f'<section class="change-section" id="{name}">'
                f'<h2><span id="{name}-title">{escape(title)}</span><a href="#categories">Categories ↑</a></h2>'
                f'<table aria-labelledby="{name}-title"><thead><tr><th scope="col">Guide</th>'
                '<th scope="col">Standard RoF2</th><th scope="col">Nightcap</th></tr></thead><tbody>')
            for label, target, base, custom in rows:
                if not re.fullmatch(r'[a-z0-9-]+(#[a-z0-9-]+)?', target):
                    raise ValueError(target)
                slug, sep, fragment = target.partition('#')
                guides.add(slug)
                sections.append(
                    f'<tr><th scope="row"><a href="{slug}.html{sep}{fragment}">{escape(label)}</a></th>'
                    f'<td><span class="mobile-label" aria-hidden="true">RoF2</span>{markup(base)}</td>'
                    f'<td><span class="mobile-label" aria-hidden="true">Nightcap</span>{markup(custom)}</td></tr>')
            sections.append('</tbody></table></section>')
        index.append('</ul></div>')
    index.append('</nav>')
    intro = ('<p>Rain of Fear 2 (RoF2) is the game client. The server sets the rules. '
             'These comparisons use typical EverQuest rules with that client. Other servers can differ.</p>'
             '<p>Choose a category, then select a topic for instructions. '
             'For updates by date, see the <a href="recent-changes.html">Change Log</a>.</p>')
    return dict(slug='changes', title='Changes', category='Getting started', status='Reference',
                updated=DATE, keywords=keywords,
                summary='How Nightcap differs from standard RoF2, from your first class choice to Kunark raids.',
                body=intro + ''.join(index + sections),
                sources=['wiki/changes/topics.json', 'docs/ops/wiki-changes.md'] +
                        ['wiki/catalog.py' if slug == 'zones' else 'wiki/cultural_guide.py' if slug == 'cultural-armor' else 'wiki/articles/' + slug + '.json'
                         for slug in sorted(guides)])


def install(wiki):
    path = wiki / 'build.py'
    source = path.read_text(encoding='utf-8')
    if source.count("('features','Features')") != 2 or source.count("'features','recent-changes'] else") != 1:
        raise ValueError('Review the active navigation before adding Changes')
    # Leave the guide directory inclusion and Change Log route intact.
    source = source.replace("('features','Features')", "('changes','Changes'),('features','Features')")
    source = source.replace("'features','recent-changes'] else", "'features','changes','recent-changes'] else")
    path.write_bytes(source.encode())
    with (wiki / 'assets/simple.css').open('ab') as css:
        css.write(b'\n' + (HERE / 'changes.css').read_bytes().replace(b'\r\n', b'\n'))
    with (wiki / 'articles/changes.json').open('x', encoding='utf-8') as out:
        json.dump(article(), out, indent=2, ensure_ascii=False)
        out.write('\n')
