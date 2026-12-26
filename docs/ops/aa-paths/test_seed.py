import unittest
from unittest.mock import patch
import coordinates
import seed


class SeedControls(unittest.TestCase):
    def test_catalog_only(self):
        self.assertEqual(len(seed.CONTENT), 111)
        self.assertEqual(len(seed.CONTENT), len(set(seed.CONTENT)))
        for name in seed.CONTENT:
            self.assertFalse(name.startswith(('account','character_','login_','guild','inventory','sharedbank')))
        self.assertTrue(set(seed.CONTENT).isdisjoint({
            'nightcap_market_offers','nightcap_market_trades','nightcap_market_state',
            'nightcap_bazaar_items','nightcap_dungeon_loot','nightcap_dungeon_members',
            'nightcap_cooldown_backup_v1','nightcap_lantern_slots','nightcap_archaeology_firsts',
            'nightcap_treasure_maps','nightcap_item_upgrades','nightcap_title_awards',
            'titles','quest_globals','chatchannels','zone_state_spawns','data_buckets'}))
        self.assertIn('char_id <= 0',seed.FILTERED['titles'])
        self.assertIn("password=''",seed.FILTERED['chatchannels'])

    def test_never_seed_existing_or_started_world(self):
        with patch.object(seed,'sql',return_value='character_data') as q:
            with self.assertRaises(AssertionError):
                seed.seed('ignored')
            q.assert_called_once_with(seed.DEST,'SHOW TABLES;')
        with patch.object(seed,'sql',return_value='0\n0\n1'):
            with self.assertRaises(AssertionError):
                coordinates.repair(seed)

    def test_float_repair(self):
        def query(db,q):
            if q.startswith('SELECT COUNT(*)'):return '0\n0\n0'
            if q.startswith('SELECT column_name'):return 'x'
            if q.startswith('SELECT zone,'):
                return 'kael\t'+('-137.9375' if db==seed.ORIGINAL else '-137.93800354003906')
            self.assertEqual(db,seed.DEST)
            self.assertIn("UPDATE `nightcap_waypoints` SET `x`=-137.9375 WHERE `zone`='kael'",q)
            self.assertIn("CAST('-137.93800354003906' AS DOUBLE)",q)
            return '1'
        with patch.object(seed,'sql',side_effect=query), patch.object(coordinates,'TABLES',{'nightcap_waypoints':['zone']}):
            self.assertEqual(coordinates.repair(seed),{'nightcap_waypoints':1})

    def test_never_repair_arbitrary_target(self):
        with patch.object(seed,'DEST',seed.ORIGINAL), patch.object(seed,'sql') as sql:
            with self.assertRaises(AssertionError):
                coordinates.repair(seed)
            sql.assert_not_called()
