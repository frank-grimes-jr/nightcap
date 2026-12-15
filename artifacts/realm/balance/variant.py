from setup import *
assert h=='nc-peak-measure1214' and d('network','inspect',h,'--format','{{.Internal}}').strip()==b'true'
assert go('sh','-ec','ls evidence/*.json | wc -l').strip()==b'564'
where=' where id in(108509,108510,108511,108512,108513,108517)'
sel='select id,hp_regen_rate from npc_types'+where+' order by id'
old=query(sel)
assert old==sql(sel)
try:
 query('update npc_types set hp_regen_rate=floor(hp_regen_rate/2)'+where)
 print(go('sh','-ec','python3 tenacity.py half >half.log 2>&1;tail -2 half.log'))
finally:
 query('update npc_types set hp_regen_rate=case id '+' '.join('when %s then %s'%tuple(r.split()) for r in old.splitlines())+' end'+where)
 assert query(sel)==old
 print('restored')
