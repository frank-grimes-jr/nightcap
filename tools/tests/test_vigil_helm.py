"""Exercise Camil's shared cache gate and the actual equipped click branch."""
import unittest

import test_free_trade as native


class VigilHelm(unittest.TestCase):
    def test_receipt_and_stale_cache_order(self):
        source = (native.CODE/'zone/chapterhouse_vigil.inc').read_text(encoding='utf8')
        claim = native.body(source, 'void ClaimHelmet(')
        ordered = ['NightcapVigil::Ready', 'ValidDropID', 'tx.Commit()', 'character_advloot_claims',
                   'receipt ownership mismatch', 'CreateItem(NightcapVigil::Helmet,1)',
                   'AscendedHelmet(item->GetItem())', 'NightcapLoot::ReceiveItem(c,*item,{p.receipt})']
        positions = [claim.index(s) for s in ordered]
        self.assertEqual(positions, sorted(positions))
        self.assertEqual(claim.count('ReceiveItem('), 1)
        self.assertIn('TransferResult::Uncertain', claim)

    def test_held_paladin_and_equipped_slot(self):
        source = (native.CODE/'zone/spells.cpp').read_text(encoding='utf8')
        gate = native.body(source, 'if (itm && itm->GetItem() && itm->GetItem()->ID == NightcapVigil::Helmet)')
        native.FreeTradeTests.compile_run(self, r'''
#include "common/chapterhouse_policy.h"
#include <cassert>
namespace EQ { namespace invslot { constexpr unsigned slotHead=2; } }
namespace Chat { constexpr int Yellow=1; }
void Message(int,const char*) {}
struct Item {
 unsigned ID=990500, Classes=4, Slots=4;
 const char* Name="Winged Helm of the Dawn (Ascended)";
 struct {int Effect=9, Type=4, Level2=50;} Click;
 int MaxCharges=-1, CastTime=1000, RecastDelay=300, RecastType=-1;
} data;
struct Inst {Item* GetItem(){return &data;}} equipped;
struct Client {
 unsigned level=50, classes[3]={0,0,0};
 bool equip=true;
 unsigned GetClassMask(){unsigned mask=0; for(auto c:classes) if(c) mask|=1u<<c; return mask;}
 unsigned GetLevel(){return level;}
 bool CanEquipItem(Item*){return equip;}
} player;
Client* CastToClient(){return &player;}
int check(unsigned inventory_slot,Inst* itm=&equipped){
''' + gate + r'''
 return -1; // Other items continue to the ordinary class policy.
}
int main(){
 assert(!NightcapVigil::AscendedHelmet<Item>(nullptr));
 assert(check(2,nullptr)==-1);
 for(int slot=0;slot<3;slot++){
  player.classes[slot]=3;
  assert(check(2)==1 && check(0)==0 && check(22)==0 && check(251)==0);
  player.level=49; assert(check(2)==0);
  player.level=60; assert(check(2)==1);
  player.equip=false; assert(check(2)==0); player.equip=true;
  player.classes[slot]=1; assert(check(2)==0);
 }
 player.classes[2]=3;
 data.Name="Winged Helm of the Dawn"; assert(check(2)==0);
 data=Item{}; data.Click.Effect=87; assert(check(2)==0);
 data=Item{}; data.Click.Type=5; assert(check(2)==0);
 data=Item{}; data.RecastDelay=0; assert(check(2)==0);
 data=Item{}; data.MaxCharges=1; assert(check(2)==0);
 data=Item{}; data.Classes=65535; assert(check(2)==0);
 data=Item{}; data.ID=990510; assert(check(2)==-1);
 data.ID=1013317; assert(check(2)==-1);
}
''')
