-- Read-only comparison for Classic and Kunark. Static paths are leads, not proof of a kill or drop.
SET SESSION max_statement_time=15;
START TRANSACTION READ ONLY;
SELECT 'date',UTC_TIMESTAMP();
SELECT 'rules',ruleset_id,rule_name,rule_value FROM rule_values WHERE ruleset_id IN (0,1) AND rule_name IN ('Expansion:CurrentExpansion','Character:MaxLevel','Zone:GlobalLootMultiplier','Zone:LootTierRareChance','Zone:LootTierEpicChance','Zone:LootTierLegendaryChance','Items:PowerSourceItemXP','Inventory:AllowMultipleOfSameAugment');
SELECT 'conflicts',COUNT(*) FROM items WHERE MOD(id,200000) BETWEEN 186400 AND 186499 AND id<800000;
SELECT 'host',itemtype,slots,count(*),min(id),min(reqlevel) FROM items WHERE itemclass=0 AND slots>0 AND augtype=0 AND reqlevel<=60 AND minstatus=0 AND ((augslot1type=7 AND augslot1visible=1) OR (augslot2type=7 AND augslot2visible=1) OR (augslot3type=7 AND augslot3visible=1) OR (augslot4type=7 AND augslot4visible=1) OR (augslot5type=7 AND augslot5visible=1) OR (augslot6type=7 AND augslot6visible=1)) GROUP BY itemtype,slots;
SELECT 'drop',i.id,i.name,i.slots,i.augrestrict,i.augtype,i.reqlevel,i.hp,i.mana,i.ac,i.healamt,i.spelldmg,GROUP_CONCAT(DISTINCT z.short_name ORDER BY z.short_name),COUNT(DISTINCT n.id)
FROM items i JOIN lootdrop_entries d ON d.item_id=i.id JOIN lootdrop p ON p.id=d.lootdrop_id JOIN loottable_entries l ON l.lootdrop_id=p.id JOIN loottable t ON t.id=l.loottable_id JOIN npc_types n ON n.loottable_id=t.id JOIN spawnentry e ON e.npcID=n.id JOIN spawn2 s ON s.spawngroupID=e.spawngroupID JOIN zone z ON z.short_name=s.zone AND z.version=0
WHERE i.itemtype=54 AND (i.augtype & 64)>0 AND i.reqlevel<=60 AND i.minstatus=0 AND z.expansion<=1 AND z.min_status=0 AND s.version IN(0,-1) AND (s.zone<>'veeshan' OR s._condition NOT IN (1,2) OR
COALESCE((SELECT v.value FROM spawn_condition_values v WHERE v.zone='veeshan' AND v.instance_id=0 AND v.id=s._condition),
(SELECT c.value FROM spawn_conditions c WHERE c.zone='veeshan' AND c.id=s._condition),0)>=s.cond_value) AND NOT EXISTS(SELECT 1 FROM spawn2_disabled sd WHERE sd.spawn2_id=s.id AND sd.instance_id=0 AND sd.disabled=1) AND e.chance>0 AND l.probability>0 AND l.multiplier>0 AND d.chance>0 AND d.multiplier>0 AND (d.npc_min_level=0 OR d.npc_min_level<=n.level) AND (d.npc_max_level=0 OR d.npc_max_level>=n.level)
AND z.min_expansion<=1 AND (z.max_expansion=-1 OR z.max_expansion>=1) AND COALESCE(z.content_flags,'')='' AND COALESCE(z.content_flags_disabled,'')=''
AND s.min_expansion<=1 AND (s.max_expansion=-1 OR s.max_expansion>=1) AND COALESCE(s.content_flags,'')='' AND COALESCE(s.content_flags_disabled,'')=''
AND e.min_expansion<=1 AND (e.max_expansion=-1 OR e.max_expansion>=1) AND COALESCE(e.content_flags,'')='' AND COALESCE(e.content_flags_disabled,'')=''
AND t.min_expansion<=1 AND (t.max_expansion=-1 OR t.max_expansion>=1) AND COALESCE(t.content_flags,'')='' AND COALESCE(t.content_flags_disabled,'')=''
AND p.min_expansion<=1 AND (p.max_expansion=-1 OR p.max_expansion>=1) AND COALESCE(p.content_flags,'')='' AND COALESCE(p.content_flags_disabled,'')=''
AND d.min_expansion<=1 AND (d.max_expansion=-1 OR d.max_expansion>=1) AND COALESCE(d.content_flags,'')='' AND COALESCE(d.content_flags_disabled,'')=''
GROUP BY i.id;
SELECT 'zones',z.zoneidnumber,z.short_name,z.long_name,z.expansion,count(DISTINCT s.id),min(n.level),max(n.level)
FROM zone z JOIN spawn2 s ON s.zone=z.short_name JOIN spawnentry e ON s.spawngroupID=e.spawngroupID JOIN npc_types n ON n.id=e.npcID
WHERE z.version=0 AND z.expansion<=1 AND z.min_status=0 AND s.version IN(0,-1) AND (s.zone<>'veeshan' OR s._condition NOT IN (1,2) OR
COALESCE((SELECT v.value FROM spawn_condition_values v WHERE v.zone='veeshan' AND v.instance_id=0 AND v.id=s._condition),
(SELECT c.value FROM spawn_conditions c WHERE c.zone='veeshan' AND c.id=s._condition),0)>=s.cond_value) AND NOT EXISTS(SELECT 1 FROM spawn2_disabled sd WHERE sd.spawn2_id=s.id AND sd.instance_id=0 AND sd.disabled=1) AND e.chance>0 AND n.merchant_id=0 AND n.bodytype NOT IN(11,60,66,67) AND n.class<=16 AND n.level BETWEEN 1 AND 70
AND s.min_expansion<=1 AND (s.max_expansion=-1 OR s.max_expansion>=1) AND e.min_expansion<=1 AND (e.max_expansion=-1 OR e.max_expansion>=1)
GROUP BY z.zoneidnumber ORDER BY z.zoneidnumber;
SELECT 'example',id,name,slots,reqlevel,itemtype,augslot1type,augslot2type,augslot3type FROM items WHERE id IN(1001,1004,1006,1009,1011,4565,10036,9602,961000,963200,51903,80384);
SELECT 'visible',slots,itemtype,COUNT(*),MIN(id),SUBSTRING_INDEX(GROUP_CONCAT(name ORDER BY id),',',1) FROM items WHERE id<200000 AND minstatus=0 AND reqlevel<=60 AND itemclass=0 AND augtype=0 AND augslot1type=7 AND augslot1visible=1 AND slots IN(1,2,4,8,16,18,32,64,128,256,512,1024,1536,2048,4096,8192,16384,32768,65536,98304,131072,262144,524288,1048576,4194304) GROUP BY slots,itemtype;
SELECT 'stock',id,name,reqlevel,slots,hp,mana,ac,healamt,spelldmg,attack FROM items WHERE id IN(61903,651903,651904,680394,680384,609602,609603,609607,679622,651907);
SELECT 'item_refs',COUNT(*) FROM lootdrop_entries WHERE MOD(item_id,200000) BETWEEN 186400 AND 186499 AND item_id<800000;
ROLLBACK;

