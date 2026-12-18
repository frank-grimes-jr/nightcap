-- Install after Sale Satchel. Use a fresh batch without --force. Back up first.
-- Retirement removes only the new offer, leaving owned cases, discoveries and titles intact.
CREATE TABLE IF NOT EXISTS nightcap_relic_journal (
    character_id INT UNSIGNED NOT NULL,
    item_id INT UNSIGNED NOT NULL,
    discovered_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    shortcuts TINYINT UNSIGNED NOT NULL DEFAULT 0 CHECK (shortcuts < 32),
    PRIMARY KEY (character_id,item_id),
    KEY latest (character_id,discovered_at,item_id)
) ENGINE=InnoDB;

DELIMITER //
BEGIN NOT ATOMIC
    DECLARE retiring INT DEFAULT COALESCE(@retire_reliquary,0);
    DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
    SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;
    START TRANSACTION;
    IF retiring NOT IN (0,1) OR
       (SELECT COUNT(*) FROM information_schema.tables WHERE table_schema=DATABASE()
        AND table_name IN ('items','merchantlist','nightcap_relic_journal','titles') AND engine='InnoDB')<>4 OR
       (SELECT COUNT(*) FROM information_schema.columns WHERE table_schema=DATABASE()
        AND table_name='nightcap_relic_journal')<>4 OR
       (SELECT COUNT(*) FROM information_schema.columns WHERE table_schema=DATABASE()
        AND table_name='nightcap_relic_journal' AND is_nullable='NO' AND (
            (column_name IN ('character_id','item_id') AND data_type='int' AND column_type LIKE '%unsigned') OR
            (column_name='shortcuts' AND data_type='tinyint' AND column_type LIKE '%unsigned' AND column_default='0') OR
            (column_name='discovered_at' AND data_type='timestamp' AND LOWER(column_default)='current_timestamp()')
        ))<>4 OR
       NOT ((SELECT GROUP_CONCAT(column_name ORDER BY seq_in_index) FROM information_schema.statistics
        WHERE table_schema=DATABASE() AND table_name='nightcap_relic_journal' AND index_name='PRIMARY')
            <=> 'character_id,item_id') OR
       EXISTS(SELECT 1 FROM information_schema.statistics WHERE table_schema=DATABASE()
            AND table_name='nightcap_relic_journal' AND index_name<>'PRIMARY' AND non_unique=0) OR
       (SELECT COUNT(*) FROM npc_types WHERE id=999225 AND name='Bartholomew_Packwell'
            AND class=41 AND merchant_id=99225 FOR UPDATE)<>1 OR
       (SELECT COUNT(*) FROM merchantlist WHERE merchantid=99225 AND slot BETWEEN 1 AND 22 FOR UPDATE)<>22 OR
       (SELECT COUNT(*) FROM merchantlist WHERE merchantid=99225 AND slot=23 AND item=900629 FOR UPDATE)<>1 OR
       EXISTS(SELECT 1 FROM merchantlist WHERE merchantid=99225 AND slot=24 AND item<>900630) OR
       EXISTS(SELECT 1 FROM merchantlist WHERE item=900630 AND (merchantid<>99225 OR slot<>24)) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Packwell or storage changed';
    END IF;
    IF NOT EXISTS(SELECT 1 FROM items WHERE id=900630 FOR UPDATE) THEN
        IF retiring OR EXISTS(SELECT 1 FROM merchantlist WHERE item=900630)
            OR EXISTS(SELECT 1 FROM inventory WHERE item_id=900630)
            OR EXISTS(SELECT 1 FROM sharedbank WHERE item_id=900630)
            OR EXISTS(SELECT 1 FROM character_corpse_items WHERE item_id=900630)
            OR EXISTS(SELECT 1 FROM object_contents WHERE itemid=900630)
            OR EXISTS(SELECT 1 FROM nightcap_bazaar_items WHERE item_id=900630)
            OR EXISTS(SELECT 1 FROM trader WHERE item_id=900630)
            OR EXISTS(SELECT 1 FROM merchantlist_temp WHERE itemid=900630)
            OR EXISTS(SELECT 1 FROM starting_items WHERE item_id=900630)
            OR EXISTS(SELECT 1 FROM ground_spawns WHERE item=900630)
            OR EXISTS(SELECT 1 FROM lootdrop_entries WHERE item_id=900630)
            OR EXISTS(SELECT 1 FROM tradeskill_recipe_entries WHERE item_id=900630) THEN
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Reliquary ID already referenced';
        END IF;
        INSERT INTO items (id,name,lore,loregroup,itemclass,itemtype,idfile,icon,color,weight,classes,races,
            norent,nodrop,bagslots,bagtype,bagsize,bagwr,price,sellrate,stacksize,
            clickeffect,proceffect,worneffect,focuseffect,scrolleffect,bardeffect)
        VALUES (900630,'Packwell''s Reliquary','Store click items. Type /clickies to open the Collector''s Journal.',
            -1,1,11,'IT63',3639,4285733580,8,65535,65535,1,0,40,5,4,100,100000,1,1,-1,-1,-1,-1,-1,-1);
    END IF;
    IF NOT EXISTS(SELECT 1 FROM items WHERE id=900630 AND name='Packwell''s Reliquary'
        AND itemclass=1 AND itemtype=11 AND idfile='IT63' AND icon=3639 AND color=4285733580
        AND weight=8 AND classes=65535 AND races=65535 AND slots=0 AND stackable=0 AND stacksize=1
        AND norent=1 AND nodrop=0 AND bagslots=40 AND loregroup=-1 AND bagtype=5 AND bagsize=4 AND bagwr=100
        AND price=100000 AND sellrate=1 AND clickeffect=-1 AND proceffect=-1 AND worneffect=-1
        AND focuseffect=-1 AND scrolleffect=-1 AND bardeffect=-1) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Unexpected Reliquary definition';
    END IF;
    IF NOT EXISTS(SELECT 1 FROM titles WHERE id BETWEEN 995503 AND 995510 OR title_set BETWEEN 102 AND 109 FOR UPDATE) THEN
        IF retiring OR EXISTS(SELECT 1 FROM player_titlesets WHERE title_set BETWEEN 102 AND 109) THEN
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Relic title set in use';
        END IF;
        INSERT INTO titles (id,title_set,suffix) VALUES
            (995503,102,'the Trinket Hunter'),(995504,103,'the Collector'),
            (995505,104,'the Curator'),(995506,105,'the Antiquarian'),
            (995507,106,'the Relic Keeper'),(995508,107,'the Master of Curiosities'),
            (995509,108,'the Veil Seeker'),(995510,109,'the Lakewatcher');
    END IF;
    IF (SELECT COUNT(*) FROM titles WHERE id BETWEEN 995503 AND 995510 OR title_set BETWEEN 102 AND 109)<>8 OR
       (SELECT COUNT(*) FROM titles WHERE id BETWEEN 995503 AND 995510 AND title_set=id-995401
        AND prefix='' AND suffix=ELT(title_set-101,'the Trinket Hunter','the Collector','the Curator',
           'the Antiquarian','the Relic Keeper','the Master of Curiosities','the Veil Seeker','the Lakewatcher')
        AND char_id=-1 AND class=-1 AND status=-1 AND gender=-1 AND item_id=-1
        AND skill_id=-1 AND min_skill_value=-1 AND max_skill_value=-1 AND min_aa_points=-1 AND max_aa_points=-1)<>8 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Relic title collision';
    END IF;
    IF retiring THEN
        DELETE FROM merchantlist WHERE merchantid=99225 AND slot=24 AND item=900630;
    ELSE
        IF NOT EXISTS(SELECT 1 FROM merchantlist WHERE merchantid=99225 AND slot=24) THEN
            INSERT INTO merchantlist (merchantid,slot,item) VALUES (99225,24,900630);
        END IF;
        IF NOT EXISTS(SELECT 1 FROM merchantlist WHERE merchantid=99225 AND slot=24 AND item=900630
            AND faction_required=-100 AND level_required=0 AND min_status=0 AND max_status=255
            AND classes_required=65535 AND probability=100 AND alt_currency_cost=0
            AND min_expansion=-1 AND max_expansion=-1 AND bucket_name=''
            AND content_flags IS NULL AND content_flags_disabled IS NULL) THEN
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Unexpected Reliquary access';
        END IF;
    END IF;
    COMMIT;
END//
DELIMITER ;
