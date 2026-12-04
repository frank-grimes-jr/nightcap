"""Native AA conversion, synthetic catalog and paid inventory SQL contracts."""
import sys
import unittest
from pathlib import Path
import test_free_trade as native

sys.path.insert(0, str(native.ROOT / 'tools'))


class ItemXPAA(unittest.TestCase):
    def test_conversion_and_catalog(self):
        native.FreeTradeTests.compile_run(self, r'''
#include "common/item_xp_aa.h"
#include "common/aa_progression.h"
#include <cassert>
#include <memory>
#include <string>
#include <unordered_map>
#include <vector>
struct Rank {
 int id=0,upper_hotkey_sid=0,lower_hotkey_sid=0,title_sid=0,desc_sid=0,cost=0,
 level_req=0,spell=0,spell_type=0,recast_time=0,prev_id=0,next_id=0,
 current_value=0,expansion=0,total_cost=0;
 Rank *prev=nullptr,*next=nullptr; void *base_ability=nullptr;
};
struct Ability {
 int id=0,category=0,classes=0,races=0,deities=0,drakkin_heritage=0,status=0,
 type=0,charges=0,first_rank_id=0;
 bool grant_only=false,reset_on_death=false,auto_grant_enabled=false;
 std::string name; Rank *first=nullptr;
};
int main() {
 using namespace NightcapItemXPAA;
 for (uint32_t span : {100u,1001u,1000000u,4000000000u}) {
  const auto xp=ExperienceForPoint(1,1+uint64_t(span),20);
  assert(xp==(uint64_t(span)+19)/20);
  assert(AAProgression::Award(xp,0,1,1,50,100,10,20,1000000,
   [span](uint16_t level){return uint64_t(1)+(level-1)*uint64_t(span);})>=1000000);
 }
 assert(ExperienceForPoints(1,1001,20,55)==2750);
 assert(ExperienceForPoints(1,1001,20,0)==0);
 assert(ExperienceForPoints(1,1001,20,UINT32_MAX)==uint64_t(50)*UINT32_MAX);
 assert(ExperienceForPoints(0,UINT64_MAX,1,2)==0);
 assert(!ExperienceForPoint(0xFFFFFFFF,0xFFFFFFFF,20));
 assert(!ExperienceForPoint(100,100,20));
 assert(!ExperienceForPoint(101,100,20));
 assert(!ExperienceForPoint(0,100,0));
 assert(ExperienceForPoint(0,100,2000)==1); // native rule clamp is 1000
 std::unordered_map<int,std::unique_ptr<Ability>> abilities;
 std::unordered_map<int,std::unique_ptr<Rank>> ranks;
 assert(Install(abilities,ranks));
 assert(abilities.size()==1 && ranks.size()==1);
 const auto &a=*abilities.at(Family); const auto &r=*ranks.at(RankID);
 assert(a.first_rank_id==RankID && a.type==1 && a.classes==0x3fffe);
 assert((a.deities & 65536)!=0); // Veeshan is the seventeenth deity bit
 assert(!a.charges && !a.grant_only && !r.cost && r.spell==8);
 assert(r.title_sid==StringID && r.desc_sid==StringID && r.recast_time==0);
 assert(!Install(abilities,ranks));
 abilities.clear(); assert(!Install(abilities,ranks)); // orphan rank collision
 ranks.clear(); auto dangling=std::make_unique<Rank>();dangling->next_id=RankID;
 ranks.emplace(12,std::move(dangling));
 assert(!Install(abilities,ranks)); // another family's dangling chain must not claim this rank
}
''')

    def test_paid_sql_guards_wallet_and_complete_item(self):
        native.FreeTradeTests.compile_run(self, r'''
#include "common/item_xp_inventory.h"
#include <cassert>
int main() {
 using namespace NightcapItemXP;
 NightcapBazaar::Row before={"7","21","1001","32767","123","1","2","3","4","5","6","1","","8","9","-10","42"};
 auto after=before; after[12]="6162";
 auto sql=PaidUpdateSQL(before,after,3,10,2,123,456);
 assert(sql.find("UPDATE inventory JOIN character_data") == 0);
 assert(sql.find("character_data.aa_points=0")!=std::string::npos);
 assert(sql.find("character_data.aa_points_spent=13")!=std::string::npos);
 assert(sql.find("character_data.e_expended_aa_spent=5")!=std::string::npos);
 assert(sql.find("character_data.aa_points_spent=10")!=std::string::npos);
 assert(sql.find("character_data.aa_exp=123")!=std::string::npos);
 assert(sql.find("character_data.exp=456")!=std::string::npos);
 assert(sql.find("inventory.`slot_id`=21")!=std::string::npos);
 assert(sql.find("inventory.`augment_six`=6")!=std::string::npos);
 assert(sql.find("guid")==std::string::npos);
 assert(PaidUpdateSQL(before,after,0,10,2,123,456).empty());
 assert(PaidUpdateSQL(before,after,3,UINT32_MAX,2,123,456).empty());
 assert(PaidUpdateSQL(before,after,3,10,UINT32_MAX,123,456).empty());
 assert(PaidUpdateSQL(before,after,3,UINT32_MAX-2,2,123,456).empty());
 assert(PaidUpdateSQL(before,after,3,10,UINT32_MAX-2,123,456).empty());
 assert(!PaidUpdateSQL(before,after,3,UINT32_MAX-3,UINT32_MAX-3,123,456).empty());
 before[1]="22"; assert(PaidUpdateSQL(before,after,3,10,2,123,456).empty());
}
''')

    def test_client_strings(self):
        from item_xp_aa_client import strings, STRING_ID, LEGACY_DESCRIPTION, DESCRIPTION
        raw=b'1^1^Keep exactly\r\n'
        updated=strings(raw)
        self.assertTrue(updated.startswith(raw))
        self.assertIn(f'{STRING_ID}^1^Item Attunement'.encode(), updated)
        self.assertEqual(strings(updated), updated)
        legacy = (raw + f'{STRING_ID}^4^{LEGACY_DESCRIPTION}^0\r\n'.encode()
                  + b'50002^4^Keep trailing text\n')
        migrated = strings(legacy)
        self.assertIn(f'{STRING_ID}^4^{DESCRIPTION}^0\r\n'.encode(), migrated)
        self.assertIn(b'50002^4^Keep trailing text\n', migrated)
        self.assertTrue(migrated.startswith(raw))
        self.assertEqual(strings(migrated), migrated)
        self.assertIn(b'all unspent AA points in one click', migrated)
        self.assertIn(b'No confirmation.', migrated)
        with self.assertRaises(ValueError):
            strings(raw+f'{STRING_ID}^1^Another AA\n'.encode())


if __name__ == '__main__':
    unittest.main()
