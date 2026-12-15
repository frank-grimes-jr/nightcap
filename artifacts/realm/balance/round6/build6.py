from setup import *
o=a/'round6'
s=go('cat','earn_c.cpp').decode()
s=s.replace('{"source",source_id},','{"source",source_id},{"skill",int(skill)},')
s=s.replace('const uint32 combat_start = Timer::GetCurrentTime();\n const int main_disc','''const uint32 combat_start = Timer::GetCurrentTime();
 const int special6=input.value("special6",0), pet6=input.value("pet6",10);
 uint32 next6=0,song6=0;int tune6=0,songs6=0,samples6=0;
 if(special6==7){
  std::unique_ptr<EQ::ItemInstance> arrows(database.CreateItem(8005,100));
  if(!arrows || c->GetInv().PutItem(EQ::invslot::slotAmmo,*arrows)!=EQ::invslot::slotAmmo) throw std::runtime_error("arrow stack failed");
 }
 const int main_disc''')
s=s.replace('c->GetClassPet(10)','c->GetClassPet(pet6)').replace('database.CreateItem(10015,10)','database.CreateItem(input.value("reagent6",10015),10)')
s=s.replace('c->SetTarget(npc);\n\tnpc->AddToHateList(c,1);\n\tconst json initial_state','''if(input.value("pull6",false)){
 c->SetPosition(p[0]+75,p[1],p[2]);c->SetHeading(c->CalculateHeadingToTarget(p[0],p[1]));
 if(!c->CheckLosFN(npc))throw std::runtime_error("No pull LOS");}
 c->SetTarget(npc);
 npc->AddToHateList(c,1);
 const json initial_state''')
s=s.replace('const bool request_mend =','''if(special6>0 && ms>=next6 && !c->IsCasting() && !c->IsStunned() && !c->IsFeared() && !c->IsMezzed() && c->CheckLosFN(npc) && (special6==7 ? !c->CombatRange(npc) : c->CombatRange(npc))){
 auto *packet=new EQApplicationPacket(OP_CombatAbility,sizeof(CombatAbility_Struct));
 auto *a=reinterpret_cast<CombatAbility_Struct *>(packet->pBuffer);
 a->m_target=npc->GetID();a->m_atk=special6==7 ? EQ::invslot::slotRange : 100;a->m_skill=special6;
 stream->incoming.push_back(packet);next6=ms+500;
 }
 if(special6==-1){
 if(c->FindBuff(1759)||c->FindBuff(714)||c->FindBuff(1760))++songs6;
 ++samples6;
 if(ms>=song6 && c->GetHPRatio()>75 && !c->IsCasting() && !c->IsStunned() && !c->IsMezzed()){
 const int songs[]={1759,714,1760}; int song=songs[tune6++%3];
 if(c->GetSpellMinLevel(song)>60)throw std::runtime_error("Song level");
 c->GetPP().mem_spells[7]=song;
 bool started=c->CastSpell(song,c->GetID(),static_cast<EQ::spells::CastingSlot>(7));
 attempts.push_back({{"ms",ms},{"spell",song},{"accepted",started}});song6=ms+4200;
 }}
 const bool request_mend =''')
s=s.replace('{"stunAA",c->GetAABonusesPtr()', '{"songs6",songs6},{"samples6",samples6},{"stunAA",c->GetAABonusesPtr()')
assert 'const int special6=' in s and 'No pull LOS' in s
put(b,t+'/skills6_c.cpp',s.encode());(o/'skills6_c.cpp').write_text(s)
s=go('cat','earnlink.py').decode().replace('earn_c','skills6_c').replace('earnprobe','skills6probe').replace('["earn_h","skills6_c"]','["skills6_c"]')
put(b,t+'/skills6link.py',s.encode())
print(go('sh','-c','python3 skills6link.py >skills6link.log 2>&1;grep "error:" skills6_c.err |head -3;tail -1 skills6link.log|cut -c1-130').decode())
