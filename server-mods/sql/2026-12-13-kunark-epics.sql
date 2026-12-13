-- Install once with the paired zone and quests, closed game, verified backup.
-- All allocations must be unused. No writes to player data, spellbooks or era rules.
DELIMITER //
BEGIN NOT ATOMIC
 DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
 SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;
 START TRANSACTION;
 IF (SELECT COUNT(*) FROM information_schema.tables WHERE table_schema=DATABASE()
     AND table_name IN ('items','tasks','task_activities','tradeskill_recipe','tradeskill_recipe_entries','spawn2','spawnentry')
     AND engine='InnoDB')<>7 OR EXISTS (SELECT 1 FROM information_schema.triggers WHERE trigger_schema=DATABASE()
     AND event_object_table IN ('items','tasks','task_activities','tradeskill_recipe','tradeskill_recipe_entries','spawn2'))
 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Epic storage drift'; END IF;
 IF EXISTS (SELECT 1 FROM tasks WHERE id BETWEEN 9851 AND 9866)
 OR EXISTS (SELECT 1 FROM task_activities WHERE taskid BETWEEN 9851 AND 9866)
 OR EXISTS (SELECT 1 FROM character_tasks WHERE taskid BETWEEN 9851 AND 9866)
 OR EXISTS (SELECT 1 FROM character_activities WHERE taskid BETWEEN 9851 AND 9866)
 OR EXISTS (SELECT 1 FROM character_enabledtasks WHERE taskid BETWEEN 9851 AND 9866)
 OR EXISTS (SELECT 1 FROM completed_tasks WHERE taskid BETWEEN 9851 AND 9866)
 OR EXISTS (SELECT 1 FROM tasksets WHERE taskid BETWEEN 9851 AND 9866)
 OR EXISTS (SELECT 1 FROM character_task_timers WHERE task_id BETWEEN 9851 AND 9866)
 OR EXISTS (SELECT 1 FROM shared_tasks WHERE task_id BETWEEN 9851 AND 9866)
 OR EXISTS (SELECT 1 FROM completed_shared_tasks WHERE task_id BETWEEN 9851 AND 9866)
 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Epic journal IDs in use'; END IF;
 IF EXISTS (SELECT 1 FROM items WHERE id IN (808495,808496,810909,810910,828034,868299))
 OR (SELECT COUNT(*) FROM items WHERE (id,damage,delay,classes,slots,clickEffect,procEffect,wornEffect) IN (
   (608495,26,22,16384,8192,-1,2679,-1),(608496,26,22,16384,16384,-1,-1,-1),
   (610909,28,24,1,24576,-1,-1,1934),(610910,28,24,1,24576,-1,1935,-1),
   (628034,40,30,4096,8192,1936,-1,-1),(668299,92,37,32768,8192,-1,-1,4725)))<>6
 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Epic reward drift'; END IF;
 IF EXISTS (SELECT 1 FROM tradeskill_recipe WHERE id IN (99051,99052))
 OR EXISTS (SELECT 1 FROM tradeskill_recipe_entries WHERE recipe_id IN (99051,99052))
 OR (SELECT COUNT(*) FROM tradeskill_recipe_entries WHERE recipe_id IN (9689,9833,9834))<>14
 OR (SELECT COUNT(*) FROM tradeskill_recipe_entries WHERE (recipe_id,item_id,componentcount,successcount,iscontainer) IN (
  (9689,10908,1,0,0),(9689,10909,0,1,0),(9689,10910,0,1,0),(9689,17859,0,0,1),
  (9833,10909,1,0,0),(9833,10910,1,0,0),(9833,10908,0,1,0),(9833,17859,0,0,1),
  (9834,20667,1,0,0),(9834,20670,1,0,0),(9834,20671,1,0,0),(9834,20672,1,0,0),
  (9834,10908,0,1,0),(9834,17859,0,0,1)))<>14
 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Scabbard recipe drift'; END IF;
 IF EXISTS (SELECT 1 FROM spawn2 WHERE id=9805140 OR (zone='emeraldjungle' AND spawngroupID=21623))
 OR (SELECT COUNT(*) FROM spawnentry WHERE spawngroupid IN (21623,362,3908))<>3
 OR (SELECT COUNT(*) FROM spawnentry WHERE (spawngroupid,npcid) IN ((21623,155040),(362,70032),(3908,73083)) AND chance=100 AND min_expansion=-1 AND max_expansion=-1)<>3
 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Epic NPC drift'; END IF;
 UPDATE spawn2 SET min_expansion=1 WHERE version=0 AND max_expansion=-1 AND _condition=0 AND
  (id,spawngroupid,zone,min_expansion) IN ((6015,362,'cauldron',7),(674,3908,'permafrost',3));
 IF ROW_COUNT()<>2 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Epic era drift'; END IF;
 INSERT INTO spawn2 (id,spawngroupid,zone,version,x,y,z,heading,respawntime,min_expansion,max_expansion)
 VALUES (9805140,21623,'emeraldjungle',0,4220,240,31.13,0,300,1,2);

 -- Reuse the six existing appearances, effects and sockets. Never scale the source rows in place.
 CREATE TEMPORARY TABLE nc_epic_rewards LIKE items;
 INSERT INTO nc_epic_rewards SELECT * FROM items WHERE id IN (608495,608496,610909,610910,628034,668299);
 UPDATE nc_epic_rewards SET
   damage=CASE id WHEN 668299 THEN 62 WHEN 628034 THEN 27 WHEN 608495 THEN 18 WHEN 608496 THEN 18 ELSE 19 END,
   hp=CASE id WHEN 608495 THEN 120 WHEN 608496 THEN 300 WHEN 668299 THEN 300 WHEN 628034 THEN 0 ELSE 120 END,
   mana=IF(id=628034,240,mana),
   healamt=IF(id=628034,0,20), spelldmg=IF(id=628034,40,20),
   haste=IF(id IN (668299,608496),40,haste), id=id+200000;
 INSERT INTO items SELECT * FROM nc_epic_rewards;
 IF ROW_COUNT()<>6 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Incomplete epic rewards'; END IF;
 DROP TEMPORARY TABLE nc_epic_rewards;

 INSERT INTO tradeskill_recipe (id,name,tradeskill,nofail,notes,min_expansion)
 VALUES (99051,'Ascended Blades of Tactics and Strategy',75,1,'Epic split',1),
        (99052,'Ascended Jagged Blade of War',75,1,'Epic join',1);
 INSERT INTO tradeskill_recipe_entries (recipe_id,item_id,successcount,failcount,componentcount,salvagecount,iscontainer)
 SELECT IF(recipe_id=9689,99051,99052),IF(iscontainer,item_id,item_id+800000),
        successcount,failcount,componentcount,salvagecount,iscontainer
 FROM tradeskill_recipe_entries WHERE recipe_id IN (9689,9833);
 IF ROW_COUNT()<>8 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Incomplete scabbard recipes'; END IF;

 INSERT INTO tasks (id,type,title,description,repeatable,enabled,reward_method,reward_id_list) VALUES
 (9851,2,'Epic 1.0 - Warrior','Finish the original Warrior quest. This journal records new quest rewards only. Exchanges do not count.',0,1,2,''),
 (9852,2,'Epic 1.0 - Cleric','Finish the original Cleric quest. This journal records new quest rewards only. Exchanges do not count.',0,1,2,''),
 (9853,2,'Epic 1.0 - Paladin','Finish the original Paladin quest. This journal records new quest rewards only. Exchanges do not count.',0,1,2,''),
 (9854,2,'Epic 1.0 - Ranger','Finish the original Ranger quest. This journal records new quest rewards only. Exchanges do not count.',0,1,2,''),
 (9855,2,'Epic 1.0 - Shadow Knight','Finish the original Shadow Knight quest. This journal records new quest rewards only. Exchanges do not count.',0,1,2,''),
 (9856,2,'Epic 1.0 - Druid','Finish the original Druid quest. This journal records new quest rewards only. Exchanges do not count.',0,1,2,''),
 (9857,2,'Epic 1.0 - Monk','Finish the original Monk quest. This journal records new quest rewards only. Exchanges do not count.',0,1,2,''),
 (9858,2,'Epic 1.0 - Bard','Finish the original Bard quest. This journal records new quest rewards only. Exchanges do not count.',0,1,2,''),
 (9859,2,'Epic 1.0 - Rogue','Finish the original Rogue quest. This journal records new quest rewards only. Exchanges do not count.',0,1,2,''),
 (9860,2,'Epic 1.0 - Shaman','Finish the original Shaman quest. This journal records new quest rewards only. Exchanges do not count.',0,1,2,''),
 (9861,2,'Epic 1.0 - Necromancer','Finish the original Necromancer quest. This journal records new quest rewards only. Exchanges do not count.',0,1,2,''),
 (9862,2,'Epic 1.0 - Wizard','Finish the original Wizard quest. This journal records new quest rewards only. Exchanges do not count.',0,1,2,''),
 (9863,2,'Epic 1.0 - Magician','Finish the original Magician quest. This journal records new quest rewards only. Exchanges do not count.',0,1,2,''),
 (9864,2,'Epic 1.0 - Enchanter','Finish the original Enchanter quest. This journal records new quest rewards only. Exchanges do not count.',0,1,2,''),
 (9865,2,'Epic 1.0 - Beastlord','Finish the original Beastlord quest. This journal records new quest rewards only. Exchanges do not count. Find Elder Animist Dumul near Scout Vyrak in Emerald Jungle until Shar Vahl opens.',0,1,2,''),
 (9866,2,'Epic 1.0 - Berserker','Finish the original Berserker quest. This journal records new quest rewards only. Exchanges do not count. Start with Keras at level 46.',0,1,2,'');
 -- A shared nonzero step keeps both paired objectives active in either order.
 INSERT INTO task_activities (taskid,activityid,req_activity_id,step,activitytype,goalmethod,goalcount,target_name,description_override,zones,zone_version) VALUES
 (9851,0,-1,0,3,2,1,'Warrior epic','Combine the four original components in the Red Scabbard','-1',-1),
 (9852,0,-1,0,3,2,1,'Cleric epic','Complete the Avatar of Water turn-in in Timorous Deep','-1',-1),
 (9853,0,-1,0,3,2,1,'Paladin epic','Complete the Fiery Defender turn-in with Irak Altil in Fear','-1',-1),
 (9854,0,-1,1,3,2,1,'Ranger epic','Earn Swiftwind from Faelin in Burning Wood','-1',-1),
 (9854,1,-1,1,3,2,1,'Ranger epic','Earn Earthcaller from Xanuusus in North Karana','-1',-1),
 (9855,0,-1,0,3,2,1,'Shadow Knight epic','Complete the final hand-in to Marl Kastane in City of Mist','-1',-1),
 (9856,0,-1,0,3,2,1,'Druid epic','Return the scimitar and three cleansed spirits to Xanuusus in North Karana','-1',-1),
 (9857,0,-1,0,3,2,1,'Monk epic','Give Demon Fangs and the Book of Celestial Fists to Kaiaren in Trakanon''s Teeth','-1',-1),
 (9858,0,-1,0,3,2,1,'Bard epic','Bring the three score pieces and Mystical Lute to Baldric in Dreadlands','-1',-1),
 (9859,0,-1,0,3,2,1,'Rogue epic','Complete the Ragebringer turn-in with Stanos in Highpass','-1',-1),
 (9860,0,-1,0,3,2,1,'Shaman epic','Take the final trophy to the Spirit Sentinel in Emerald Jungle','-1',-1),
 (9861,0,-1,0,3,2,1,'Necromancer epic','Deliver Gkzzallk in a Box to Kazen Fecae in Lake Rathe','-1',-1),
 (9862,0,-1,0,3,2,1,'Wizard epic','Deliver the Magically Sealed Bag to Solomen in the Temple of Solusek Ro','-1',-1),
 (9863,0,-1,0,3,2,1,'Magician epic','Deliver all four elements to the Master of Elements in the Plane of Sky','-1',-1),
 (9864,0,-1,0,3,2,1,'Enchanter epic','Give the Bundle of Staves to a sarnak imitator in Burning Wood','-1',-1),
 (9865,0,-1,1,3,2,1,'Beastlord epic','Present the sealed gilded chest to Dumul for the primary claw','-1',-1),
 (9865,1,-1,1,3,2,1,'Beastlord epic','Receive the secondary claw from the same turn-in','-1',-1),
 (9866,0,-1,0,3,2,1,'Berserker epic','Take the Medal of Mastery and the garbled tome to Keras in Lake of Ill Omen','-1',-1);
 COMMIT;
END//
DELIMITER ;
