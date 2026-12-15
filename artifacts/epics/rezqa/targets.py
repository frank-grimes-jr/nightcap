from clone import *
assert sql('select count(*) from character_multiclass where character_id between 937396 and 937399')=='0'
sql('insert into character_multiclass(character_id,class2,class3) select 937396+floor((character_id-937014)/100),class2,class3 from character_multiclass where character_id in (937014,937114,937214)')
s=run('cat','matrix_clicks.py').decode().split('for p in click:')[0]
s=s.replace(" src=root/"," data['recipient']=int(name.split('-')[3])\n src=root/")
s+="""
for pos in range(3):
 for a in (0,1):
  for level in [49,50,55,59,60]:
   action=dict(item(14),control=True,zero=True)
   action['id']-=800000*(1-a)
   assert call(f'ally-{pos}-{a}-{level}',14,a,1,102112,[action])
"""
run('sh','-ec','cat > targets.py',data=s.encode())
