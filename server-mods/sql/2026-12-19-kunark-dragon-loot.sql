-- Pair with kunark_dragon_loot.h, loot.cpp and the kunark_rewards.h spawn2 build.
-- Closed maintenance. Set @dragon_loot_action to 'apply' or 'rollback' in this session.
-- Only new weighted rows and three additional recipe containers are owned here.
DELIMITER //
BEGIN NOT ATOMIC
	DECLARE undo_change BOOLEAN;
	DECLARE path_count, recipe_count, expected INT;
	DECLARE EXIT HANDLER FOR SQLEXCEPTION
	BEGIN
		ROLLBACK;
		DROP TEMPORARY TABLE IF EXISTS nc_dragon_pools,nc_dragon_loot,nc_dragon_bags;
		RESIGNAL;
	END;

	IF COALESCE(@dragon_loot_action,'') NOT IN ('apply','rollback') THEN
		SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Set dragon_loot_action explicitly';
	END IF;
	SET undo_change = @dragon_loot_action='rollback';
	START TRANSACTION;
	CREATE TEMPORARY TABLE nc_dragon_pools (
		pool INT PRIMARY KEY, tbl INT, npc INT, base_rows INT, low_lvl INT DEFAULT 0, high_lvl INT DEFAULT 0
	);
	-- The six Severilous pools are shared with the inactive level 70 Fabled NPC.
	INSERT INTO nc_dragon_pools VALUES
		(8662,4535,94009,14,60,60),(175129,4535,94009,14,60,60),(175130,4535,94009,14,60,60),
		(175131,4535,94009,14,60,60),(175132,4535,94009,14,60,60),(8663,4535,94009,34,60,60);
	INSERT INTO nc_dragon_pools (pool,tbl,npc,base_rows) VALUES
		(8554,4475,91093,13),(175049,4475,91093,13),(175050,4475,91093,13),
		(175051,4475,91093,13),(175133,4475,91093,13),
		(2172,1068,91090,8),(5986,3138,86014,25),(765,331,89154,24),
		(23433,87652,108509,78),(23434,87652,108509,9),(23436,87654,108511,8),(23437,87655,108512,8),
		(23438,87656,108513,8),(23439,87657,108517,11);

	CREATE TEMPORARY TABLE nc_dragon_loot (
		pool INT, item INT, weight INT, equip INT, PRIMARY KEY(pool,item)
	);
	-- Add to existing picks, including every optional copy of the two outdoor pools.
	INSERT INTO nc_dragon_loot SELECT pool,17702,IF(npc=94009,9,10),0 FROM nc_dragon_pools
		WHERE npc IN(94009,91093) AND pool<>8663;
	INSERT INTO nc_dragon_loot VALUES
		(2172,11622,12,0),(2172,17701,12,0),(2172,11624,12,1),
		(23434,6636,11,1),(23434,6668,5,1),(23434,6671,5,1),
		(23436,1605,3,1),(23436,24633,12,1),(23436,24618,6,1),
		(23437,6671,5,1),(23438,24618,6,1),(23439,6667,5,1),
		-- Rare scrolls. Preserve the spell pick counts and all original rows.
		(23433,19405,1,0),
		(8663,19250,1,0),(8663,19222,1,0),(8663,19370,1,0),
		(8663,19331,1,0),(8663,19363,1,0),(8663,19256,1,0),
		(5986,19250,1,0),(5986,19360,1,0),(5986,19307,1,0),
		(5986,19311,1,0),(5986,19370,1,0),
		(765,19278,1,0),(765,19222,1,0),(765,19396,1,0),
		(765,19344,1,0),(765,19288,1,0),(765,19256,1,0),
		(765,19258,1,0),(765,19285,1,0),(765,19246,1,0);

	CREATE TEMPORARY TABLE nc_dragon_bags (item INT PRIMARY KEY);
	INSERT INTO nc_dragon_bags VALUES (217122),(417122),(617122);
	SET expected=(SELECT COUNT(*) FROM nc_dragon_loot);
	IF expected<>43 OR
		(SELECT COUNT(*) FROM rule_values WHERE ruleset_id=1 AND
		 ((rule_name='Expansion:CurrentExpansion' AND rule_value='1') OR
		  (rule_name='Zone:GlobalLootMultiplier' AND rule_value='4')))<>2 OR
		(SELECT COUNT(*) FROM spawn_conditions WHERE zone='veeshan' AND
		 ((id=1 AND value=1) OR (id=2 AND value=0)))<>2 OR
		(SELECT COUNT(*) FROM nc_dragon_pools p JOIN npc_types n ON n.id=p.npc AND n.loottable_id=p.tbl
		 JOIN loottable_entries l ON l.loottable_id=p.tbl AND l.lootdrop_id=p.pool
		 JOIN lootdrop d ON d.id=p.pool WHERE l.probability>0 AND l.multiplier=1
		 AND n.level>=p.low_lvl AND (p.high_lvl=0 OR n.level<=p.high_lvl))<>20 OR
		(SELECT COUNT(*) FROM loottable_entries l JOIN npc_types n ON n.loottable_id=l.loottable_id
		 WHERE l.lootdrop_id=23433 AND (n.id,l.loottable_id) IN
		  ((108509,87652),(108510,87653),(108511,87654),(108512,87655),(108513,87656),(108517,87657)))<>6 OR
		EXISTS(SELECT 1 FROM nc_dragon_pools p JOIN loottable_entries l ON l.lootdrop_id=p.pool
		 LEFT JOIN npc_types n ON n.loottable_id=l.loottable_id
		 WHERE n.id IS NULL OR (n.id<>p.npc AND NOT (p.pool=23433 AND l.loottable_id BETWEEN 87652 AND 87657) AND NOT
		  (p.npc=94009 AND n.id=94142 AND n.level=70 AND l.loottable_id=89987))) OR
		(SELECT COUNT(*) FROM nc_dragon_loot a JOIN items i ON i.id=a.item WHERE i.reqlevel<=60 AND
		 (a.pool NOT IN (765,5986,8663,23433) OR (i.scrolltype=7 AND i.scrolleffect>0)))<>expected OR
		(SELECT COUNT(*) FROM items WHERE id IN (17122,217122,417122,617122)
		 AND itemclass=1 AND bagtype=13 AND bagslots>=2)<>4 OR
		(SELECT COUNT(*) FROM tradeskill_recipe WHERE id=10061 AND enabled=1 AND replace_container=1)<>1 OR
		(SELECT COUNT(*) FROM tradeskill_recipe_entries WHERE recipe_id=10061 AND
		 ((item_id IN (24997,28059) AND componentcount=1 AND iscontainer=0)
		 OR (item_id=28019 AND successcount=1 AND iscontainer=0)
		 OR (item_id=17122 AND iscontainer=1 AND componentcount=0)))<>4 THEN
		SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Review Kunark dragon sources and Ragefire recipe';
	END IF;

	-- Reject partial installs, foreign changes and unexpected associations.
	SELECT COUNT(*) INTO path_count FROM lootdrop_entries e JOIN nc_dragon_loot a
	 ON e.lootdrop_id=a.pool AND e.item_id=a.item;
	SELECT COUNT(*) INTO recipe_count FROM tradeskill_recipe_entries e JOIN nc_dragon_bags b
	 ON e.item_id=b.item WHERE e.recipe_id=10061;
	IF NOT ((path_count=0 AND recipe_count=0) OR (path_count=expected AND recipe_count=3)) OR
		(SELECT COUNT(*) FROM tradeskill_recipe_entries WHERE recipe_id=10061)<>4+recipe_count OR
		EXISTS(SELECT 1 FROM nc_dragon_pools p WHERE p.base_rows<>
		 (SELECT COUNT(*) FROM lootdrop_entries e LEFT JOIN nc_dragon_loot a
		  ON e.lootdrop_id=a.pool AND e.item_id=a.item WHERE e.lootdrop_id=p.pool AND a.item IS NULL)) OR
		EXISTS(SELECT 1 FROM lootdrop_entries e JOIN nc_dragon_loot a ON e.lootdrop_id=a.pool AND e.item_id=a.item
		 JOIN nc_dragon_pools p ON p.pool=a.pool WHERE e.chance<>a.weight OR e.equip_item<>a.equip OR
		 e.item_charges<>1 OR e.multiplier<>1 OR e.disabled_chance<>0 OR e.npc_min_level<>p.low_lvl OR
		 e.npc_max_level<>p.high_lvl OR e.min_expansion<>1 OR e.max_expansion<>-1 OR e.trivial_min_level<>0 OR
		 e.trivial_max_level<>0 OR e.content_flags IS NOT NULL OR e.content_flags_disabled IS NOT NULL) OR
		EXISTS(SELECT 1 FROM nc_dragon_bags b LEFT JOIN tradeskill_recipe_entries e
		 ON e.item_id=b.item AND e.recipe_id=10061 WHERE recipe_count=3 AND
		 (e.id IS NULL OR e.iscontainer<>1 OR e.componentcount<>0 OR e.successcount<>0 OR e.failcount<>0 OR e.salvagecount<>0)) THEN
		SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Partial or modified dragon loot, refusing to overwrite';
	END IF;

	IF NOT undo_change AND path_count=0 THEN
		INSERT INTO lootdrop_entries
		 (lootdrop_id,item_id,item_charges,equip_item,chance,multiplier,npc_min_level,npc_max_level,min_expansion)
		 SELECT a.pool,a.item,1,a.equip,a.weight,1,p.low_lvl,p.high_lvl,1
		 FROM nc_dragon_loot a JOIN nc_dragon_pools p ON p.pool=a.pool;
		IF ROW_COUNT()<>expected THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Incomplete loot insert'; END IF;
		INSERT INTO tradeskill_recipe_entries (recipe_id,item_id,componentcount,iscontainer)
		 SELECT 10061,item,0,1 FROM nc_dragon_bags;
		IF ROW_COUNT()<>3 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Incomplete container insert'; END IF;
	ELSEIF undo_change AND path_count=expected THEN
		DELETE e FROM lootdrop_entries e JOIN nc_dragon_loot a ON e.lootdrop_id=a.pool AND e.item_id=a.item;
		IF ROW_COUNT()<>expected THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Incomplete loot rollback'; END IF;
		DELETE e FROM tradeskill_recipe_entries e JOIN nc_dragon_bags b ON b.item=e.item_id WHERE e.recipe_id=10061;
		IF ROW_COUNT()<>3 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Incomplete container rollback'; END IF;
	END IF;
	DROP TEMPORARY TABLE nc_dragon_pools,nc_dragon_loot,nc_dragon_bags;
	COMMIT;
END//
DELIMITER ;
