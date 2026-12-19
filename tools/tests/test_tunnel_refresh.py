"""Price, stock and world/zone pairing checks for the tunnel market."""
from collections import Counter
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import tunnel_market as market
from test_gameplay_policies import function


class TunnelRefresh(unittest.TestCase):
    def test_era_bands_and_spread(self):
        rows = market.catalog()
        self.assertEqual(len({r[0] for r in rows}), 28)
        self.assertEqual(Counter(r[2] for r in rows), {0: 14, 1: 14})
        for item, pool, era, end, find, ask, bid, source, date in rows:
            self.assertTrue(0 < item < 1048576)
            self.assertEqual((pool, end), ('tunnel', -1))
            self.assertTrue(0 < bid < min(ask, find) <= 2_000_000_000)
            self.assertEqual(ask, bid * 4)
            self.assertEqual((ask % 1000, bid % 1000), (0, 0))
        for i in (5, 6):
            self.assertLess(max(r[i] for r in rows if r[2] == 0),
                            min(r[i] for r in rows if r[2] == 1))
        self.assertTrue({r[0] for r in market.original()} <= {r[0] for r in rows if not r[2]})

    def test_pairing(self):
        code = market.ROOT / 'server-mods/code'
        world = (code / 'world/main.cpp').read_text(encoding='utf-8')
        self.assertIn('Timer market_timer(60000)', world)
        self.assertIn('has_market && market_timer.Check()', world)
        self.assertIn('CALL nightcap_market_refresh({},{},{},0)', world)
        self.assertIn('CALL nightcap_market_rotate({},{},{})', world)
        self.assertIn('INTERVAL 3 HOUR', market.render())
        client = (code / 'zone/client_living_economy.cpp').read_text(encoding='utf-8')
        for name in ['void Client::LivingEconomy(', 'void Client::MarketAnnouncement(']:
            self.assertIn('NightcapProgression::EffectiveEra(this)', function(client, name))
        complete = function(client, 'bool Client::CompleteMarketTrade(')
        self.assertIn('current.epoch != offer.epoch', complete)
        self.assertIn('NightcapMarket::Trade(CharacterID(), offer, MarketEra(), NightcapProgression::EffectiveEra(this)', complete)
