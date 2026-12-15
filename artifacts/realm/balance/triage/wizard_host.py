from setup import *
o=a/'triage'
s=(o/'matrix.py').read_text().replace("('resist','combo','stack')","('guarded',)").replace("('urgent','combo')","('guarded','rescue')").replace('i==12 and policy in ("resource","both")','i==12').replace('936800+i','936800+i')
s=s[:s.index('rules={')]+"""
rules={p:dict(QA_HEAL='70',QA_DISC='4503') for p in ['guarded','rescue']}
def batch(p):
 for seed in range(1,4):
  for boss in bosses[2:]:
   call(936800 if p=='guarded' else 936700,p,1640,12,2,boss,seed,9)
with cf.ThreadPoolExecutor(2) as ex:list(ex.map(batch,rules))
"""
(o/'wizard.py').write_text(s)
put(b,t+'/wizardtriage.py',s.encode())
print(go('sh','-ec','python3 wizardtriage.py >wizardtriage.log 2>&1;tail -2 wizardtriage.log'))
