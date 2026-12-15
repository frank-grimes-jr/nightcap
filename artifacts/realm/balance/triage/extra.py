from setup import *
o=a/'triage'
s=(o/'matrix.py').read_text().replace("('resist','combo','stack')","('cap','capfast','optimized')").replace("[-12:]","[-21:]").replace("len(drop)==12","len(drop)==21").replace("if policy=='stack':","if policy in rules:").replace("[1284,1285,1286];b['aa_budget']=218","[1284,1285];b['aa_budget']=200").replace("i==12 and policy in (\"resource\",\"both\")","i==12 and policy=='optimized'").replace('b.update(test_character_id=base+i)','b.update(test_character_id=936917 if i==7 else 936512)')
s=s[:s.index('rules={')]+"""
rules={p:dict(QA_HEAL='70' if p=='optimized' else '55',QA_DISC='4503' if p=='optimized' else '0') for p in ['cap','capfast','optimized']}
def batch(i):
 for policy in rules:
  if i==7 and policy=='optimized':continue
  for seed in range(1,4):
   for boss in bosses[2:]:
    call(0,policy,600 if i==7 else 1640,i,2,boss,seed,1518 if policy=='capfast' else 9)
with cf.ThreadPoolExecutor(2) as ex:list(ex.map(batch,[7,12]))
"""
(o/'cap.py').write_text(s)
put(b,t+'/captriage.py',s.encode())
print(go('sh','-ec','test $(ls triage_runs/combo-1640-*.json|wc -l) = 18;python3 captriage.py >captriage.log 2>&1;tail -2 captriage.log'))
