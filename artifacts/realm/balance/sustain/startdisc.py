from setup import *
o=a/'sustain'
s=(o/'run.py').read_text().replace("root/'sustain_runs'","root/'disc_runs'").replace("'./sustain'","'./discipline'").replace('936700+i','936800+i')
s=s[:s.index('rules={')]+"""rules={n:dict(QA_DISC=str(v),QA_HEAL='70' if n.endswith('70') else '55') for n,v in [('none',0),('def',4499),('evade',4503),('def70',4499)]}
def batch(i):
 for policy in rules:
  for seed in range(1,4):
   for boss in bosses[::-1]:
    if boss<108509:continue
    call(policy,600 if i==7 else 1640,i,2,boss,seed,9)
with cf.ThreadPoolExecutor(2) as ex:list(ex.map(batch,[7,12]))
"""
(o/'discrun.py').write_text(s)
put(b,t+'/discrun.py',s.encode())
print(go('sh','-ec','mkdir -p disc_runs; test -x discipline; python3 discrun.py >discrun.log 2>&1;tail -2 discrun.log'))
