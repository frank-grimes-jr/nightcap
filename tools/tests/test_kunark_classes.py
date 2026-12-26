"""Use the actual action gate and original levels, including shared-ID denials."""
import csv
import sys
import tempfile
import unittest
from pathlib import Path

from test_gameplay_policies import ROOT, ZONE, function
import test_multiclass_spell_access
import test_personal_progression_native
sys.path.insert(0, str(ROOT / 'tools'))
import kunark_classes as k


class Kunark(unittest.TestCase):
    compile_and_run = test_multiclass_spell_access.SpellAccess.compile_and_run

    def test_roster(self):
        self.assertEqual(k.generate(), k.HEADER.read_text())
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / 'mutated.csv'
            copy.write_text(k.ROSTER.read_text().replace('hold', 'allow', 1))
            with self.assertRaises(ValueError):
                k.generate(copy)

    def test_full_progression_fixture(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            test_personal_progression_native.emit(folder)
            self.compile_and_run((folder / 'test.cpp').read_text(), 'c++20')

    def test_all_classes_in_every_slot(self):
        with k.ROSTER.open(encoding='utf8') as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 727)
        cases = []
        counts = [0] * 16
        for r in rows:
            cls = k.CLASSES.index(r['class']) + 1
            allow = r['decision'] in ('allow', 'continuity')
            counts[cls-1] += allow
            cases.append('{%s,%d,%s,%d},' % (r['id'], cls, r['level'], allow))
        self.assertEqual(counts, [9,32,16,8,18,33,8,19,6,37,29,38,32,28,36,12])
        native = (ZONE / 'nightcap_progression.cpp').read_text()
        self.compile_and_run(r"""
#include <cassert>
#include <vector>
#include "personal_era_policy.h"
#include "spell_class_catalog.h"
#include "kunark_classes.h"
#include "velious_classes.h"
#include "pet_class_policy.h"
struct Client {
	std::vector<uint8_t> held;
	int global=1, earned=1, level=60;
	bool GetGM() { return false; }
	int GetLevel() { return level; }
	auto GetMulticlassList() { return held; }
	int GetSpellMinLevel(uint32_t id) {
		int best=255;
		for(auto c:held) best=std::min<int>(best,NightcapSpellClasses::Level(id,c));
		return best;
	}
};
int EffectiveEra(Client *c) { return NightcapPersonalEra::EffectiveEra(c->global,c->earned); }
int LevelCap(Client *c,int level) {
	return std::min(level,NightcapPersonalEra::LevelCap(NightcapPersonalEra::EffectiveEra(c->global,c->earned)));
}
""" + function(native, 'bool AllowsSpell(') + r"""
struct Case {uint32_t id; uint8_t cls; int level; bool allow;};
constexpr Case cases[] = {
""" + '\n'.join(cases) + r"""
};
int main(){
	Client c;
	for(auto r:cases) for(int slot=0;slot<3;slot++){
		c.held={0,0,0};c.held[slot]=r.cls;
		c.level=r.level-1;assert(!AllowsSpell(&c,r.id));
		c.level=r.level;c.global=0;assert(!AllowsSpell(&c,r.id));
		c.global=1;c.earned=0;assert(!AllowsSpell(&c,r.id));
		c.earned=1;assert(AllowsSpell(&c,r.id)==r.allow);
		c.level=60;assert(AllowsSpell(&c,r.id)==r.allow);
		c.held.clear();assert(!AllowsSpell(&c,r.id));
	}
	int checked=0;
	for(auto &s:NightcapSpellClasses::Catalog) for(uint8_t cls=1;cls<=16;cls++){
		auto level=s.levels[cls-1]; if(level==0 || level>50) continue;
		c.held={cls};c.level=level;c.global=0;assert(AllowsSpell(&c,s.id));
		c.global=1;assert(AllowsSpell(&c,s.id));++checked;
	}
	assert(checked==1838);
	c.level=60;c.held={3,1,4};assert(AllowsSpell(&c,4585));
	c.held={3,4};assert(!AllowsSpell(&c,4585));
	c.held={2};assert(AllowsSpell(&c,1538)&&!AllowsSpell(&c,1536));
	c.held={17};assert(AllowsSpell(&c,44381)&&AllowsSpell(&c,44382));
	assert(!AllowsSpell(&c,44383)&&!AllowsSpell(&c,999999));
	for(auto id:{2623,2626,2627,2631}){
		auto lv=NightcapSpellClasses::Level(id,15);
		assert(NightcapPetClasses::Resolve(id,lv,{1,2,15})==15);
		assert(!NightcapPetClasses::Resolve(id,lv-1,{1,2,15}));
	}
}
""", 'c++20')

    def test_reward_boundaries(self):
        source = (ZONE / 'spawn2.cpp').read_text()
        self.assertIn('era >= 1 && !npc->IsResumedFromZoneSuspend()', source)
        self.assertLess(source.index('npc->AddLootTable();'), source.index('NightcapKunark::Reward'))
        self.compile_and_run(r"""
#include <cassert>
#include <set>
#include "kunark_rewards.h"
int main(){
	using namespace NightcapKunark;
	std::set<uint32_t> items;
	for(auto &s:Sources){
		auto fail=[](){assert(false);return 0;};
		assert(!Reward(0,s.zone,0,0,s.spawn,s.npc,s.table,fail));
		if(s.npc!=89154) assert(!Reward(1,s.zone,1,0,s.spawn,s.npc,s.table,fail));
		assert(!Reward(1,s.zone,0,1,s.spawn,s.npc,s.table,fail));
		assert(!Reward(1,s.zone,0,0,0,s.npc,s.table,fail));
		assert(!Reward(1,s.zone,0,0,s.spawn,s.npc,0,fail));
		assert(!Reward(1,s.zone,0,0,s.spawn,999220,s.table,fail));
		int a=0,b=0;
		for(int roll=1;roll<=100;roll++){
			auto id=Reward(1,s.zone,0,0,s.spawn,s.npc,s.table,[roll]{return roll;});
			if(s.npc==89154) assert(Reward(1,s.zone,42,0,s.spawn,s.npc,s.table,[roll]{return roll;})==id);
			if(id){items.insert(id);assert(id==s.first||id==s.second);}
			a+=id==s.first;b+=id==s.second;
		}
		assert(a==s.chance_each && b==s.chance_each);
	}
	const std::set<uint32_t> expected={59902,59903,59904,7723,7726,7727,7731,19530,19531,19537,19538,26957};
	assert(items==expected);
}
""")
