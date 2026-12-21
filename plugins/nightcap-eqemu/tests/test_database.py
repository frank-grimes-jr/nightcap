import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core import Database, Lookup, compact


class FakeDatabase:
    def __init__(self, rows):
        self.rows, self.calls = rows, []

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def select(self, table, where, params=(), fields=None, limit=21):
        self.calls.append((table, where, params, limit))
        rows = self.rows.get(table, [])
        if where == 'id=%s':
            rows = [r for r in rows if r['id'] == params[0]]
        elif where == 'id>%s ORDER BY id':
            rows = [r for r in rows if r['id'] > params[0]]
        elif where.startswith('id IN ('):
            rows = [r for r in rows if r['id'] in params]
        return rows[:limit]


class Content(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parents[1])
        self.db = FakeDatabase({})
        self.profiles = []
        def factory(profile):
            self.profiles.append(profile)
            return self.db
        self.lookup = Lookup(self.temp.name, factory)

    def tearDown(self):
        self.lookup.docs.close()
        self.temp.cleanup()

    def test_environment_never_falls_back(self):
        result = self.lookup.content('spell', '1', 'production')
        self.assertEqual(self.profiles, ['production'])
        self.assertEqual(result['environment'], 'production')
        with self.assertRaises(ValueError):
            self.lookup.content('spell', '1', 'live')

    def test_injection_is_bound_literal(self):
        query = "x' OR 1=1 --"
        self.lookup.content('npc', query, 'local')
        self.assertNotIn(query, self.db.calls[0][1])
        self.assertEqual(self.db.calls[0][2], (query,))

    def test_wildcards_are_escaped(self):
        self.lookup.content('item', 'a%_!', 'local')
        self.assertEqual(self.db.calls[1][2], ('%a!%!_!!%',))

    def test_ambiguity_is_not_silently_resolved(self):
        self.db.rows['npc_types'] = [{'id': i, 'name': 'Guard'} for i in (1, 2, 3)]
        result = self.lookup.content('npc', 'Guard', 'local', limit=2)
        self.assertEqual(len(result['records']), 2)
        self.assertTrue(result['truncated'])
        self.assertNotIn('related', result)

    def test_aa_ability_id_is_not_rank_id(self):
        self.db.rows = {
            'aa_ability': [{'id': 7, 'name': 'Test AA', 'first_rank_id': 100}],
            'aa_ranks': [{'id': 100, 'next_id': 101}, {'id': 101, 'next_id': 0}],
        }
        result = self.lookup.content('aa', '7', 'local')
        ranks = result['related']['ranks']
        self.assertEqual([r['id'] for r in ranks['records']], [100, 101])
        self.assertFalse(ranks['truncated'])
        self.assertIn(100, next(c[2] for c in self.db.calls if c[0] == 'aa_rank_effects'))

    def test_aa_cycle_is_reported(self):
        self.db.rows = {'aa_ability': [{'id': 1, 'first_rank_id': 10}], 'aa_ranks': [{'id': 10, 'next_id': 10}]}
        result = self.lookup.content('aa', '1', 'local')
        self.assertTrue(result['related']['ranks']['cycle'])

    def test_missing_aa_rank_is_not_a_cycle(self):
        self.db.rows = {'aa_ability': [{'id': 1, 'first_rank_id': 10}]}
        result = self.lookup.content('aa', '1', 'local')
        self.assertFalse(result['related']['ranks']['cycle'])
        self.assertEqual(result['related']['ranks']['missing_rank_id'], 10)

    def test_compact_item_omits_unrequested_fields(self):
        self.assertEqual(compact({'id': 1, 'Name': 'Test', 'unknown': 42}, 'item'), {'id': 1, 'Name': 'Test'})

    def test_reverse_index_rechecks_and_explicitly_refreshes(self):
        self.db.rows['items'] = [{'id': 100, 'Name': 'Scroll', 'scrolleffect': 13}]
        first = self.lookup.spell_items(self.db, 13, 'local', 5)
        self.assertEqual([r['id'] for r in first['records']], [100])
        self.db.rows['items'] = [{'id': 100, 'Name': 'Changed', 'scrolleffect': 14}, {'id': 101, 'Name': 'New', 'scrolleffect': 13}]
        stale = self.lookup.spell_items(self.db, 13, 'local', 5)
        self.assertEqual(stale['records'], [])
        self.assertTrue(stale['new_sources_require_refresh'])
        fresh = self.lookup.spell_items(self.db, 13, 'local', 5, refresh=True)
        self.assertEqual([r['id'] for r in fresh['records']], [101])

    def test_reverse_index_separates_environments(self):
        self.db.rows['items'] = [{'id': 100, 'scrolleffect': 13}]
        self.lookup.spell_items(self.db, 13, 'local', 5)
        self.db.rows['items'] = [{'id': 101, 'scrolleffect': 13}]
        result = self.lookup.spell_items(self.db, 13, 'production', 5)
        self.assertEqual(result['records'][0]['id'], 101)

    def test_spell_compact_keeps_hp_effect_zero(self):
        result = compact({'id': 13, 'effectid1': 0, 'effect_base_value1': 100, 'effectid2': 254, 'classes1': 255}, 'spell')
        self.assertEqual(len(result['effects']), 1)
        self.assertEqual(result['effects'][0]['effectid'], 0)
        self.assertEqual(result['classes'][1], 255)


class DatabaseBoundary(unittest.TestCase):
    def test_read_only_transaction_and_rollback(self):
        connection = Mock()
        cursor = connection.cursor.return_value.__enter__ = Mock(return_value=Mock())
        connection.cursor.return_value.__exit__ = Mock(return_value=False)
        config = {'local': {'host': '127.0.0.1', 'port': 3307, 'user': 'test', 'password': 'private'}}
        with patch('pymysql.connect', return_value=connection):
            with Database('local', config) as db:
                with self.assertRaises(ValueError):
                    db.select('account', 'id=%s', (1,))
            statements = [c.args[0] for c in cursor.return_value.execute.call_args_list]
            self.assertIn('START TRANSACTION READ ONLY, WITH CONSISTENT SNAPSHOT', statements)
            connection.rollback.assert_called_once()
            connection.close.assert_called_once()

    def test_remote_requires_verified_tls(self):
        config = {'production': {'host': 'db.example', 'port': 3306, 'user': 'test', 'password': 'private'}}
        with patch('pymysql.connect') as connect:
            with self.assertRaises(ValueError):
                with Database('production', config):
                    pass
            connect.assert_not_called()


if __name__ == '__main__':
    unittest.main()
