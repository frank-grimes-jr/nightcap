-- MariaDB. Set @trakanon_action to 'apply' or 'rollback' in this session.
-- Both level 65 Trakanons use list 46. The Fabled encounter has its own list.
DELIMITER //
BEGIN NOT ATOMIC
	DECLARE EXIT HANDLER FOR SQLEXCEPTION
	BEGIN
		ROLLBACK;
		RESIGNAL;
	END;

	START TRANSACTION;
	IF (SELECT COUNT(*) FROM npc_types WHERE npc_spells_id = 46) <> 2
		OR (SELECT COUNT(*) FROM npc_types WHERE npc_spells_id = 46 AND level = 65
			AND ((id = 89154 AND name = 'Trakanon') OR (id = 89181 AND name = '#Trakanon'))) <> 2
		OR EXISTS (SELECT 1 FROM npc_spells WHERE parent_list = 46)
		OR NOT EXISTS (SELECT 1 FROM npc_spells WHERE id = 46 AND parent_list = 0
			AND attack_proc = 993 AND proc_chance = 18 AND range_proc = -1 AND defensive_proc = -1)
		OR NOT EXISTS (SELECT 1 FROM spells_new WHERE id = 855 AND effectid1 = 83 AND teleport_zone = 'sebilis')
		OR (SELECT COUNT(*) FROM npc_spells_entries WHERE npc_spells_id = 46 AND spellid IN (856, 857)) <> 2
	THEN
		SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Trakanon spell list or consumers changed';
	END IF;

	IF @trakanon_action = 'apply' THEN
		-- Only remove the exact row we can restore.
		DELETE FROM npc_spells_entries
		WHERE id = 1270 AND npc_spells_id = 46 AND spellid = 855 AND type = 1
			AND minlevel = 0 AND maxlevel = 255 AND manacost = -1 AND recast_delay = 30
			AND priority = 0 AND resist_adjust IS NULL AND min_hp = 0 AND max_hp = 0
			AND min_expansion = -1 AND max_expansion = -1
			AND content_flags IS NULL AND content_flags_disabled IS NULL;
		IF ROW_COUNT() <> 1 THEN
			SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Trakanon Touch entry missing or changed';
		END IF;
	ELSEIF @trakanon_action = 'rollback' THEN
		-- Both the primary key and the unique (list, spell) key must be free.
		INSERT INTO npc_spells_entries
			(id, npc_spells_id, spellid, type, minlevel, maxlevel, manacost, recast_delay,
			 priority, resist_adjust, min_hp, max_hp, min_expansion, max_expansion, content_flags, content_flags_disabled)
		VALUES (1270, 46, 855, 1, 0, 255, -1, 30, 0, NULL, 0, 0, -1, -1, NULL, NULL);
	ELSE
		SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Set trakanon_action to apply or rollback';
	END IF;
	COMMIT;
END//
DELIMITER ;
