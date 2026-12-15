from lib import *
print(sql("""select n.id,n.name,s.zone,s.min_expansion,s.max_expansion,e.chance from npc_types n left join spawnentry e on e.npcID=n.id left join spawn2 s on s.spawngroupID=e.spawngroupID where n.id=81126;
select id,name,base from faction_list where id between 440 and 446 or id=307;
select t.id,t.name,t.enabled,e.item_id from tradeskill_recipe_entries e join tradeskill_recipe t on t.id=e.recipe_id where e.item_id in (1613,6476,5727,5723,12451) and e.successcount>0;
select id,name,slots,itemtype from items where id in(1613,12451);
select id,name from npc_types where id in(108040,108043,108047);
select rule_name,rule_value from rule_values where ruleset_id=1 and (rule_name like '%tier%' or rule_name like '%polished%');"""))
print(run(g,'sh','-c','cd quests; grep -rEn "\\b(81126|1613)\\b" --include="*.pl" --include="*.lua" |cut -c1-100|head -9').decode())
print(run(b,'sh','-c',f'cd {w}; grep -inE "tier|polished|ascended" source/zone/questmgr.cpp source/zone/client_inventory.cpp | head -12').decode())
