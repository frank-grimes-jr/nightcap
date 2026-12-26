"""Keep expansion routing, rewards, objective keys and waypoint catalogs paired."""
import sys
from pathlib import Path
import unittest
import test_free_trade as native

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import kunark_expeditions as k


class KunarkExpeditions(unittest.TestCase):
    def test_content(self):
        text=(k.ROOT/'server-mods/code/zone/kunark_expeditions.h').read_text()
        quest=(k.ROOT/'server-mods/quests/global/999240.pl').read_text(encoding='utf8')
        self.assertEqual(len(set(w['id'] for w in k.POINTS)),26)
        self.assertEqual(sum(len(w['keepers']) for w in k.POINTS),13)
        for w in k.POINTS:
            self.assertIn(w['zone'],quest.split('qw(')[1].split(')')[0].split())
            self.assertEqual(bool(w['keepers']),w['id'] in k.KEEPERS)
            if w['id']==108:self.assertFalse(w['keepers'])
        for index,d in enumerate(k.DUNGEONS,23):
            self.assertIn('{%d,%d,%d,%d,%d,"%s"}'%(d['zone'],d['keeper'],d['band'],len(d['bosses']),index,d['short']),text)
            for i,b in enumerate(d['bosses'],1):
                self.assertIn('{%d,%d,%d,%d,%s,"%s"}'%(d['zone'],b['spawn'],b['npc'],i,str(i==len(d['bosses'])).lower(),b['name']),text)

    def test_native(self):
        native.FreeTradeTests.compile_run(self,r'''
#include "zone/kunark_expeditions.h"
#include <cassert>
using namespace NightcapDungeon;
int main(){
 static_assert(DungeonCount + std::size(Expeditions::Additions)==33);
 assert(!Expeditions::Lookup(108));
 assert(Expeditions::Keeper(22,0,998812)==FindDungeon(186));
 for (const auto& d:Expeditions::Catalog){
  const auto* entry=Expeditions::Keeper(d.zone,0,d.keeper);
  assert(entry && entry==Expeditions::Lookup(d.zone) && entry->index==d.index);
  if(!Expeditions::Kunark(d))continue;
  assert(!Expeditions::Keeper(22,0,d.keeper));
  assert(!Expeditions::Keeper(d.zone,0,999240));
  for(unsigned mode=0;mode<2;++mode)
   for(unsigned design=0;design<SharedDesigns;++design)
    for(unsigned roll:{0u,8999u,9000u,9999u})
     assert(IsReward(SharedItem(d.band,design,RollQuality(Mode(mode),roll))));
 }
}
''')
