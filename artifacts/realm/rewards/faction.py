from lib import *
import csv
o=q/'rewards'
ids=','.join(i for z,i,n,l,h,*rest in (r.split('\t') for r in (o/'npc.tsv').read_text().splitlines()) if h=='673')
data=sql(f'select id,name from npc_types where id in ({ids}) and race=137 and npc_faction_id=673 order by id')
(o/'goblins.tsv').write_text(data)
print(len(data.splitlines()))
print(sql(f"""select count(*) from npc_types n join spawnentry e on e.npcID=n.id join spawn2 s on s.spawngroupID=e.spawngroupID join zone z on z.short_name=s.zone and z.version=0 where z.expansion<>1 and n.id in ({ids});
select count(*) from npc_faction_entries where npc_faction_id=9632;
select count(*) from npc_types where id in (104014,104037,104040) and loottable_id=337;
select group_concat(distinct m.item) from merchantlist m join npc_types n on n.merchant_id=m.merchantid join spawnentry e on e.npcID=n.id join spawn2 s on s.spawngroupID=e.spawngroupID join zone z on z.short_name=s.zone where z.expansion=0 and m.item in ({','.join(r['id'] for r in csv.DictReader(open('docs/qa/kunark/earned.csv')))});"""))
