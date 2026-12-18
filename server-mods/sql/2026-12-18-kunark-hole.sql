-- MariaDB 10.11. Fresh session, Hole unloaded, after the Keeper correction.
-- Set @hole_action to 'apply' or 'undo'. Undo is for a pre-open rollback.
-- Public groups are zone-local. Do not replace the shared spawn2 or spawnentry rows.
DELIMITER //
BEGIN NOT ATOMIC
    DECLARE backwards BOOLEAN;
    DECLARE started BOOLEAN DEFAULT FALSE;
    DECLARE n INT;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        IF started THEN ROLLBACK; END IF;
        RESIGNAL;
    END;

    SET backwards = CASE @hole_action WHEN 'apply' THEN FALSE WHEN 'undo' THEN TRUE END;
    SET @hole_action = NULL;
    IF backwards IS NULL OR @@in_transaction THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Select apply or undo in a fresh session';
    END IF;
    CREATE TEMPORARY TABLE hole_profiles LIKE npc_types;
    START TRANSACTION;
    SET started = TRUE;
    SELECT COUNT(*) INTO n FROM spawn2 WHERE zone='hole' AND version=0
        AND ((id=16075 AND spawngroupID=10318 AND x=567 AND y=803 AND z=-670 AND respawntime=172800)
          OR (id=9310000 AND spawngroupID=9310000 AND respawntime=259200)
          OR (id IN (15849,16078) AND spawngroupID=10321 AND respawntime=18000 AND variance=64))
        FOR UPDATE;
    IF n<>4 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Check Keeper migration, Yael and scale camp';
    END IF;
    IF EXISTS(SELECT 1 FROM spawngroup WHERE id BETWEEN 9320000 AND 9320040)
       OR EXISTS(SELECT 1 FROM spawn2 WHERE spawngroupID BETWEEN 9320000 AND 9320040)
       OR EXISTS(SELECT 1 FROM spawnentry WHERE spawngroupID BETWEEN 9320000 AND 9320040
                     OR npcID BETWEEN 39200 AND 39205) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Public Hole ID conflict';
    END IF;
    IF EXISTS(SELECT 1 FROM zone_state_spawns WHERE spawngroup_id BETWEEN 9320000 AND 9320040
                   OR npc_id BETWEEN 39200 AND 39205) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Review saved public population before changing profiles';
    END IF;
    INSERT INTO hole_profiles SELECT * FROM npc_types WHERE
        (id=39056 AND name='a_chest' AND race=52 AND level=45 AND loottable_id=12312 AND hp=5475)
        OR (id IN (39015,39016) AND race=118 AND bodytype=3 AND hp=9000 AND loottable_id=103)
        OR (id=39157 AND level=41 AND hp=4529 AND loottable_id=100)
        OR (id=39144 AND level=45 AND hp=6138 AND loottable_id=100)
        OR (id=39042 AND name='#Echo_of_Nortlav' AND hp=35750 AND level=55
            AND loottable_id=1921 AND npc_spells_id=126 AND maxdmg=304);
    IF ROW_COUNT()<>6 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Review changed Hole combat or loot profile';
    END IF;
    UPDATE hole_profiles SET id=39200,name='a_mimic' WHERE id=39056;
    UPDATE hole_profiles SET id=39201,name='a_revenant',level=49,class=11,npc_spells_id=3,
        hp=6474,mindmg=40,maxdmg=139,attack_delay=20,isquest=0 WHERE id=39015;
    UPDATE hole_profiles SET id=39202,name='a_revenant',class=11,npc_spells_id=3,
        hp=8356,mindmg=40,maxdmg=143,attack_delay=19,isquest=0 WHERE id=39016;
    UPDATE hole_profiles SET id=39203,name='an_elemental_crusader',class=3,npc_spells_id=8 WHERE id=39157;
    UPDATE hole_profiles SET id=39204,name='an_elemental_crusader',class=3,npc_spells_id=8 WHERE id=39144;
    UPDATE hole_profiles SET id=39205,name='Nortlav_the_Scalekeeper',race=3,bodytype=1,
        face=7,luclin_hairstyle=1,luclin_haircolor=1,luclin_beardcolor=1 WHERE id=39042;

    SELECT COUNT(*) INTO n FROM npc_types WHERE id BETWEEN 39200 AND 39205 FOR UPDATE;
    IF backwards THEN
        SELECT COUNT(*) INTO n FROM (SELECT * FROM hole_profiles EXCEPT
            SELECT * FROM npc_types WHERE id BETWEEN 39200 AND 39205) AS differences;
        IF n<>0 THEN
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Refusing to remove changed profiles';
        END IF;
        DELETE FROM npc_types WHERE id BETWEEN 39200 AND 39205;
    ELSE
        IF n<>0 THEN
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='NPC ID conflict or replay';
        END IF;
        INSERT INTO npc_types SELECT * FROM hole_profiles;
    END IF;
    IF ROW_COUNT()<>6 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Unexpected profile count';
    END IF;
    DROP TEMPORARY TABLE hole_profiles;
    COMMIT;
END //
DELIMITER ;
