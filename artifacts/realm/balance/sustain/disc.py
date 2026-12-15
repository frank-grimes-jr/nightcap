from setup import *
o=a/'sustain'
s=(o/'sustain.cpp').read_text()
s=s.replace('const uint32 combat_start = Timer::GetCurrentTime();','''const uint32 combat_start = Timer::GetCurrentTime();
 const int main_disc=qa_setting("QA_DISC",0);
 json dlog=json::array();
 c->SetEndurance(c->GetMaxEndurance());
 const int opening_end=c->GetEndurance();
 if(main_disc){
  if(main_disc!=4499 && main_disc!=4503)throw std::runtime_error("Unknown test");
  c->GetPP().disciplines.values[0]=main_disc;
  c->GetPP().disciplines.values[1]=4670;
 }''')
s=s.replace('if (!aa_actions.Step(c,next_request)) {','''if(main_disc && !c->HasDiscBuff() && dlog.size()<10){
  int id=0;
  if(c->GetHPRatio()<40 && c->GetPTimers().Expired(&database,pTimerDisciplineReuseStart+2,false))id=4670;
  else if(c->GetPTimers().Expired(&database,pTimerDisciplineReuseStart+1,false))id=main_disc;
  if(id){
   bool ok=c->UseDiscipline(id,c->GetID());
   dlog.push_back({{"id",id},{"ms",ms-combat_start},{"started",ok},{"end",c->GetEndurance()},{"timer",c->GetPTimers().GetRemainingTime(pTimerDisciplineReuseStart+spells[id].timer_id)}});
   if(ok){ next_request=ms+250;continue; }
  }
 }
 if (!aa_actions.Step(c,next_request)) {''')
s=s.replace('{"mend_requests",mend}', '{"discs",dlog},{"initial_end",opening_end},{"final_end",c->GetEndurance()},{"mend_requests",mend}')
(o/'discipline.cpp').write_text(s)
put(b,t+'/discipline.cpp',s.encode())
src=(o/'compile.py').read_text().replace('sustain','discipline')
put(b,t+'/discbuild.py',src.encode())
print(go('sh','-ec','python3 discbuild.py >discbuild.log 2>&1;tail -1 discbuild.log'))
