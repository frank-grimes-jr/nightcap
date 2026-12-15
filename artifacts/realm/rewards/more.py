from lib import *
print(sql("""select id,name,enabled from tradeskill_recipe where name like '%catfish croak%';
select rule_name,rule_value from rule_values where ruleset_id=1 and rule_name in ('Faction:AllyFactionMinimum','Expansion:CurrentExpansion');
select * from faction_base_data where client_faction_id=451;
select n.id,n.name,d.item_id,te.probability,d.chance,t.min_expansion,t.max_expansion,l.min_expansion,l.max_expansion,d.min_expansion,d.max_expansion from npc_types n join loottable t on n.loottable_id=t.id join loottable_entries te on te.loottable_id=t.id join lootdrop l on l.id=te.lootdrop_id join lootdrop_entries d on d.lootdrop_id=l.id where d.item_id in (6476,1613,5723,5727) or n.id=92185 limit 15;
select n.id,n.name,s.id,s.zone,s.x,s.y,s.z,s.min_expansion,s.max_expansion from npc_types n join spawnentry e on e.npcID=n.id join spawn2 s on s.spawngroupID=e.spawngroupID where n.id in (81205,92186);
select distinct item from merchantlist where item in (5723,5727,6476,6475,1613);"""))
print(run(g,'sh','-c','cd quests; grep -rEn "(92186|\\b6476\\b|\\b5727\\b)" --include="*.pl" --include="*.lua" |cut -c1-100|head -15').decode())

