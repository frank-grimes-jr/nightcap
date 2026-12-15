from lib import *
print(sql("""select t.id,t.name,t.enabled,e.item_id,i.name,e.componentcount,e.successcount from tradeskill_recipe_entries e join tradeskill_recipe t on t.id=e.recipe_id join items i on i.id=e.item_id where e.recipe_id in(9715,9716);
select e.npcID,s.zone,count(*),sum(e.chance),min(e.chance),max(e.chance) from spawnentry e join spawn2 s on s.spawngroupID=e.spawngroupID where e.npcID in(89139,103161,103217) group by e.npcID,s.zone;
select id,name,level,spellscale,healscale,aggroradius,assistradius,always_aggro from npc_types where id in(89139,103161,103217);
select n.name,n.level,te.lootdrop_id,d.item_id,i.name,d.chance from npc_types n join loottable_entries te on te.loottable_id=n.loottable_id join lootdrop_entries d using(lootdrop_id) join items i on i.id=d.item_id where n.id=103217 limit 6;
select z.short_name,count(*) from spawnentry e join spawn2 s on s.spawngroupID=e.spawngroupID join zone z on z.short_name=s.zone and z.version=0 join npc_types n on n.id=e.npcID where z.expansion=1 and e.chance>0 and n.id in (108040,108043,108047,108048,108050,108053) group by z.short_name;"""))
print(run(g,'sh','-c','cd quests; grep -irnE "89139|103161|103217|6930[678]" chardok sebilis global/global* 2>/dev/null |cut -c1-140|head -6').decode())
