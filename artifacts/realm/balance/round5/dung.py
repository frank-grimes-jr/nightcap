from setup import *
o=a/'round5'
s=(o/'trial.py').read_text().split('def batch')[0].replace('./roundprobe','./earnprobe').replace("root/'round5'","root/'earn5'").replace("'round5'+name","'earn5'+name")
s+="""
for k in ['worn51','dungeon51','helm51','tier51','worn55','dungeon55','worn60','dungeon60']:
 for boss in [89173,89177,89144]:
  for seed in [1,2,3]:
   if not call(k,boss,seed):quit()
"""
put(b,t+'/earn5.py',s.encode())
print(go('sh','-c','python3 earn5.py >earn5.log 2>&1;tail -5 earn5.log').decode())
