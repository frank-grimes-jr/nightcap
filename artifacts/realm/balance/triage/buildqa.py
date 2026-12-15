from setup import *
o=a/'triage'
s=go('cat','interrupt.cpp').decode()
s=s.replace('heal!=9 && heal!=15 && heal!=17','heal!=9 && heal!=15 && heal!=17 && heal!=1518 && heal!=1519')
s=s.replace('c->GetPP().mem_spells[1] = heal;', '''c->GetPP().mem_spells[1] = heal;
 const int fast=input.value("emergency",0);
 if(fast && (fast!=1518 || c->GetSpellMinLevel(fast)>c->GetLevel())) throw std::runtime_error("Illegal emergency cast");
 if(fast)c->GetPP().mem_spells[2]=fast;''')
s=s.replace('const uint16 spell = c->GetHPRatio() < qa_setting("QA_HEAL",55) ? heal : nuke;', '''const bool urgent=fast && c->GetHPRatio()<35;
 const uint16 spell=urgent ? fast : c->GetHPRatio() < qa_setting("QA_HEAL",55) ? heal : nuke;''').replace('spell==heal ? 0 : qa_setting','(urgent || spell==heal) ? 0 : qa_setting').replace('spell == heal ? c->GetID() : npc->GetID()','(urgent || spell == heal) ? c->GetID() : npc->GetID()').replace('(spell == heal ? 1 : 0)','(urgent ? 2 : spell == heal ? 1 : 0)')
s=s.replace('{"discs",dlog}', '{"stunAA",c->GetAABonusesPtr()->StunResist},{"stunItem",c->GetStunResist()},{"discs",dlog}')
assert 'const bool urgent=' in s
(o/'triage.cpp').write_text(s)
put(b,t+'/triage.cpp',s.encode())
src=go('cat','tuned.py').decode().replace("'tuned'","'triage'").replace('interrupt.o','triage.o').replace('args=shlex.split',"compile('triage')"+chr(10)+"args=shlex.split")
put(b,t+'/buildtriage.py',src.encode())
(o/'buildtriage.py').write_text(src)
print(go('sh','-c','python3 buildtriage.py >buildtriage.log 2>&1;tail -c 210 buildtriage.log;grep -m2 "error:" triage.err || true'))
