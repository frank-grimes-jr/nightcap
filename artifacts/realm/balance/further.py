from setup import *
s=(a/'runner.py').read_text(encoding='utf-8-sig')
s=s.replace("name=f'","name=f'{mode}-").replace(" enc=data"," if i==13:next(e for e in b['equipment'] if e['slot']==13)['id']=828034\n enc=data").replace('dict(spell=633)','dict(click=13,id=828034)').replace('duration_ms=180000','duration_ms=600000').replace('heal_spell=heal','heal_spell=heal,duration_ms=600000,nuke_spell=mode if i==12 else 1658').replace('def call(i,','def call(mode,i,')
s=s[:s.index('def batch')]+"""
def batch(i):
 for seed in range(1,4):
  for boss in bosses[::-1]:
   for mode in {7:[600],12:[1641,1640],13:[1936]}[i]:
    call(mode,i,2,boss,seed,9 if i!=13 else 0)
    if i==7:call(mode,i,2,boss,seed,15)
with cf.ThreadPoolExecutor(3) as ex:list(ex.map(batch,[7,12,13]))
"""
(a/'follow.py').write_text(s)
put(b,t+'/follow.py',s.encode())
print(go('sh','-ec','test $(grep -c " ok" batch.log) -ge 358; python3 follow.py > follow.log 2>&1;tail -3 follow.log'))

