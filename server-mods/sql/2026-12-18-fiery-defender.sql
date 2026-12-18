-- MariaDB 10.11, fresh session, zone unloaded. See docs/quests/fiery-defender/.
-- SET @keeper_action='apply';  or  SET @keeper_action='undo'; before SOURCE.
-- Undo only before reopening. No respawn reset or NPC/loot replacement.
DELIMITER //
BEGIN NOT ATOMIC
    DECLARE backwards BOOLEAN;
    DECLARE started BOOLEAN DEFAULT FALSE;
    DECLARE homes, checkpoints, eligible INT;
    DECLARE old_x, old_y, old_z, new_x, new_y, new_z FLOAT;
    DECLARE saved_old_z, saved_new_z FLOAT;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        IF started THEN ROLLBACK; END IF;
        RESIGNAL;
    END;

    SET backwards = CASE @keeper_action WHEN 'apply' THEN FALSE WHEN 'undo' THEN TRUE END;
    SET @keeper_action = NULL;
    IF backwards IS NULL OR @@in_transaction THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Select apply or undo in a fresh session';
    END IF;
    SET old_x = IF(backwards, 567, 266), old_y = IF(backwards, 803, -179),
        old_z = IF(backwards, -670, -290.38), saved_old_z = IF(backwards, -670, -290.28),
        new_x = IF(backwards, 266, 567), new_y = IF(backwards, -179, 803),
        new_z = IF(backwards, -290.38, -670), saved_new_z = IF(backwards, -290.28, -670);

    START TRANSACTION;
    SET started = TRUE;
    SELECT COUNT(*) INTO homes FROM spawn2 WHERE spawngroupID=10318 FOR UPDATE;
    SELECT COUNT(*) INTO eligible FROM spawn2
      WHERE id=16075 AND spawngroupID=10318 AND zone='hole' AND version=0
        AND x=old_x AND y=old_y AND z=old_z AND heading=0 AND pathgrid=0
        AND respawntime=172800 AND variance=34560 AND _condition=0
        AND min_expansion=1 AND max_expansion=-1
        AND content_flags IS NULL AND content_flags_disabled IS NULL FOR UPDATE;
    IF homes<>1 OR eligible<>1 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Keeper home changed, duplicate or replay';
    END IF;
    SELECT COUNT(*) INTO homes FROM spawnentry WHERE spawngroupID=10318 OR npcID=39116 FOR UPDATE;
    SELECT COUNT(*) INTO eligible FROM spawnentry
      WHERE spawngroupID=10318 AND npcID=39116 AND chance=100 AND min_time=0 AND max_time=0
        AND min_expansion=-1 AND max_expansion=-1
        AND content_flags IS NULL AND content_flags_disabled IS NULL FOR UPDATE;
    IF homes<>1 OR eligible<>1 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Unexpected Keeper spawn pool';
    END IF;

    -- One living public checkpoint, one dead placeholder, or no checkpoint.
    -- Preserve other instances, corpses, timers, HP, disabled state and rolled loot.
    SELECT COUNT(*) INTO checkpoints FROM zone_state_spawns
      WHERE zone_id=39 AND instance_id=0 AND is_corpse=0 AND is_zone=0
        AND (spawn2_id=16075 OR npc_id=39116 OR spawngroup_id=10318) FOR UPDATE;
    SELECT COUNT(*) INTO eligible FROM zone_state_spawns
      WHERE zone_id=39 AND instance_id=0 AND is_corpse=0 AND is_zone=0
        AND spawn2_id=16075 AND spawngroup_id=10318 AND x=old_x AND y=old_y
        AND ((npc_id=39116 AND hp>0 AND z=saved_old_z) OR (npc_id=0 AND hp=0 AND z=old_z))
      FOR UPDATE;
    IF checkpoints>1 OR checkpoints<>eligible THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Inspect unexpected public Keeper checkpoint before moving';
    END IF;
    UPDATE spawn2 SET x=new_x, y=new_y, z=new_z WHERE id=16075;
    IF ROW_COUNT()<>1 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Keeper home update failed';
    END IF;
    UPDATE zone_state_spawns SET x=new_x, y=new_y, z=IF(npc_id=0,new_z,saved_new_z)
      WHERE zone_id=39 AND instance_id=0 AND is_corpse=0 AND is_zone=0
        AND spawn2_id=16075 AND spawngroup_id=10318 AND npc_id IN (0,39116);
    IF ROW_COUNT()<>checkpoints THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Keeper checkpoint update failed';
    END IF;
    COMMIT;
END//
DELIMITER ;
