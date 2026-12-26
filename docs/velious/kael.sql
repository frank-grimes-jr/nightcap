-- MariaDB. Run once with the game stopped and a verified backup.
-- Keep the existing Kael foyer and stock exclusion flag. The paired zone
-- admits earned players and selects the original spawns only inside 30113.
DELIMITER //
BEGIN NOT ATOMIC
    DECLARE n BIGINT;
    DECLARE stamp CHAR(64);
    DECLARE started BIGINT UNSIGNED;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
    START TRANSACTION;
    IF (SELECT COUNT(*) FROM information_schema.tables WHERE table_schema=DATABASE()
        AND table_name='instance_list' AND engine='InnoDB') <> 1 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Kael requires transactional instance_list';
    END IF;
    SELECT COUNT(*) INTO n FROM instance_list WHERE id=30113 OR notes='nightcap-velious-kael'
        OR (zone=113 AND is_global<>0) FOR UPDATE;
    IF n<>0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Kael instance reservation conflict';
    END IF;
    IF EXISTS (SELECT 1 FROM instance_list_player WHERE id=30113)
        OR EXISTS (SELECT 1 FROM character_data WHERE zone_instance=30113)
        OR EXISTS (SELECT 1 FROM character_bind WHERE instance_id=30113)
        OR EXISTS (SELECT 1 FROM character_corpses WHERE instance_id=30113)
        OR EXISTS (SELECT 1 FROM character_instance_safereturns WHERE instance_id=30113)
        OR EXISTS (SELECT 1 FROM buyer WHERE char_zone_instance_id=30113)
        OR EXISTS (SELECT 1 FROM trader WHERE char_zone_instance_id=30113)
        OR EXISTS (SELECT 1 FROM raid_details WHERE 30113 IN
            (marked_npc_1_instance_id,marked_npc_2_instance_id,marked_npc_3_instance_id))
        OR EXISTS (SELECT 1 FROM dynamic_zones WHERE instance_id=30113)
        OR EXISTS (SELECT 1 FROM adventure_details WHERE instance_id=30113)
        OR EXISTS (SELECT 1 FROM nightcap_dungeon_runs WHERE instance_id=30113)
        OR EXISTS (SELECT 1 FROM nightcap_lantern_runs WHERE instance_id=30113)
        OR EXISTS (SELECT 1 FROM player_event_logs WHERE instance_id=30113)
        OR EXISTS (SELECT 1 FROM data_buckets WHERE instance_id=30113)
        OR EXISTS (SELECT 1 FROM merchantlist_temp WHERE instance_id=30113)
        OR EXISTS (SELECT 1 FROM zone_state_spawns WHERE instance_id=30113)
        OR EXISTS (SELECT 1 FROM spawn2_disabled WHERE instance_id=30113)
        OR EXISTS (SELECT 1 FROM spawn_condition_values WHERE instance_id=30113)
        OR EXISTS (SELECT 1 FROM respawn_times WHERE instance_id=30113)
        OR EXISTS (SELECT 1 FROM doors WHERE dest_instance=30113)
        OR EXISTS (SELECT 1 FROM zone_points WHERE target_instance=30113 OR zoneinst=30113) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Kael instance ID has existing references';
    END IF;
    IF (SELECT COUNT(*) FROM zone WHERE zoneidnumber=113 AND version=0 AND BINARY short_name='kael'
            AND expansion=2 AND min_level=50 AND min_status=0 AND bypass_expansion_check=1 AND canbind=0)<>1
        OR EXISTS (SELECT 1 FROM content_flags WHERE flag_name='nightcap_kael_stock_disabled' AND enabled<>0)
        OR EXISTS (SELECT 1 FROM spawn2_disabled d JOIN spawn2 s ON s.id=d.spawn2_id
            WHERE s.zone='kael' AND d.instance_id=0 AND d.disabled<>0)
        OR (SELECT COUNT(*) FROM spawn2 WHERE zone='kael')<>245
        OR (SELECT COUNT(*) FROM spawn2 WHERE zone='kael' AND version=0 AND min_expansion=0
            AND (id,spawngroupID) IN ((9230025,998860),(9230026,999240)))<>2
        OR EXISTS (SELECT 1 FROM doors WHERE zone='kael' AND dest_zone<>'NONE')
        OR (SELECT COUNT(*) FROM zone_points WHERE zone='kael')<>2
        OR (SELECT COUNT(*) FROM zone_points WHERE version=0 AND target_instance=0 AND zoneinst=0 AND is_virtual=0
            AND min_expansion=-1 AND max_expansion=-1 AND content_flags IS NULL AND content_flags_disabled IS NULL
            AND (id,zone,number,target_zone_id) IN ((582,'eastwastes',2,113),(787,'wakening',2,113),
                (950,'skyshrine',43,113),(879,'kael',1,30),(880,'kael',2,30))
            AND ((id=582 AND ABS(target_x+653.84)<0.001 AND ABS(target_y+11.95)<0.001
                    AND target_z=124 AND ABS(target_heading-65.9)<0.001)
                OR (id=787 AND target_x=3190 AND target_y=-133 AND target_z=-395 AND target_heading=384)
                OR id=950
                OR (id IN (879,880) AND target_x=-6974 AND target_y=2174
                    AND target_z=-61.0625 AND target_heading=0)))<>5 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Kael access or Ashen Compact drift';
    END IF;
    SELECT COUNT(*),SHA2(GROUP_CONCAT(CONCAT_WS(':',id,spawngroupID,x,y,z,heading,
        respawntime,variance,pathgrid,_condition,cond_value) ORDER BY id SEPARATOR '|'),256)
        INTO n,stamp FROM spawn2 WHERE BINARY zone='kael' AND version=0 AND min_expansion=2
        AND max_expansion=-1 AND BINARY content_flags='nightcap_kael_stock_disabled'
        AND content_flags_disabled IS NULL AND path_when_zone_idle=0 AND animation=0;
    IF n<>243 OR NOT (stamp <=> '5ff142fafd2f1db6b09d01fb2c18cfb3f6f998d1bc55f3048bd1cd2ede3ddcc2') THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Kael stock spawn drift';
    END IF;
    SELECT COUNT(*),SHA2(GROUP_CONCAT(CONCAT_WS(':',s.id,e.spawngroupID,e.npcID,e.chance,
        e.min_expansion,e.max_expansion,IFNULL(e.content_flags,'NULL'),IFNULL(e.content_flags_disabled,'NULL'))
        ORDER BY s.id,e.npcID SEPARATOR '|'),256) INTO n,stamp FROM spawn2 s
        JOIN spawnentry e ON e.spawngroupID=s.spawngroupID WHERE s.zone='kael' AND s.min_expansion=2
        AND e.condition_value_filter=1 AND e.min_time=0 AND e.max_time=0
        AND e.content_flags IS NULL AND e.content_flags_disabled IS NULL;
    IF n<>965 OR NOT (stamp <=> 'b92c48db86df508cfcf377367695eb53215491bb66a26561cfb11649c1914c55')
        OR (SELECT COUNT(*) FROM spawn2 s JOIN spawnentry e ON e.spawngroupID=s.spawngroupID
            WHERE s.zone='kael' AND s.min_expansion=2)<>965 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Kael stock entry drift';
    END IF;
    SET started=UNIX_TIMESTAMP();
    INSERT INTO instance_list (id,zone,version,is_global,start_time,duration,expire_at,never_expires,notes)
    VALUES (30113,113,0,1,started,0,0,1,'nightcap-velious-kael');
    IF (SELECT COUNT(*) FROM instance_list WHERE id=30113 AND zone=113 AND version=0
        AND is_global=1 AND start_time=started AND duration=0 AND expire_at=0
        AND never_expires=1 AND BINARY notes='nightcap-velious-kael')<>1 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Kael instance reservation mismatch';
    END IF;
    COMMIT;
END //
DELIMITER ;
