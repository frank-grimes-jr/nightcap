"""Run the actual native compatibility and ornament predicates on all dungeon gear."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'docs/dungeons/sockets-20261209')]
from socket_policy import plan
from test_classic_socket_stacking import fixture, body, entry, root, compile_native


class NativeDungeonSockets(unittest.TestCase):
    def test_actual_masks_and_ornament_positions(self):
        # Type 7 Decayed Froglok Eye, type 22 Understone Heart, and all
        # supported ordinary/cosmetic slot masks. No live inventory involved.
        lines=[]
        for row in plan():
            types=row['after'][::2]
            lines.append('{'+','.join(map(str,[row['id'],row['kind'],row['slots'],*types]))+'}')
        program=fixture.replace('common/visible_ornaments.h',(root/'common/visible_ornaments.h').as_posix())+body+entry
        program+='''
struct Reward {int id,kind,slots,types[3];};
const Reward gear[]={'''+',\n'.join(lines)+'''};
int main(){
 int hunt=0,arm=0,held=0,stat=0;
 for(const auto &row:gear){
  EQ::ItemInstance host,aug;
  host.data.Slots=row.slots; host.data.ItemType=row.kind;
  for(int i=0;i<3;++i){
   host.data.AugSlotType[i]=row.types[i];
   host.data.AugSlotVisible[i]=row.types[i]!=0;
  }
  int cosmetic=NightcapOrnaments::Socket(host.data);
  assert(cosmetic==(row.types[1] ? 1 : -1));
  bool armor=row.kind==10;
  assert(host.IsAugmentSlotAvailable(armor ? 64 : 8,0));
  assert(!host.IsAugmentSlotAvailable(armor ? 8 : 64,0));
  assert(!host.IsAugmentSlotAvailable(1<<21,0));
  assert(!host.IsAugmentSlotAvailable(1<<21,1));
  assert(host.IsAugmentSlotAvailable(1<<21,2)==bool(row.slots & 921732));
  for(int i=3;i<6;++i) assert(!host.IsAugmentSlotAvailable(64|8|(1<<21)|(1<<20)|(1<<19),i));
  if(cosmetic>=0) assert(host.IsAugmentSlotAvailable(armor ? 1<<20 : 1<<19,cosmetic));
  if(row.id==960229 || row.id==960082){
   aug.type=64;aug.data.Slots=2070526;
   Request stat_insert{0,AugmentActions::Insert};
   assert(allowed(&host,&aug,&stat_insert));
   aug.type=1<<21;aug.data.Slots=921732;
   Request hunt_insert{2,AugmentActions::Insert};
   assert(allowed(&host,&aug,&hunt_insert)==(row.id==960229));
  }
  hunt+=row.types[2]==22;arm+=row.types[1]==21;
  held+=row.types[1]==20;stat+=row.types[0]==7;
 }
 assert(hunt==88 && arm==100 && held==144 && stat==246);
}
'''
        with tempfile.TemporaryDirectory() as d:
            subprocess.run([str(compile_native(Path(d),program))],check=True)


if __name__=='__main__':
    unittest.main()
