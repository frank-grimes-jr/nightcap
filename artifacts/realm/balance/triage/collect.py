from setup import *
import time
o=a/'triage'
s=(o/'analysis.py').read_text().replace("('next_int','none-*'),","('next_int','none-*'),('next_int','save70-*'),").replace("'combo':75","'guarded':75,'combo':75").replace("'urgent','combo'","'urgent','combo','rescue','guarded'").replace("'optimized','stack'","'optimized','save70','rescue','guarded','stack'")
s=s.replace("save('outcomes.csv',R)","assert len(R)==450 and len({(x['profile'],x['plan'],x['seed'],x['boss']) for x in R})==450"+chr(10)+"save('outcomes.csv',R)")
put(b,t+'/finaltriage.py',s.encode());(o/'finaltriage.py').write_text(s)
for _ in range(35):
 if go('sh','-ec','wc -l <wizardtriage.log').strip()==b'36':break
 time.sleep(5)
print(go('sh','-ec','python3 finaltriage.py >finaltriage.log; tail -12 finaltriage.log').decode(),flush=True)
for f in ['outcomes.csv','melee.csv','finaltriage.log']:(o/f).write_bytes(go('cat',f))
(o/'evidence.tar.gz').write_bytes(go('sh','-ec','tar czf - triage_runs/*.json triage_runs/*.in triage.cpp buildtriage.log captriage.py wizardtriage.py matrix_triage.py finaltriage.py'))
