from lib import *
print(sql("""select id,name,group_concat(distinct s.zone) from (select id,name from npc_types where id=95034) as n join spawnentry e on e.npcID=n.id join (select zone,spawngroupid from spawn2) s using(spawngroupid) group by 1,2;
select column_name,column_default from information_schema.columns where table_schema='peq' and table_name='items' and column_name in ('loregroup','lore','augtype','augslot3visible','updated','verified','source');
select * from lootdrop_entries where item_id=7276 limit 2;
select id,name,slots,classes,reqlevel,focuseffect,worneffect,clickeffect from items where id between 4500 and 4578 and slots in (131072,262144);
select id,name,group_concat(distinct zone) from (select i.id,i.name,s.zone from spawn2 s join spawnentry e using(spawngroupid) join npc_types n on n.id=e.npcid join loottable_entries lt on lt.loottable_id=n.loottable_id join lootdrop_entries ld on ld.lootdrop_id=lt.lootdrop_id join items i on i.id=ld.item_id where i.id in(19951,19952,19953,19954,19955,7276)) a group by 1,2;
select count(*) from items where id between 963220 and 963228;
select * from loottable_entries where loottable_id=331 limit 2;select * from lootdrop limit 1;"""))
print(run(g,'sh','-c','grep -riE "19953|19954|19955|69311|69312|20884" quests/ --include="*.pl" --include="*.lua" | cut -c1-105 | head -30').decode())
print(run(b,'sh','-c',f"cd {w};grep '^\\[' kunark.log|tail -1;grep 'error:' kunark.log|head -3").decode())
