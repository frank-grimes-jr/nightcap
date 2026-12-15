from setup import *
s=go('cat','contrast.py').decode().replace(" enc=data"," if i!=13:b.update(test_character_id=936700+i)"+chr(10)+" enc=data")
put(b,t+'/tenacity.py',s.encode())
query('insert into character_multiclass(character_id,class2,class3) values (936707,2,7),(936712,2,12);insert into completed_tasks(charid,completedtime,taskid,activityid) values (936707,unix_timestamp(),9840,-1),(936712,unix_timestamp(),9840,-1)')
print(go('sh','-c','python3 tenacity.py active >active.log 2>&1; head -4 active.log;tail -2 active.log'))
