from lib import *
print(run(b,'sh','-c',f"""cd {w}/source; grep -in "get_spawn_condition" zone/perl*.cpp |head -8; grep -n 'EVENT_CLICK_DOOR' zone/embparser.cpp|head; grep -n 'GetNPCTypeID()' zone/loot.cpp|head""").decode())
print(sql("""select n.id,n.name,group_concat(distinct s.zone) from npc_types n join spawnentry e on n.id=e.npcID join spawn2 s on e.spawngroupID=s.spawngroupID where n.id in (89154,103215,105153,103056,102112,88073,85062,95000,95004,83073,95180,84256,85180,86152,102106) group by n.id;
select z.short_name,z.zoneidnumber from zone z where z.expansion=1 and version=0;
select d.lootdrop_id,count(*),min(item_id),max(item_id),max(d.multiplier) from lootdrop_entries d where d.lootdrop_id in(766,2053,90787,22276,2295,3844,4909,5203,9130,13789,20226,20256,20257,20258,20259,22260) group by 1;
select count(*),min(min_expansion),max(max_expansion) from spawnentry where npcID in(89139,103161);
select count(*),group_concat(distinct npc_id) from zone_state_spawns where npc_id in(89139,103161);
select count(*) from respawn_times where instance_id=0 and id in (select id from spawn2 where zone in('veeshan','droga','karnor','sebilis','dreadlands','skyfire','emeraldjungle','timorous','charasis'));"""))
