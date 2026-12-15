from setup import *
s=go('cat','triage.cpp').decode()
s=s.replace('if(fast)c->GetPP().mem_spells[2]=fast;',"""if(fast)c->GetPP().mem_spells[2]=fast;
const bool cleanse = qa_setting("QA_CLEAN",0) && c->GetSpellMinLevel(96)<=60;
if(cleanse)c->GetPP().mem_spells[3]=96;""").replace(' ? heal : nuke;', ' ? heal : cleanse && c->FindBuff(836) ? 96 : nuke;').replace('(urgent || spell == heal) ? c->GetID()', '(urgent || spell == heal || spell==96) ? c->GetID()').replace('urgent ? 2 : spell == heal ? 1 : 0','urgent ? 2 : spell == heal ? 1 : spell==96 ? 3 : 0')
assert 'c->FindBuff(836)' in s
put(b,t+'/clean.cpp',s.encode())
s=go('cat','linkraid.py').decode().replace('triage.o','clean.o').replace('raidprobe','cleanprobe').replace('args=shlex',"compile('clean')\nargs=shlex")
put(b,t+'/cleanbuild.py',s.encode())
s=go('cat','raidlong.py').decode().replace("('fast','cap','protect','dodge','mend')","('fast','cap','protect','dodge','mend','light','normal','cure')").replace("QA_HEAL='70' if i==12 else '55'","QA_HEAL='45' if policy=='light' else '55',QA_CLEAN=str(int(policy=='cure'))")
s=s[:s.index('def batch')]+"""def batch(job):
 base,plans=job
 for policy,boss,heal in plans:
  for seed in range(1,7):
   call(base,policy,600,7,2,boss,seed,heal)
jobs=[(936500,[('normal',108517,9),('normal',108513,9)]),(936700,[('cure',108517,9),('remedy',108513,1518)]),(936800,[('light',108513,1519),('early',108513,15)])]
with cf.ThreadPoolExecutor(3) as ex:list(ex.map(batch,jobs))
"""
put(b,t+'/cleanruns.py',s.encode())
print(go('sh','-c','python3 cleanbuild.py >cleanbuild.log 2>&1 && python3 cleanruns.py healruns cleanprobe >healruns.log 2>&1;tail -2 cleanbuild.log;tail -3 healruns.log').decode())
