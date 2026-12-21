-- Static source samples for the gear comparison. Read only. Ignore drop rates.
SELECT DISTINCT CASE WHEN n.id in (108509,108510,108511,108512,108513,108517) THEN 'peak' WHEN n.raid_target=1 THEN 'entry' WHEN n.level>=51 THEN 'deep' ELSE 'ordinary' END tier, n.id npc, n.name, i.id, i.Name, i.slots, i.classes, i.ac, i.hp, i.mana, i.astr, i.awis, i.aint, i.heroic_str, i.heroic_wis, i.heroic_int, i.mr, i.healamt, i.spelldmg, i.attack, i.haste, i.augslot1type
FROM npc_types n
 JOIN loottable_entries t ON t.loottable_id=n.loottable_id
 AND t.probability>0
 JOIN lootdrop_entries l ON l.lootdrop_id=t.lootdrop_id
 AND l.chance>0
 JOIN items i ON i.id=600000+l.item_id
WHERE (n.id in (32040,64001,73057,86014,91093,94009,102112,108509,108510,108511,108512,108513,108517) OR (n.raid_target=0
 AND ((FLOOR(n.id/1000) IN (66,32,31,65,59,63,44,64)
 AND n.level BETWEEN 30 AND 50) OR (FLOOR(n.id/1000) IN (89,103,102,105,104,107)
 AND n.level BETWEEN 51 AND 60))))
 AND l.min_expansion<=1 and l.max_expansion in (-1,1,2,3,4,5,6,7,8,9)
 AND i.slots in (4,8,32,64,128,256,1536,4096,131072,262144,524288,1048576)
 AND i.itemclass=0
 AND i.augtype=0 and i.reqlevel<=60 and i.name like '%(Ascended)' ORDER BY tier,n.id,i.id;
