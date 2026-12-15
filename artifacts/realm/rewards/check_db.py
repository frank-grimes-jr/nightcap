from lib import *
print(sql("""select n.npc_faction_id,z.expansion,group_concat(distinct s.zone),count(distinct n.id) from npc_types n left join spawnentry e on e.npcID=n.id left join spawn2 s on s.spawngroupID=e.spawngroupID left join zone z on z.short_name=s.zone and z.version=0 where n.npc_faction_id in (673,894,895) group by 1,2;
select n.id,n.name,n.loottable_id,te.lootdrop_id,te.probability,te.droplimit,te.mindrop,d.item_id,d.chance from npc_types n join loottable_entries te on te.loottable_id=n.loottable_id join lootdrop_entries d on d.lootdrop_id=te.lootdrop_id where d.item_id between 1610 and 1616 limit 24;
select * from lootdrop_entries where item_id=1613;
select n.id,n.name,d.item_id from npc_types n join loottable_entries te on te.loottable_id=n.loottable_id join lootdrop_entries d on d.lootdrop_id=te.lootdrop_id where d.item_id in(4978,4199,5128,5149,5727) limit 8;
select table_name,engine from information_schema.tables where table_schema='peq' and table_name in ('npc_types','npc_faction_entries','items','lootdrop_entries','loottable_entries','lootdrop');
select group_concat(column_name) from information_schema.columns where table_schema='peq' and table_name='lootdrop_entries';"""))
