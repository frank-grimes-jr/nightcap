from setup import *
o=a/'pass2'
s=go('cat','tenacity.py').decode().replace('936700+i','936800+i').replace("'./zone'","'./rotate'").replace("out=root/'evidence'","out=root/'rotations'")
s=s.replace(" if i==7:b['profile']", """ if i==3:
  other=json.load(open('../nightcap-balance-epicparse1213/aa-3-1-1.in'))['builds'][0]
  b.update(profile='epic3',classes=[1,2,3],aa_rank_ids=other['aa_rank_ids'])
  data['encounter'].update(combat_policy='melee_heal',melee_specials=False)
 if i==7:b['profile']""").replace("f'{i}-{t}'","f'{12 if i==3 else i}-{t}'")
s=s[:s.index('def batch')]+"""
def batch(i):
 for seed in range(1,4):
  for boss in bosses[::-1]:
   if boss<108509:continue
   for tier in [2,1]:call(1640 if i==12 else 600,i,tier,boss,seed,9)
with cf.ThreadPoolExecutor(3) as ex:list(ex.map(batch,[3,7,12]))
"""
put(b,t+'/defense.py',s.encode())
query('insert ignore into character_multiclass(character_id,class2,class3) values (936807,2,7),(936812,2,12),(936803,2,3);insert into completed_tasks(charid,completedtime,taskid,activityid) select character_id,unix_timestamp(),9840,-1 from character_multiclass where character_id between 936803 and 936812 and character_id not in (select charid from completed_tasks)')
print(go('sh','-c','mkdir -p rotations; test -x rotate && python3 defense.py delayed >delayed.log 2>&1; head -4 delayed.log; tail -3 delayed.log'))
