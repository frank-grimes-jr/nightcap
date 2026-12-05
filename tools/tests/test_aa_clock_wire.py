"""Exercise the actual RoF2 AA rank encoder, including all variable-length fields."""
import unittest

import test_free_trade as native


class AAClockWire(unittest.TestCase):
    def test_rank_group_count_and_following_payload(self):
        source = (native.CODE / 'common/patches/rof2.cpp').read_text(encoding='utf-8')
        encoder = native.body(source, 'ENCODE(OP_SendAATable)').replace(
            'ENCODE(OP_SendAATable)', 'void encode(EQApplicationPacket **p, Destination *dest)')
        native.FreeTradeTests.compile_run(self, r'''
#include "common/aa_clock_projection.h"
#include <cassert>
#include <cstring>
#include <vector>
using int32 = int32_t;
using uint32 = uint32_t;
constexpr int OP_SendAATable = 1;
namespace structs { struct SendAA_Struct { char bytes[116]; }; struct AA_Ability { char bytes[16]; }; }
struct AARankEffect_Struct { uint32 words[4]; };
struct AARankInfo_Struct {
 int id=17, upper_hotkey_sid=0, lower_hotkey_sid=0, title_sid=0, desc_sid=0, level_req=0, cost=0;
 int seq=0, current_level=0, total_prereqs=0, type=9, spell=13, spell_type=0, spell_refresh=300;
 int classes=0x100, max_level=1, prev_id=0, next_id=0, total_cost=0, grant_only=0, charges=0;
 int expansion=0, category=0, total_effects=0;
};
struct EQApplicationPacket {
 std::vector<uint8_t> bytes;
 uint8_t *pBuffer;
 size_t pos=0;
 EQApplicationPacket(int,size_t size):bytes(size),pBuffer(bytes.data()) {}
 void SetReadPosition(size_t n){pos=n;}
 uint32 ReadUInt32(){uint32 n;assert(pos+4<=bytes.size());std::memcpy(&n,pBuffer+pos,4);pos+=4;return n;}
 void WriteUInt32(uint32 n){assert(pos+4<=bytes.size());std::memcpy(pBuffer+pos,&n,4);pos+=4;}
 void WriteSInt32(int32 n){WriteUInt32(static_cast<uint32>(n));}
 void WriteUInt8(int n){assert(pos<bytes.size());pBuffer[pos++]=static_cast<uint8_t>(n);}
};
struct Destination {
 EQApplicationPacket *packet=nullptr;
 void FastQueuePacket(EQApplicationPacket **p){packet=*p;*p=nullptr;}
};
''' + encoder + r'''
int main(){
 for(int slot:{0,99,NightcapAAClock::Unassigned}){
  for(int extras:{0,2}){
   AARankInfo_Struct rank;
   rank.spell_type=slot;rank.total_effects=rank.total_prereqs=extras;
   auto *in=new EQApplicationPacket(0,sizeof(rank)+24*extras);
   std::memcpy(in->pBuffer,&rank,sizeof(rank));in->pos=sizeof(rank);
   for(int i=0;i<4*extras;++i)in->WriteUInt32(40+i);
   for(int i=0;i<2*extras;++i)in->WriteUInt32(60+i);
   Destination dest;encode(&in,&dest);assert(!in);
   auto &out=*dest.packet;
   const auto additional=extras?8:0;
   const bool has_clock=slot!=NightcapAAClock::Unassigned;
   assert(out.pos==out.bytes.size());
   assert(out.pos==116u+additional+16*extras-(has_clock?0:4));
   out.SetReadPosition(53u+additional);
   assert(out.ReadUInt32()==9 && out.ReadUInt32()==13);
   assert(out.ReadUInt32()==(has_clock?1u:0u));
   if(has_clock)assert(out.ReadUInt32()==static_cast<uint32>(slot));
   assert(out.ReadUInt32()==300 && out.ReadUInt32()==0x100);
   out.SetReadPosition(out.bytes.size()-16*extras-4);
   assert(out.ReadUInt32()==static_cast<uint32>(extras));
   for(int i=0;i<4*extras;++i)assert(out.ReadUInt32()==static_cast<uint32>(40+i));
   delete dest.packet;
  }
 }
}
''')