SET SESSION max_statement_time=15;
START TRANSACTION READ ONLY;
SELECT 'eligibility',z.zoneidnumber,z.short_name,z.expansion,CASE WHEN n.level>=55 THEN 55 WHEN n.level>=45 THEN 45 WHEN n.level>=30 THEN 30 WHEN n.level>=15 THEN 15 ELSE 1 END AS band,COUNT(DISTINCT n.id),COUNT(DISTINCT IF(n.rare_spawn OR n.raid_target,n.id,NULL)),COUNT(DISTINCT s.id)
FROM zone z JOIN spawn2 s ON s.zone=z.short_name JOIN spawnentry e ON s.spawngroupID=e.spawngroupID JOIN npc_types n ON n.id=e.npcID
WHERE z.version=0 AND z.expansion<=1 AND z.min_status=0 AND s.version IN(0,-1) AND (s.zone<>'veeshan' OR s._condition NOT IN (1,2) OR
COALESCE((SELECT v.value FROM spawn_condition_values v WHERE v.zone='veeshan' AND v.instance_id=0 AND v.id=s._condition),
(SELECT c.value FROM spawn_conditions c WHERE c.zone='veeshan' AND c.id=s._condition),0)>=s.cond_value) AND NOT EXISTS(SELECT 1 FROM spawn2_disabled sd WHERE sd.spawn2_id=s.id AND sd.instance_id=0 AND sd.disabled=1) AND e.chance>0 AND n.merchant_id=0 AND n.bodytype NOT IN(11,60,66,67) AND n.class<=16 AND n.level BETWEEN 1 AND 70
AND s.min_expansion<=1 AND (s.max_expansion=-1 OR s.max_expansion>=1) AND e.min_expansion<=1 AND (e.max_expansion=-1 OR e.max_expansion>=1)
 AND n.skip_global_loot=0 AND n.class>0 AND n.id<900000
AND z.min_expansion<=1 AND (z.max_expansion=-1 OR z.max_expansion>=1)
AND COALESCE(z.content_flags,'')='' AND COALESCE(z.content_flags_disabled,'')=''
AND COALESCE(s.content_flags,'')='' AND COALESCE(s.content_flags_disabled,'')=''
AND COALESCE(e.content_flags,'')='' AND COALESCE(e.content_flags_disabled,'')=''
GROUP BY z.zoneidnumber,band ORDER BY z.zoneidnumber,band;

SELECT 'claim',COUNT(*) FROM items WHERE name LIKE 'Dewcut %' OR name LIKE 'Coppervein %' OR name LIKE 'Stormcut %' OR name LIKE 'Starfall %' OR name LIKE 'Deepfire %';
ROLLBACK;
