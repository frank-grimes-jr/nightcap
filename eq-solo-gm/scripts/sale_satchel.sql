-- Sale Satchel. Use a fresh MariaDB batch session without --force, after backup.
-- Set @retire_sale_satchel=1 to remove only the offer. Preserve owned bags and receipts.
-- The table DDL is separate from the guarded item/stock transaction.
CREATE TABLE IF NOT EXISTS nightcap_satchel_sales (
    sale_uuid CHAR(36) CHARACTER SET ascii NOT NULL,
    sold_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    character_id INT UNSIGNED NOT NULL,
    slot_id INT UNSIGNED NOT NULL,
    item_id INT UNSIGNED NOT NULL,
    charges SMALLINT UNSIGNED NOT NULL,
    paid_copper BIGINT UNSIGNED NOT NULL,
    metadata LONGTEXT NOT NULL CHECK (JSON_VALID(metadata)),
    PRIMARY KEY (sale_uuid,slot_id),
    KEY owner_history (character_id,sold_at)
) ENGINE=InnoDB;

DELIMITER //
BEGIN NOT ATOMIC
    DECLARE retiring INT DEFAULT COALESCE(@retire_sale_satchel,0);
    DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
    SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;
    START TRANSACTION;
    IF retiring NOT IN (0,1) OR
        (SELECT COUNT(*) FROM information_schema.tables WHERE table_schema=DATABASE()
        AND table_name IN ('items','merchantlist','nightcap_satchel_sales') AND engine='InnoDB')<>3 OR
        (SELECT COUNT(*) FROM npc_types WHERE id=999225 AND name='Bartholomew_Packwell'
            AND class=41 AND merchant_id=99225 FOR UPDATE)<>1 OR
        (SELECT COUNT(*) FROM merchantlist WHERE merchantid=99225 AND slot BETWEEN 1 AND 22 FOR UPDATE)<>22 OR
        EXISTS(SELECT 1 FROM merchantlist WHERE merchantid=99225 AND slot=23 AND item<>900629) OR
        EXISTS(SELECT 1 FROM merchantlist WHERE item=900629 AND (merchantid<>99225 OR slot<>23)) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Packwell stock or storage changed';
    END IF;
    IF NOT EXISTS(SELECT 1 FROM items WHERE id=900629 FOR UPDATE) THEN
        IF retiring OR EXISTS(SELECT 1 FROM merchantlist WHERE item=900629)
            OR EXISTS(SELECT 1 FROM inventory WHERE item_id=900629)
            OR EXISTS(SELECT 1 FROM sharedbank WHERE item_id=900629)
            OR EXISTS(SELECT 1 FROM character_corpse_items WHERE item_id=900629)
            OR EXISTS(SELECT 1 FROM object_contents WHERE itemid=900629)
            OR EXISTS(SELECT 1 FROM nightcap_bazaar_items WHERE item_id=900629)
            OR EXISTS(SELECT 1 FROM trader WHERE item_id=900629)
            OR EXISTS(SELECT 1 FROM merchantlist_temp WHERE itemid=900629)
            OR EXISTS(SELECT 1 FROM starting_items WHERE item_id=900629)
            OR EXISTS(SELECT 1 FROM ground_spawns WHERE item=900629)
            OR EXISTS(SELECT 1 FROM lootdrop_entries WHERE item_id=900629)
            OR EXISTS(SELECT 1 FROM tradeskill_recipe_entries WHERE item_id=900629) THEN
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Sale Satchel ID already referenced or missing';
        END IF;
        INSERT INTO items (id,name,lore,loregroup,itemclass,itemtype,idfile,icon,color,weight,classes,races,
            norent,nodrop,bagslots,bagtype,bagsize,bagwr,price,sellrate,stacksize,
            clickeffect,proceffect,worneffect,focuseffect,scrolleffect,bardeffect)
        VALUES (900629,'Sale Satchel','Place loot here to review it with Sell All at a merchant.',
            -1,1,11,'IT63',3638,4278190080,8,65535,65535,1,0,200,5,4,100,100000,1,1,-1,-1,-1,-1,-1,-1);
    END IF;
    IF NOT EXISTS(SELECT 1 FROM items WHERE id=900629 AND name='Sale Satchel'
        AND itemclass=1 AND itemtype=11 AND idfile='IT63' AND icon=3638 AND color=4278190080
        AND weight=8 AND classes=65535 AND races=65535 AND slots=0 AND stackable=0 AND stacksize=1
        AND norent=1 AND nodrop=0 AND bagslots=200 AND loregroup=-1 AND bagtype=5 AND bagsize=4 AND bagwr IN (0,100)
        AND price=100000 AND sellrate=1 AND clickeffect=-1 AND proceffect=-1 AND worneffect=-1
        AND focuseffect=-1 AND scrolleffect=-1 AND bardeffect=-1) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Unexpected Sale Satchel item';
    END IF;
    -- Upgrade existing copies through the shared definition, preserving every instance.
    UPDATE items SET bagwr=100 WHERE id=900629 AND bagwr=0;
    IF retiring THEN
        DELETE FROM merchantlist WHERE merchantid=99225 AND slot=23 AND item=900629;
    ELSE
        IF NOT EXISTS(SELECT 1 FROM merchantlist WHERE merchantid=99225 AND slot=23) THEN
            INSERT INTO merchantlist (merchantid,slot,item) VALUES (99225,23,900629);
        END IF;
        IF NOT EXISTS(SELECT 1 FROM merchantlist WHERE merchantid=99225 AND slot=23 AND item=900629
            AND faction_required=-100 AND level_required=0 AND min_status=0 AND max_status=255
            AND classes_required=65535 AND probability=100 AND alt_currency_cost=0
            AND min_expansion=-1 AND max_expansion=-1 AND bucket_name=''
            AND content_flags IS NULL AND content_flags_disabled IS NULL) THEN
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Unexpected Sale Satchel access';
        END IF;
    END IF;
    COMMIT;
END//
DELIMITER ;
