from lib import *
o=q/'encounters'
s=sql("""select id,doorid,name,version,opentype,keyitem,lockpick,triggerdoor,triggertype,min_expansion,max_expansion from doors where zone='veeshan' and doorid in (56,57);
select rule_name,rule_value from rule_values where ruleset_id=1 and rule_name regexp 'LiveCombatRounds|NPC.*(Quad|Flurry)|NPC.*(Spell|Double)|NPC.*Regen|StateSavingOnShutdown';
select n.id,n.name,n.level,n.hp,n.maxdmg,n.raid_target,n.loottable_id from npc_types n where n.id in (select npcID from spawnentry where spawngroupID in (select spawngroupID from spawn2 where zone='veeshan')) and n.raid_target=1;
select n.id,n.name,te.lootdrop_id,te.probability,te.droplimit,te.mindrop,d.item_id,d.chance from npc_types n join loottable_entries te on te.loottable_id=n.loottable_id join lootdrop_entries d using (lootdrop_id) where n.id=81126 and d.item_id=6476;""")
(o/'check.tsv').write_text(s);print(s[:750])
print(run(g,'sh','-c','cd quests; grep -riEn "10850[9]|10851[01237]|1080(53|40|47|43|50)" veeshan global/global* 2>/dev/null|cut -c1-110|head -14').decode())
print(run(b,'sh','-c',f"""cd {w}/source; grep -n 'GlobalLoot\|global_loot' zone/loot.cpp |tail -10; grep -n 'Flurry' zone/attack.cpp|tail -5; grep -n 'LootDrop\|LootTable' zone/spawn2.cpp|head -10""").decode())
