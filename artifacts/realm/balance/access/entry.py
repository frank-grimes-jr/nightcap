from setup import *
import copy
o=a/'access'
p=json.loads((o/'matched.json').read_text())
pool=json.loads(go('cat','pool.json'))['cases']
new={}
assert query('select count(*) from character_data')=='0' and d('network','inspect',h,'--format','{{.Internal}}').strip()==b'true'
for idx,k in enumerate(['monk','tap','wiz','canni']):
 for stage in range(3):
  ident=939300+idx
  x=copy.deepcopy(p[k+'1'])
  u=x['builds'][0]
  i=u['classes'][2]
  if not query(f'select id from character_multiclass where character_id={ident}'):
   query(f"insert into character_multiclass(character_id,class2,class3) values ({ident},2,{i});insert into completed_tasks values({ident},unix_timestamp(),9840,-1)")
  u['test_character_id']=ident
  if stage==0:
   u['equipment']=copy.deepcopy(pool['7-0' if k=='monk' else '12-0']['builds'][0]['equipment'])
   u['tier']='Classic'
  else:
   for it in u['equipment']:
    if stage==1:it['id']-=400000
    it['augments']=[]
  new[k+str(stage)]=x
put(b,t+'/entrance.json',json.dumps(new).encode())
(o/'entrance.json').write_text(json.dumps(new))
s=go('cat','runmatch.py').decode().replace('matched.json','entrance.json').replace('matchedruns','entranceruns').replace("'matched'+name","'entry'+name").replace('[108509,108513,108511,108517,108512,108510]','[108509,102112,89154]').replace('if k[:-1]==p and not call','if k[:-1]==p and ((k[-1]=="0") or boss==108509) and not call')
put(b,t+'/entrance.py',s.encode())
print(go('sh','-c','python3 entrance.py >entrance.log 2>&1;tail -4 entrance.log').decode())
