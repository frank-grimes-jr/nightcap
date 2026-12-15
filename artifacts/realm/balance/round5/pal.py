from setup import *
o=a/'round5'
cases=json.loads((o/'inputs.json').read_text())
for k,x in cases.items():
 if k.endswith(('51','55','60')):
  u=x['builds'][0]
  u['equipment']=[it for it in u['equipment'] if it['slot']!=21]
put(b,t+'/pal5.json',json.dumps(cases).encode())
s=(o/'trial.py').read_text().split('def batch')[0].replace('./roundprobe','./earnprobe').replace("root/'round5'","root/'pal5'").replace("'round5'+name","'pal5'+name").replace("open('round5.json')","open('pal5.json')")
s+="""
for k in [k for k in cases if k.endswith(('51','55','60'))]:
 for boss in [89173,89177,89144,89154]+([] if k.endswith('51') else [108509]):
  for seed in [1,2,3]:
   if not call(k,boss,seed):quit()
"""
put(b,t+'/pal5.py',s.encode())
print(go('sh','-c','python3 pal5.py >pal5.log 2>&1;tail -4 pal5.log').decode())
