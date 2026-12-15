from clone import *
import sys
mode=sys.argv[1]
if mode=='before':
 s=Path('artifacts/epics/accept/run.py').read_text().split("run('sh','-ec','python3 matrix_clicks.py")[0]
 exec(s)
 sql("update character_corpses set x=-772,y=-91,z=11.63,size=6,race=1,class=1,entity_variables='{}' where id=928001")
s=run('cat','matrix_clicks.py').decode().split('for p in click:')[0]
s+="""
for pos in range(3):
 for a in (0,1):
  action=dict(item(2),control=True,zero=state!='dirty',reload=state not in ('dirty','clean'))
  action['id']-=800000*(1-a)
  assert call(f'{phase}-{pos}-{a}-{state}',2,a,1,102112,[action])
"""
states=['clean','dirty','reload','spent','expired']
for state in states:
 sql(f"update character_corpses set rezzable={int(state!='expired')},is_rezzed={int(state=='spent')},exp=10000,rez_time={0 if state=='expired' else 3600000},time_of_death=NOW() where id=928001")
 src=f"phase='{mode}'\nstate='{state}'\n"+s
 print(run('python3','-',data=src.encode()).decode().splitlines()[-1],flush=True)
sql('update character_corpses set rezzable=1,is_rezzed=0,exp=10000,rez_time=3600000,time_of_death=NOW() where id=928001')
