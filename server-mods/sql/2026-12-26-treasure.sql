-- Install once during maintenance after the Gilded Court. Never replace history.
-- DDL commits separately. A failed preflight leaves sales off.
CREATE TABLE nightcap_treasure_config (
 id TINYINT UNSIGNED PRIMARY KEY, revision INT UNSIGNED NOT NULL,
 sales TINYINT UNSIGNED NOT NULL DEFAULT 0, CHECK (id=1 AND sales IN (0,1))
) ENGINE=InnoDB;
CREATE TABLE nightcap_treasure_maps (
 map_id CHAR(36) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY,
 character_id INT UNSIGNED NOT NULL, tier TINYINT UNSIGNED NOT NULL,
 site TINYINT UNSIGNED NOT NULL, cost_pp INT UNSIGNED NOT NULL,
 purchased_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 defeated_at DATETIME NULL, claimed_at DATETIME NULL,
 active_owner INT UNSIGNED GENERATED ALWAYS AS (IF(claimed_at IS NULL,character_id,NULL)) STORED,
 prize INT UNSIGNED NOT NULL, material INT UNSIGNED NOT NULL, essence TINYINT UNSIGNED NOT NULL,
 prize_id CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 material_id CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 essence_id CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 UNIQUE KEY one_active (active_owner), UNIQUE KEY (prize_id), UNIQUE KEY (material_id), UNIQUE KEY (essence_id),
 KEY history (character_id,purchased_at),
 CHECK (tier<3 AND site DIV 8=tier AND character_id>0 AND cost_pp=ELT(tier+1,5000,10000,25000)),
 CHECK (claimed_at IS NULL OR defeated_at IS NOT NULL),
 CHECK (prize>0 AND material>0 AND essence IN (0,1)),
 CHECK (prize_id<>material_id AND prize_id<>essence_id AND essence_id<>material_id)
) ENGINE=InnoDB;
DELIMITER //
BEGIN NOT ATOMIC
 DECLARE n INT;
 DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
 SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;
 START TRANSACTION;
 SELECT COUNT(*) INTO n FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND ENGINE='InnoDB'
 AND TABLE_NAME IN ('npc_types','nightcap_treasure_config','nightcap_treasure_maps','character_currency','character_advloot_claims','inventory','character_evolving_items');
 IF n<>7 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Treasure storage unavailable'; END IF;
 IF EXISTS(SELECT 1 FROM information_schema.TRIGGERS WHERE TRIGGER_SCHEMA=DATABASE() AND EVENT_OBJECT_TABLE IN ('character_currency','nightcap_treasure_config','nightcap_treasure_maps','npc_types'))
 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Treasure trigger drift'; END IF;
 SELECT COUNT(*) INTO n FROM npc_types WHERE id=999840 AND BINARY name='Tessa_Farcoin' AND merchant_id=0 AND isquest=1 FOR UPDATE;
 IF n<>1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Missing Gilded Court'; END IF;
 SELECT COUNT(*) INTO n FROM npc_types WHERE id BETWEEN 999850 AND 999852 OR name IN ('a_dustbound_sentinel','a_gilded_warden','a_royal_vaultbreaker') FOR UPDATE;
 IF n<>0 OR EXISTS (SELECT 1 FROM spawnentry WHERE npcID BETWEEN 999850 AND 999852) OR EXISTS (SELECT 1 FROM zone_state_spawns WHERE npc_id BETWEEN 999850 AND 999852)
 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Guardian identity collision'; END IF;
 IF NOT EXISTS (SELECT 1 FROM items WHERE id=900000 AND BINARY name='Essence of Ascension')
 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Essence missing'; END IF;
 INSERT INTO npc_types (id,name,level,maxlevel,race,gender,texture,class,bodytype,hp,mindmg,maxdmg,attack_delay,AC,STR,STA,DEX,AGI,MR,FR,CR,DR,PR,size,runspeed,aggroradius,assistradius,npc_faction_id,loottable_id,skip_global_loot,exp_mod,special_abilities,trackable,show_name)
 VALUES (999850,'a_dustbound_sentinel',25,25,1,0,2,1,1,1700,12,48,30,110,95,95,95,95,30,25,25,25,25,6,1.25,1,1,0,0,1,0,'14,1^17,1^21,1',0,1),
 (999851,'a_gilded_warden',45,45,5,1,3,1,1,8500,45,134,27,235,165,165,165,165,65,55,55,55,55,7,1.35,1,1,0,0,1,0,'14,1^17,1^21,1',0,1),
 (999852,'a_royal_vaultbreaker',55,55,2,0,3,1,1,24500,85,245,25,355,210,210,210,210,95,75,75,75,75,8,1.4,1,1,0,0,1,0,'14,1^17,1^21,1',0,1);
 INSERT INTO nightcap_treasure_config (id,revision,sales) VALUES (1,2026122601,0);
 COMMIT;
END //
DELIMITER ;
