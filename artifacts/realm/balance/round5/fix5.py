from setup import *
import copy
o=a/'round5'
p=json.loads((a/'access/matched.json').read_text())
cases={}
assert query('select count(*) from character_data')=='0'
for third,key,spell in [(6,'druid',1605),(9,'rogue',1543),(13,'mage',1663),(14,'ench',1698),(15,'bst',510),(16,'zerk',1543),(10,'save',510)]:
 ident=939600+third
 if not query(f'select id from character_multiclass where character_id={ident}'):
  query(f"insert into character_multiclass(character_id,class2,class3) values ({ident},2,{third});insert into completed_tasks values({ident},unix_timestamp(),9840,-1)")
 x=copy.deepcopy(p['canni1' if third==10 else 'tap1'])
 u=x['builds'][0]
 u.update(classes=[1,2,third],test_character_id=ident,profile='access')
 x['encounter'].update(nuke_spell=spell,secondary=0)
 if third==14:x['encounter']['debuff']=1592
 for it in u['equipment']:
  if it['id']==609206 and third in [6,9,15,16]:it['id']=611585
 cases[key+'1']=x
put(b,t+'/extra5.json',json.dumps(cases).encode())
s=(o/'trial.py').read_text().split('def batch')[0].replace("root/'round5'","root/'extra5'").replace("'round5'+name","'extra5'+name").replace("open('round5.json')","open('extra5.json')")
s+="""
def batch(k):
 for boss in [89154,108509]:
  for seed in [1,2,3]:
   if not call(k,boss,seed):return
with cf.ThreadPoolExecutor(5) as ex:list(ex.map(batch,cases))
"""
put(b,t+'/extra5.py',s.encode())
print(go('sh','-c','python3 extra5.py >extra5.log 2>&1;tail -4 extra5.log').decode())

