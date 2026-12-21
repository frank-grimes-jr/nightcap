"""Player text, links, numeric values and editorial boundaries for the simple wiki."""
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import unittest

import build

STATUS = re.compile(
    r'\b(?:live testing|not released|unreleased|(?:un)?verif\w*|validat\w*|'
    r'acceptance|QA|candidate|preview|experimental|being tested|'
    r'needs? (?:more )?test\w*|checks (?:remain|continue)|player Play)\b', re.I)


class Text(HTMLParser):
    def __init__(self, markup):
        super().__init__()
        self.text = []
        self.skip = 0
        self.feed(markup)

    def handle_starttag(self, tag, attrs):
        if tag in ('script', 'style'): self.skip += 1

    def handle_endtag(self, tag):
        if tag in ('script', 'style'): self.skip -= 1

    def handle_data(self, value):
        if not self.skip: self.text.append(value)


class PublicLanguageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = build.build()

    def test_no_public_development_labels(self):
        for path in self.out.glob('*.html'):
            visible = ' '.join(Text(path.read_text(encoding='utf-8')).text)
            self.assertIsNone(STATUS.search(visible), path.name)

    def test_search_has_no_internal_release_status(self):
        for item in json.loads((self.out/'search-index.json').read_text(encoding='utf-8')):
            self.assertNotIn('status', item, item['slug'])
            self.assertIsNone(STATUS.search(item['title']+' '+item['summary']+' '+item['text']), item['slug'])

    def test_prose_sentence_limits(self):
        class Prose(HTMLParser):
            def __init__(self, markup):
                super().__init__()
                self.blocks, self.stack, self.ordered = [], [], 0
                self.feed(markup)

            def handle_starttag(self, tag, attrs):
                if tag == 'ol': self.ordered += 1
                if tag in ('p', 'li'):
                    if self.stack: self.stack[-1]['nested'] = True
                    self.stack.append(dict(tag=tag, parts=[], nested=False,
                        limit=20 if tag == 'li' and self.ordered else 25))

            def handle_endtag(self, tag):
                if tag in ('p', 'li') and self.stack and self.stack[-1]['tag'] == tag:
                    block = self.stack.pop()
                    if not block['nested']: self.blocks.append(block)
                if tag == 'ol': self.ordered -= 1

            def handle_data(self, value):
                if self.stack: self.stack[-1]['parts'].append(value)

        for article in build.load_articles():
            for block in Prose(article['body']).blocks:
                prose = re.sub(r'\s+', ' ', ''.join(block['parts'])).strip()
                for sentence in re.split(r'(?<=[.!?])\s+', prose):
                    self.assertLessEqual(len(sentence.split()), block['limit'],
                        (article['slug'], sentence))

    def test_item_values_and_catalogs_are_unchanged(self):
        # Compare the exact released inputs, not prose or hand-copied expectations.
        contract = json.loads((build.ROOT.parent/'docs/releases/wiki-simple-ste-20261113/public-contract.json').read_text(encoding='utf-8'))
        for name, digest in contract['inputs'].items():
            self.assertEqual(hashlib.sha256((build.ROOT/name).read_bytes()).hexdigest(), digest, name)

    def test_old_published_urls_and_fragments_are_preserved(self):
        from test_wiki import Page
        contract = json.loads((build.ROOT.parent/'docs/releases/wiki-simple-ste-20261113/public-contract.json').read_text(encoding='utf-8'))
        for name, original_ids in contract['anchors'].items():
            current = self.out/name
            self.assertTrue(current.exists(), name)
            after = Page(current.read_text(encoding='utf-8'))
            # Removed shell controls have no article bookmark semantics.
            ids = set(original_ids)-{'path-begin','path-build','path-gear','path-explore',
                'heading-begin','heading-build','heading-gear','heading-explore','explore-title',
                'saved-heading','handbook'}
            self.assertTrue(ids <= set(after.ids), (name, sorted(ids-set(after.ids))))


if __name__ == '__main__': unittest.main()
