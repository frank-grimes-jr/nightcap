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
#include "common/raid_augment.h"
#include "common/sale_satchel.h"
namespace EQ { struct ItemData { int ID=42, LoreGroup=0; bool LoreFlag=false; }; }
constexpr int invWhereSharedBank=1, INVALID_INDEX=-1;
struct Inventory {
 int HasItem(int, int, int) const { return 23; }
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
 for (int sample = 963197; sample <= 963216; ++sample) {
 const int id = sample == 963198 ? 900629 : sample == 963197 ? 900630 : sample;
 for (int group : {-1, 0, 42, 1000, 2147483647}) {
  for (bool disable_lore : {false, true}) {
   struct { int loregroup; } e{group};
   EQ::ItemData item;
   item.ID = id;
""" + '\n'.join(assignments) + r"""
   const int expected = (id == 900629 || id == 900630 || (id >= 963200 && id <= 963215)) ? -1 : (disable_lore ? 0 : group);
   assert(item.LoreGroup == expected);
   assert(item.LoreFlag == (expected != 0));
   for (bool pets : {false, true})
    assert(client.CheckLoreConflict(&item, pets) == (expected != 0));
   assert(e.loregroup == group);
  }
 }
 }
 assert(!client.CheckLoreConflict(nullptr, true));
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
