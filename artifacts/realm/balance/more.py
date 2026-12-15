from setup import *
s=go('cat','extra.py').decode()
s=s[:s.index('def batch')].replace("name=f'{mode}","name=f'{sys.argv[1]}-{mode}").replace(" if mode==1936:next"," if i==13:b.update(classes=[13,1,2],test_character_id=936613)\n if mode==1936:next").replace(" if i==13:\n  del"," enc.update(active_aa_policy='rounding_tenacity')\n if i==13:\n  del")
s+="""
def batch(i):
 for seed in range(1,4):
  for boss in bosses[::-1]:
   if i!=13 and boss<108509:continue
   call({7:600,12:1640,13:1936}[i],i,2,boss,seed,9 if i!=13 else 0)
with cf.ThreadPoolExecutor(2) as ex:list(ex.map(batch,[13] if sys.argv[1]=='primary' else [7,12]))
"""
put(b,t+'/contrast.py',s.encode())
query('insert into character_multiclass(character_id,class2,class3) values (936613,1,2);insert into completed_tasks(charid,completedtime,taskid,activityid) values (936613,unix_timestamp(),9840,-1)')
print(go('sh','-c','python3 contrast.py primary >primary.log 2>&1; head -4 primary.log'))
