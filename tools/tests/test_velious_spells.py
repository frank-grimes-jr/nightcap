"""Exercise actual compiled Velious merchant and progression gates."""
import csv
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

from test_gameplay_policies import ROOT, ZONE, function
import test_free_trade
import test_multiclass_spell_access

sys.path.insert(0, str(ROOT / 'tools'))
import velious_spells as v


class VeliousSpells(unittest.TestCase):
    def test_reviewed_generation(self):
        self.assertEqual(v.generate(), {'assignments': 77, 'ids': 67, 'offers': 30})
        with tempfile.TemporaryDirectory() as folder:
            copy = Path(folder) / 'changed.csv'
            copy.write_text(v.ROSTER.read_text().replace('Drop', 'Tunnel', 1))
            with self.assertRaises(ValueError):
                v.roster(copy)
        for path in (v.SQL, v.UNDO):
            sql = path.read_text()
            self.assertIn('ROLLBACK;', sql)
            self.assertIn('RESIGNAL;', sql)
            self.assertNotRegex(sql.lower(), r'\b(?:update|replace|truncate|alter)\s+(?:items|npc_types|spells_new)')

    def test_classic_fixture(self):
        path = ROOT / 'tools/tests/fixtures/velious-spells-classic.tsv'
        entries = [tuple(map(int, line.split())) for line in path.read_text().splitlines()]
        self.assertEqual(len(entries), 1747)
        for i, count in enumerate(v.stock.CLASSIC):
            rows = [(s, item) for m, s, item in entries if m == 99300 + i]
            self.assertEqual([s for s, _ in rows], list(range(1, count + 1)))
            digest = hashlib.sha256(','.join(f'{s}:{item}' for s, item in rows).encode()).hexdigest()
            self.assertEqual(digest, v.CLASSIC_DIGESTS[i])
        known = {(m, item) for m, _, item in entries}
        self.assertFalse(any((m, item) in known for m, _, item in v.additions(v.roster())))

    def test_merchant_matrix_and_stale_requests(self):
        offers = v.additions(v.roster())
        class_rows = [(m, s, i, 2) for m, s, i in offers]
        class_rows.extend((m, s, i, 1) for m, s, i, _ in v.stock.additions())
        self.assertEqual(len(class_rows), len({(m, i) for m, _, i, _ in class_rows}))
        entries = ','.join('{%d,%d,%d,%d}' % row for row in class_rows)
        limits = ','.join(map(str, v.stock.CLASSIC))
        test_free_trade.FreeTradeTests.compile_run(self, r'''
#include "common/tunnel_kunark.h"
#include <cassert>
int main() {
	using NightcapTunnel::AllowsStock;
	const unsigned classic[] = {''' + limits + r'''};
	struct Case { unsigned merchant,slot,item; int first; };
	const Case entries[] = {''' + entries + r'''};
	for (int era=0;era<=2;era++) {
		for (unsigned i=0;i<16;i++) {
			assert(!AllowsStock(99300+i,0,19500,era));
			for (unsigned j=1;j<=classic[i];j++) assert(AllowsStock(99300+i,j,1,era));
			assert(!AllowsStock(99300+i,500,19500,era));
		}
		for (const auto &r:entries) {
			assert(AllowsStock(r.merchant,r.slot,r.item,era)==(era>=r.first));
			if (r.first==2) {
				assert(!AllowsStock(r.merchant,r.slot,99999,era));
				assert(!AllowsStock(r.merchant,1,r.item,era));
				assert(!AllowsStock(r.merchant,classic[r.merchant-99300]+1,r.item,era));
			}
		}
		assert(AllowsStock(99299,500,19500,era) && AllowsStock(99316,500,19500,era));
	}
}
''')
        listing = function((ZONE / 'client_process.cpp').read_text(encoding='utf8'),
                           'void Client::BulkSendMerchantInventory(')
        buying = function((ZONE / 'client_packet.cpp').read_text(encoding='utf8'),
                          'void Client::Handle_OP_ShopPlayerBuy(')
        self.assertIn('NightcapProgression::EffectiveEra(this)', listing.split('AllowsStock')[0])
        self.assertIn('!NightcapTunnel::AllowsStock(merchant_id, ml.slot, ml.item, tunnel_era)', listing)
        self.assertIn('!NightcapTunnel::AllowsStock(merchantid, ml.slot, ml.item, NightcapProgression::EffectiveEra(this))', buying)
        self.assertLess(buying.index('AllowsStock'), buying.index('item_id = ml.item;'))

    def test_all_727_class_assignments(self):
        allowed = {(r['class'], r['id']) for r in v.roster()}
        rows = []
        with v.kunark_classes.ROSTER.open(encoding='utf8') as source:
            for row in csv.DictReader(source):
                first = (1 if row['decision'] in ('allow', 'continuity') else
                         2 if (row['class'], row['id']) in allowed else 99)
                rows.append('{%s,%d,%s,%d}' % (row['id'], v.stock.CLASSES.index(row['class']) + 1,
                                             row['level'], first))
        self.assertEqual(len(rows), 727)
        code = function((ZONE / 'nightcap_progression.cpp').read_text(encoding='utf8'), 'bool AllowsSpell(')
        test_multiclass_spell_access.SpellAccess.compile_and_run(self, r'''
#include <cassert>
#include <vector>
#include "personal_era_policy.h"
#include "spell_class_catalog.h"
#include "kunark_classes.h"
#include "velious_classes.h"
struct Client {
	std::vector<uint8_t> held;
	int global=0, earned=0, level=60;
	bool GetGM() { return false; }
	int GetLevel() { return level; }
	auto GetMulticlassList() { return held; }
	int GetSpellMinLevel(uint32_t id) {
		int best=255;
		for (auto c:held) best=std::min<int>(best,NightcapSpellClasses::Level(id,c));
		return best;
	}
};
int EffectiveEra(Client *c) { return NightcapPersonalEra::EffectiveEra(c->global,c->earned); }
int LevelCap(Client *c,int level) {
	return std::min(level,NightcapPersonalEra::LevelCap(EffectiveEra(c)));
}
''' + code + r'''
int main() {
	struct Case { uint32_t id; uint8_t cls; int level,first; };
	constexpr Case cases[] = {''' + ','.join(rows) + r'''};
	Client c;
	for (const auto &r:cases) for (int slot=0;slot<3;++slot) {
		c.held={0,0,0}; c.held[slot]=r.cls;
		for (c.global=0;c.global<=2;c.global++) for(c.earned=0;c.earned<=2;c.earned++) {
			c.level=r.level-1;
			assert(!AllowsSpell(&c,r.id));
			c.level=r.level;
			assert(AllowsSpell(&c,r.id)==(c.global>=r.first && c.earned>=r.first));
		}
		c.global=2;c.earned=2;c.level=60;c.held.clear();assert(!AllowsSpell(&c,r.id));
	}
	c.held={14,12}; c.earned=1; assert(AllowsSpell(&c,1406));
	c.held={12}; assert(!AllowsSpell(&c,1406));
	c.earned=2; assert(AllowsSpell(&c,1406));
	c.held={3}; assert(AllowsSpell(&c,4585)); assert(!AllowsSpell(&c,4590));
	c.held={2}; assert(AllowsSpell(&c,1447)); assert(!AllowsSpell(&c,1536));
}
''', 'c++20')
