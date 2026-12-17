"""Check all approved merchant slots and actual list and purchase hooks."""
from pathlib import Path
import sys
import unittest
import test_free_trade as native

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import kunark_tunnel_stock as stock


class TunnelStock(unittest.TestCase):
    def test_class_matrix(self):
        rows = stock.additions()
        self.assertEqual([sum(m==99300+i for m,_,_,_ in rows) for i in range(16)],
                         [9,15,15,8,16,11,8,19,6,15,15,13,13,13,24,10])
        limits = ','.join(map(str,stock.CLASSIC))
        entries = ','.join('{%d,%d}' % (m,s) for m,s,_,_ in rows)
        native.FreeTradeTests.compile_run(self,'''
#include "common/tunnel_kunark.h"
#include <cassert>
using NightcapTunnel::IsKunarkStock;
int main() {
 unsigned old[]={'''+limits+'''};
 unsigned added[][2]={'''+entries+'''};
 for(unsigned i=0;i<16;++i)
  for(unsigned s=1;s<=old[i];++s) assert(!IsKunarkStock(99300+i,s));
 for(auto& r:added){
  assert(r[1]<=500 && IsKunarkStock(r[0],r[1]));
  for(int era=0;era<=1;++era){
   bool blocked=IsKunarkStock(r[0],r[1]) && era<1;
   assert(blocked==(era==0));
  }
 }
 assert(!IsKunarkStock(99299,400) && !IsKunarkStock(99316,400));
}
''')

    def test_both_paths(self):
        zone=stock.ROOT/'server-mods/code/zone'
        display=native.body((zone/'client_process.cpp').read_text(encoding='utf8'),'void Client::BulkSendMerchantInventory(')
        buy=native.body((zone/'client_packet.cpp').read_text(encoding='utf8'),'void Client::Handle_OP_ShopPlayerBuy(')
        for src,mid,target in [(display,'merchant_id','SendItemPacket('),(buy,'merchantid','item_id = ml.item;')]:
            guard=f'NightcapTunnel::IsKunarkStock({mid}, ml.slot) && NightcapProgression::EffectiveEra(this) < 1'
            self.assertLess(src.index(guard),src.index(target))
        self.assertIn('slot_id = ml.slot + 1;',display.split('auto bucket_name')[0])
        self.assertIn('SendMerchantEnd();',buy.split('IsKunarkStock')[1].split('item_id = ml.item;')[0])
