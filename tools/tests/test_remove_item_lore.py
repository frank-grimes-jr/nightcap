"""Compile existing native LORE projection and conflict gates for the rule rollout."""
import re
import unittest
import test_free_trade as native


class RemoveItemLoreTests(unittest.TestCase):
    def test_native_projection_and_ownership(self):
        shared = (native.CODE / 'common/shareddb.cpp').read_text()
        assignments = re.findall(r'item\.Lore(?:Group|Flag)\s*=.*?;', shared)
        self.assertEqual(len(assignments), 2)
        gate = native.body((native.CODE / 'zone/inventory.cpp').read_text(),
                           'bool Client::CheckLoreConflict(')
        source = r"""
#include <cassert>
#include <initializer_list>
#include "zone/raid_augment_custody.h"
#include <vector>
#include "common/sale_satchel.h"
namespace EQ { struct ItemData { int ID=42, LoreGroup=0; bool LoreFlag=false; }; }
constexpr int invWhereSharedBank=1, INVALID_INDEX=-1;
struct Item {
 unsigned id;
 unsigned char BagSlots=0;
 Item* children[6]{};
 unsigned GetID() const {return id;}
 const Item* GetItem() const {return this;}
 bool IsClassBag() const {return BagSlots>0;}
 const Item* GetItem(unsigned char i) const {return children[i];}
 const Item* GetAugment(unsigned char i) const {return children[i];}
};
struct Inventory {
 std::vector<Item*> cursor;
 auto cursor_cbegin() const {return cursor.cbegin();}
 auto cursor_cend() const {return cursor.cend();}
 int HasItem(int, int, int) const { return cursor.empty()?23:INVALID_INDEX; }
 int HasItemByLoreGroup(int, int) const { return 23; }
};
struct Client {
 Inventory m_inv;
 bool PetArmorLoreConflict(const EQ::ItemData*) const { return true; }
 bool CheckLoreConflict(const EQ::ItemData* item, bool include_pet_armor);
};
""" + gate + r"""
int main() {
 Client client;
 for (int sample = 963197; sample <= 963328; ++sample) {
 const int id = sample == 963198 ? 900629 : sample == 963197 ? 900630 : sample;
 for (int group : {-1, 0, 42, 1000, 2147483647}) {
  for (bool disable_lore : {false, true}) {
   struct { int loregroup; } e{group};
   EQ::ItemData item;
   item.ID = id;
""" + '\n'.join(assignments) + r"""
   const int offset=(id-963200)%32;
   const bool trophy=id>=963200 && id<=963324 && (offset<16 || (offset>=20 && offset<=28));
   const int expected = (id == 900629 || id == 900630 || trophy) ? -1 : (disable_lore ? 0 : group);
   assert(item.LoreGroup == expected);
   assert(item.LoreFlag == (expected != 0));
   for (bool pets : {false, true})
    assert(client.CheckLoreConflict(&item, pets) == (expected != 0));
   assert(e.loregroup == group);
  }
 }
 }
 assert(!client.CheckLoreConflict(nullptr, true));
 Item filler{1,6}, tier{963232}, bag{2,6}, chest{3};
 EQ::ItemData target{963232,-1,true};
 for(auto* queued:{&tier,&chest,&bag}){
  chest.children[5]=&tier;bag.children[5]=&chest;
  client.m_inv.cursor={&filler,queued};
  assert(client.CheckLoreConflict(&target,false));
  tier.id=963264;assert(!client.CheckLoreConflict(&target,false));tier.id=963232;
 }
 bag.children[5]=&tier;
 assert(client.CheckLoreConflict(&target,false));
}
"""
        native.FreeTradeTests.compile_run(self, source)

    def test_loader_rule_and_client_use_effective_group(self):
        shared = (native.CODE / 'common/shareddb.cpp').read_text()
        self.assertIn('RuleB(Items, DisableLore)', shared)
        codec = (native.CODE / 'common/patches/rof2.cpp').read_text()
        self.assertIn('itbs.loregroup = item->LoreGroup;', codec)


if __name__ == '__main__':
    unittest.main()
