from lib import *
print(sql("""select n.name,n.id,n.raid_target,n.special_abilities,n.npc_faction_id,n.aggroradius,n.assistradius,s.min_expansion,s.max_expansion,e.min_expansion,e.max_expansion from npc_types n join spawnentry e on e.npcID=n.id join spawn2 s on s.spawngroupID=e.spawngroupID where n.id in(89139,103161) group by n.id,s.min_expansion,s.max_expansion,e.min_expansion,e.max_expansion;
select t.id,t.name,te.item_id from tradeskill_recipe_entries te join tradeskill_recipe t on t.id=te.recipe_id where te.item_id in (69306,69308,69311,69312);
select d.item_id,i.name,d.chance,d.multiplier,te.droplimit,te.mindrop from lootdrop_entries d join items i on d.item_id=i.id join loottable_entries te using(lootdrop_id) where d.lootdrop_id in(766,990001,22260);
select id,name,hp,maxdmg,raid_target from npc_types where id in(90174,90180,90184,89181,102126);"""))
print(run(g,'sh','-c','cd quests; grep -rnE "\\b(69306|69308)\\b" --include="*.pl" --include="*.lua" |cut -c1-130|head -10').decode())
