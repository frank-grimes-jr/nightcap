from setup import *
o=a/'round7'
s=go('cat','earn_h.cpp').decode()
s=s.replace('if (build.contains("aa_stage"))', '''if(build.contains("test7")){
 int spell7=build.at("test7").get<int>();
 int64 mana7=0,haste7=0,damage7=0;
 for(int j=0;j<40;j++){
 mana7+=c->GetFocusEffect(focusManaCost,spell7);
 haste7+=c->GetFocusEffect(focusSpellHaste,spell7);
 damage7+=c->GetFocusEffect(focusImprovedDamage,spell7);
 }
 output["builds"].back()["probe7"]={{"mana",mana7},{"speed",haste7},{"dd",damage7},{"atk",items.ATK},{"regen",items.HPRegen}};
 }
 if (build.contains("aa_stage"))''')
put(b,t+'/review7_h.cpp',s.encode())
s=go('cat','pets6_c.cpp').decode()
s=s.replace('const int special6=', 'int pet_alive7=0,pet_low7=0,pet_heals7=0,pet_first7=-1; const bool care7=input.value("care7",false); if(care7){if(c->GetSpellMinLevel(15)>c->GetLevel())throw std::runtime_error("Heal not eligible"); c->GetPP().mem_spells[7]=15;} const int special6=')
s=s.replace('if(pet && pet->IsNPC() && pet->GetHP()>0)pet->CastToNPC()->Process();','''if(pet && pet->IsNPC() && pet->GetHP()>0){++pet_alive7;if(pet->GetHPRatio()<55)++pet_low7;pet->CastToNPC()->Process();}else if(pet_first7<0)pet_first7=ms-combat_start;''')
s=s.replace('if (!aa_actions.Step(c,next_request)) {','''auto *companion7=care7 ? entity_list.GetMob(c->GetClassPet(pet6)) : nullptr;
 if(companion7 && companion7->GetHP()>0 && companion7->GetHPRatio()<55 && c->GetHPRatio()> seventy && c->GetMana()>1500 && c->CastSpell(15,companion7->GetID(),static_cast<EQ::spells::CastingSlot>(7))){ ++pet_heals7; next_request=ms+250; }
 else if (!aa_actions.Step(c,next_request)) {'''.replace(' seventy','70'))
s=s.replace('{"songs6",songs6}', '{"pet_alive7",pet_alive7},{"pet_low7",pet_low7},{"pet_heals7",pet_heals7},{"pet_first7",pet_first7},{"songs6",songs6}')
assert s.count('companion7')>=4 and s.count('++pet_alive7')==1
put(b,t+'/review7_c.cpp',s.encode())
s=go('cat','earnlink.py').decode().replace('earn_c','review7_c').replace('earn_h','review7_h').replace('earnprobe','review7probe')
put(b,t+'/review7link.py',s.encode())
print(go('sh','-c','python3 review7link.py >review7link.log 2>&1;grep "error:" review7*.err|head;tail -1 review7link.log|cut -c1-120').decode())
