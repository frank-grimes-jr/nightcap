if name=='native_harness':
 s=s.replace('recipient["test_character_id"]=937399;', '''recipient["test_character_id"]=input.value("answer_test",false)?928002:937399;''').replace('second->SetName("EpicRecipient");','''second->SetName(input.value("answer_test",false)?"Fixture":"EpicRecipient");
     second->GetPP().exp=second->GetEXPForLevel(second->GetLevel())+1000;''')
else:
 s='#include "zone/worldserver.h"\n#include "common/net/packet.h"\nextern WorldServer worldserver;\nstatic Resurrect_Struct offer{}; static int completed=0, shown=0;\n'+s
 s=s.replace(' if(app->size!=sizeof(Resurrect_Struct)', ''' if(opcode==OP_RezzComplete || entity_list.GetClientByName("Fixture")){
  RezzPlayer_Struct r{}; r.rezzopcode=opcode;r.exp=xp;r.dbid=dbid;r.rez=*(Resurrect_Struct*)app->pBuffer;
  EQ::Net::StaticPacket p(&r,sizeof(r)); worldserver.HandleMessage(ServerOP_RezzPlayer,p);
  if(opcode==OP_RezzComplete){++completed;return true;}
 }
 if(app->size!=sizeof(Resurrect_Struct)''')
 s=s.replace('if (release_owner &&','''if(p->GetOpcode()==OP_RezzRequest){offer=*(Resurrect_Struct*)p->pBuffer;++shown;}
  if (release_owner &&''',1)
 s=s.replace('   results.push_back({{"id",inst->GetID()', '''   if(action.contains("answer")){
    auto *rc=epic_recipient;
    auto *body=target->CastToCorpse();
    auto initial=rc->GetEXP();
    std::cerr<<"Offer "<<shown<<" pending "<<rc->IsRezzPending()<<" spell "<<offer.spellid<<" zone "<<offer.zone_id<<" x "<<offer.x<<" base "<<initial<<std::endl;
    if(shown && rc->IsRezzPending()){
     for(int i=0;i<2;i++){
      auto *pkt=new EQApplicationPacket(OP_RezzAnswer,sizeof(Resurrect_Struct));
      offer.action=action.at("answer").get<int>();
      memcpy(pkt->pBuffer,&offer,sizeof(offer));
      streams.at(rc)->incoming.push_back(pkt); Advance(50);rc->Process();
      std::cerr<<"Reply "<<i<<" pending "<<rc->IsRezzPending()<<" complete "<<completed<<" rezzed "<<body->IsRezzed()<<" delta "<<(int64_t(rc->GetEXP())-initial)<<" x "<<rc->GetX()<<" hp "<<rc->GetHP()<<" mana "<<rc->GetMana()<<std::endl;
     }
    }
   }
   results.push_back({{"id",inst->GetID()''')
if name=='native_runtime':
 s=s.replace('if(p->GetOpcode()==OP_RezzRequest)', '''if(p->GetOpcode()==OP_RequestClientZoneChange){auto *dest=(RequestClientZoneChange_Struct*)p->pBuffer;std::cerr<<"Destination "<<dest->zone_id<<" "<<dest->x<<" "<<dest->y<<" "<<dest->z<<std::endl;}
  if(p->GetOpcode()==OP_RezzRequest)''')
