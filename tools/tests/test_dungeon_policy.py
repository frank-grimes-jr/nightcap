"""Execute native policy boundaries, stable rolls and collision-free identities."""
from pathlib import Path
import unittest
import test_free_trade as native

class DungeonPolicy(unittest.TestCase):
    def test_raid_combat_uses_native_stats(self):
        zone = native.CODE / "zone"
        hp = native.body((zone / "mob.cpp").read_text(encoding="utf-8"), "int64 Mob::CalcMaxHP(")
        set_hp = native.body((zone / "spells.cpp").read_text(encoding="utf-8"), "void Mob::SetHP(")
        common_damage = native.body((zone / "attack.cpp").read_text(encoding="utf-8"), "void Mob::CommonDamage(")
        self.assertNotIn("NightcapDungeon::", common_damage)
        restore = native.body((zone / "zone_save_state.cpp").read_text(encoding="utf-8"), "inline void LoadNPCState(")
        self.assertIn("n->SetHP(s.hp)", restore)
        native.FreeTradeTests.compile_run(self, r'''
#include <cassert>
#include <cstdint>
using int64 = int64_t;
struct Bonus { int HP = 0, PercentMaxHPChange = 0, FlatMaxHPChange = 0; };
struct Mob {
    int64 base_hp = 1000, max_hp = 0, current_hp = 0;
    Bonus itembonuses, spellbonuses, aabonuses;
    struct {
        bool InCombat() const { return false; }
        void ProcessHPEvent(int64, int64) {}
    } m_combat_record;
    int64 CalcMaxHP();
    void SetHP(int64);
};
#ifdef _MSC_VER
// Native HP formulas truncate fractional bonuses to the integer HP type.
#pragma warning(push)
#pragma warning(disable: 4244)
#endif
''' + hp + '\n#ifdef _MSC_VER\n#pragma warning(pop)\n#endif\n' + set_hp + r'''
int main() {
    Mob npc;
    assert(npc.CalcMaxHP() == 1000);
    npc.SetHP(1350);
    assert(npc.current_hp == 1000);
    npc.SetHP(780);
    assert(npc.current_hp == 780);
    npc.itembonuses.HP = 200;
    npc.spellbonuses.PercentMaxHPChange = 2500;
    npc.aabonuses.FlatMaxHPChange = 50;
    assert(npc.CalcMaxHP() == 1550);
}
''')

    def test_native_policy(self):
        native.FreeTradeTests.compile_run(self, r'''
#include "common/dungeon_policy.h"
#include <cassert>
#include <set>
int main() {
    using namespace NightcapDungeon;
    assert(SharedItem(0,0,Quality(3))==0 && BossItem(0,0,Quality(3))==0);
    assert(Roll(1,1,1,0)==0);
    for (unsigned r=0;r<10000;++r) {
        assert(RollQuality(Mode::Grind,r)==Quality::Normal);
        assert(RollQuality(Mode::Raid,r)==(r<9000?Quality::Polished:Quality::Ascended));
        assert(BossCount(r)==(r<8000?1u:r<9800?2u:3u));
    }
    std::set<unsigned> ids;
    for(unsigned b=0;b<4;++b) for(unsigned d=0;d<24;++d) for(unsigned q=0;q<3;++q)
        assert(ids.insert(SharedItem(b,d,Quality(q))).second);
    for(unsigned z=0;z<DungeonCount;++z) for(unsigned d=0;d<3;++d) for(unsigned q=1;q<3;++q)
        assert(ids.insert(BossItem(z,d,Quality(q))).second);
    assert(ids.size()==426 && *ids.rbegin()<1048576);
    for(auto id:ids) assert(IsReward(id));
    assert(!IsReward(ItemBegin-1) && !IsReward(ItemEnd));
    assert(SharedItem(4,0,Quality::Normal)==0);
    assert(BossItem(0,0,Quality::Normal)==0);
    assert(DungeonCount==23);
    for(unsigned zone=0;zone<DungeonCount;++zone) for(unsigned quality=1;quality<3;++quality) {
        const auto &d=Dungeons[zone]; std::set<unsigned> final_items;
        for(unsigned design=0;design<3;++design) {
            const auto item=FinalBossItem(zone,d.band,design,Quality(quality));
            assert(IsReward(item) && final_items.insert(item).second);
            assert(item==BossItem(zone,design,Quality(quality)));
            assert(item==960288+(zone*3+design)*2+quality-1);
        }
    }
    assert(FinalBossItem(23,0,0,Quality::Polished)==0);
    assert(FinalBossItem(7,4,0,Quality::Polished)==0);
    assert(FinalBossItem(20,3,3,Quality::Polished)==0);
    assert(FinalBossItem(7,0,0,Quality::Normal)==0);
    assert(FinalBossItem(7,0,0,Quality(3))==0);
    for(uint64_t seed=0;seed<10000;++seed) {
        const auto p=BossOrder(seed);
        assert(std::set<unsigned>(p.begin(),p.end()).size()==3);
        assert(Roll(seed,27,1,24)==Roll(seed,27,1,24));
    }
}
''')

if __name__ == '__main__': unittest.main()
