import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core import Lookup, validate_query, validate_limit


class Lookups(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parents[1])
        self.root = Path(self.temp.name)
        (self.root / 'docs').mkdir()
        (self.root / 'docs/a.md').write_text('Gateway supervisor October 9\n', encoding='utf-8')
        self.lookup = Lookup(self.root)

    def tearDown(self):
        self.lookup.docs.close()
        self.temp.cleanup()

    def test_docs_refresh_and_delete(self):
        self.assertEqual(len(self.lookup.search('gateway')['matches']), 1)
        (self.root / 'docs/a.md').write_text('Replacement evidence', encoding='utf-8')
        self.assertEqual(self.lookup.search('gateway')['matches'], [])
        (self.root / 'docs/a.md').unlink()
        self.assertEqual(self.lookup.search('replacement')['matches'], [])

    def test_fts_input_is_not_query_syntax(self):
        self.assertEqual(self.lookup.search('gateway OR missing')['matches'], [])

    def test_production_reload_warns_without_execution(self):
        result = self.lookup.reload('npc_types', 'production')
        self.assertFalse(result['executed'])
        self.assertIn('WHOLE', result['notes'][0])

    def test_known_reload_requires_an_actionable_mapping(self):
        for target in ('local', 'production'):
            with self.subTest(target=target):
                result = self.lookup.reload(' NPC_TYPES ', target)
                self.assertTrue(result['guidance'], 'a warning alone is insufficient')
                self.assertEqual(result['status'], 'known')
                self.assertFalse(result['executed'] or result['runtime_verified'])
                entry, = result['guidance']
                self.assertIn('zone', entry['cached_in'].lower())
                self.assertIn('npc_types', entry['changed'])
                self.assertIn('saved', entry['apply'].lower())
                self.assertIn('supported' if target == 'production' else 'LocalDev', entry['apply'])

    def test_reload_unknown_is_explicit_and_never_executes(self):
        for name in ('npc_typ', 'not_a_table', 'type'):
            result = self.lookup.reload(name, 'local')
            self.assertEqual(result['status'], 'unknown')
            self.assertEqual(result['guidance'], [])
            self.assertFalse(result['executed'])
        with self.assertRaises(ValueError):
            self.lookup.reload('npc_types', 'staging')

    def test_all_content_tables_have_guidance(self):
        from core import TABLES
        for table in TABLES:
            for target in ('local', 'production'):
                result = self.lookup.reload(table, target)
                self.assertEqual(result['status'], 'known', (target, table))
                self.assertTrue(result['guidance'][0]['apply'].strip())

    def test_exact_exported_binding(self):
        zone = self.root / 'akk-stack/code/zone'
        zone.mkdir(parents=True)
        (zone / 'perl_client.cpp').write_text('package.add("CharacterID", &Perl_Client_CharacterID);\n')
        self.assertEqual(len(self.lookup.quest_api('CharacterID')['bindings']), 1)
        self.assertEqual(self.lookup.quest_api('GetCharacterID')['bindings'], [])

    def test_bad_inputs(self):
        for query in ('', 'x' * 121, 'a\nb'):
            with self.assertRaises(ValueError):
                validate_query(query)
        for limit in (0, 21, True):
            with self.assertRaises(ValueError):
                validate_limit(limit)

    def test_path_escape_rejected(self):
        with self.assertRaises(ValueError):
            self.lookup.source(self.root.parent)


if __name__ == '__main__':
    unittest.main()
