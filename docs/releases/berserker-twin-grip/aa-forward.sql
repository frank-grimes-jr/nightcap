DROP PROCEDURE IF EXISTS install_nightcap_twin_grip;
DELIMITER //
CREATE PROCEDURE install_nightcap_twin_grip()
BEGIN
 DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
 SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;
 START TRANSACTION;
 IF (SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='aa_ability' AND ENGINE='InnoDB')<>1 OR EXISTS (SELECT 1 FROM information_schema.TRIGGERS WHERE TRIGGER_SCHEMA=DATABASE() AND EVENT_OBJECT_TABLE='aa_ability') THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Unexpected Twin Grip content storage'; END IF;
 IF (SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='aa_rank_effects' AND ENGINE='InnoDB')<>1 OR EXISTS (SELECT 1 FROM information_schema.TRIGGERS WHERE TRIGGER_SCHEMA=DATABASE() AND EVENT_OBJECT_TABLE='aa_rank_effects') THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Unexpected Twin Grip content storage'; END IF;
 IF (SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='aa_rank_prereqs' AND ENGINE='InnoDB')<>1 OR EXISTS (SELECT 1 FROM information_schema.TRIGGERS WHERE TRIGGER_SCHEMA=DATABASE() AND EVENT_OBJECT_TABLE='aa_rank_prereqs') THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Unexpected Twin Grip content storage'; END IF;
 IF (SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='aa_ranks' AND ENGINE='InnoDB')<>1 OR EXISTS (SELECT 1 FROM information_schema.TRIGGERS WHERE TRIGGER_SCHEMA=DATABASE() AND EVENT_OBJECT_TABLE='aa_ranks') THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Unexpected Twin Grip content storage'; END IF;
 IF EXISTS (SELECT 1 FROM aa_ability WHERE (first_rank_id=49984 OR name='Twin Grip') AND id<>30205)
 OR EXISTS (SELECT 1 FROM aa_ranks WHERE (prev_id=49984 OR next_id=49984 OR
     50016 IN (title_sid, desc_sid, upper_hotkey_sid, lower_hotkey_sid)) AND id<>49984)
 OR EXISTS (SELECT 1 FROM aa_rank_prereqs WHERE aa_id=30205)
 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Twin Grip identifiers already referenced'; END IF;
 IF EXISTS (SELECT 1 FROM character_alternate_abilities WHERE aa_id=49984)
 AND (NOT EXISTS (SELECT 1 FROM aa_ability WHERE id=30205) OR NOT EXISTS (SELECT 1 FROM aa_ranks WHERE id=49984))
 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Twin Grip has orphaned ownership'; END IF;
 UPDATE aa_ranks SET level_req=1 WHERE `id` <=> 49984 AND `upper_hotkey_sid` <=> -1 AND `lower_hotkey_sid` <=> -1 AND `title_sid` <=> 50016 AND `desc_sid` <=> 50016 AND `cost` <=> 9 AND `level_req` <=> 50 AND `spell` <=> -1 AND `spell_type` <=> 0 AND `recast_time` <=> 0 AND `expansion` <=> 0 AND `prev_id` <=> -1 AND `next_id` <=> -1
 AND EXISTS (SELECT 1 FROM aa_ability WHERE `id` <=> 30205 AND BINARY `name` <=> BINARY CONVERT(X'5477696e2047726970' USING utf8mb4) AND `category` <=> -1 AND `classes` <=> 32768 AND `races` <=> 65535 AND `drakkin_heritage` <=> 127 AND `deities` <=> 131071 AND `status` <=> 0 AND `type` <=> 3 AND `charges` <=> 0 AND `grant_only` <=> 0 AND `first_rank_id` <=> 49984 AND `enabled` <=> 1 AND `reset_on_death` <=> 0 AND `auto_grant_enabled` <=> 0);
 IF NOT ((SELECT COUNT(*) FROM aa_ability WHERE `id` <=> 30205)=1 AND NOT EXISTS (SELECT 1 FROM aa_ability WHERE `id` <=> 30205 AND NOT ((`id` <=> 30205 AND BINARY `name` <=> BINARY CONVERT(X'5477696e2047726970' USING utf8mb4) AND `category` <=> -1 AND `classes` <=> 32768 AND `races` <=> 65535 AND `drakkin_heritage` <=> 127 AND `deities` <=> 131071 AND `status` <=> 0 AND `type` <=> 3 AND `charges` <=> 0 AND `grant_only` <=> 0 AND `first_rank_id` <=> 49984 AND `enabled` <=> 1 AND `reset_on_death` <=> 0 AND `auto_grant_enabled` <=> 0)))) THEN
  IF NOT ((SELECT COUNT(*) FROM aa_ability WHERE `id` <=> 30205)=0 AND NOT EXISTS (SELECT 1 FROM aa_ability WHERE `id` <=> 30205 AND NOT (FALSE))) THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Twin Grip aa_ability preimage drift'; END IF;
  INSERT INTO aa_ability (`id`,`name`,`category`,`classes`,`races`,`drakkin_heritage`,`deities`,`status`,`type`,`charges`,`grant_only`,`first_rank_id`,`enabled`,`reset_on_death`,`auto_grant_enabled`) VALUES (30205,CONVERT(X'5477696e2047726970' USING utf8mb4),-1,32768,65535,127,131071,0,3,0,0,49984,1,0,0);
  IF NOT ((SELECT COUNT(*) FROM aa_ability WHERE `id` <=> 30205)=1 AND NOT EXISTS (SELECT 1 FROM aa_ability WHERE `id` <=> 30205 AND NOT ((`id` <=> 30205 AND BINARY `name` <=> BINARY CONVERT(X'5477696e2047726970' USING utf8mb4) AND `category` <=> -1 AND `classes` <=> 32768 AND `races` <=> 65535 AND `drakkin_heritage` <=> 127 AND `deities` <=> 131071 AND `status` <=> 0 AND `type` <=> 3 AND `charges` <=> 0 AND `grant_only` <=> 0 AND `first_rank_id` <=> 49984 AND `enabled` <=> 1 AND `reset_on_death` <=> 0 AND `auto_grant_enabled` <=> 0)))) THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Twin Grip aa_ability afterimage mismatch'; END IF;
 END IF;
 IF NOT ((SELECT COUNT(*) FROM aa_ranks WHERE `id` <=> 49984)=1 AND NOT EXISTS (SELECT 1 FROM aa_ranks WHERE `id` <=> 49984 AND NOT ((`id` <=> 49984 AND `upper_hotkey_sid` <=> -1 AND `lower_hotkey_sid` <=> -1 AND `title_sid` <=> 50016 AND `desc_sid` <=> 50016 AND `cost` <=> 9 AND `level_req` <=> 1 AND `spell` <=> -1 AND `spell_type` <=> 0 AND `recast_time` <=> 0 AND `expansion` <=> 0 AND `prev_id` <=> -1 AND `next_id` <=> -1)))) THEN
  IF NOT ((SELECT COUNT(*) FROM aa_ranks WHERE `id` <=> 49984)=0 AND NOT EXISTS (SELECT 1 FROM aa_ranks WHERE `id` <=> 49984 AND NOT (FALSE))) THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Twin Grip aa_ranks preimage drift'; END IF;
  INSERT INTO aa_ranks (`id`,`upper_hotkey_sid`,`lower_hotkey_sid`,`title_sid`,`desc_sid`,`cost`,`level_req`,`spell`,`spell_type`,`recast_time`,`expansion`,`prev_id`,`next_id`) VALUES (49984,-1,-1,50016,50016,9,1,-1,0,0,0,-1,-1);
  IF NOT ((SELECT COUNT(*) FROM aa_ranks WHERE `id` <=> 49984)=1 AND NOT EXISTS (SELECT 1 FROM aa_ranks WHERE `id` <=> 49984 AND NOT ((`id` <=> 49984 AND `upper_hotkey_sid` <=> -1 AND `lower_hotkey_sid` <=> -1 AND `title_sid` <=> 50016 AND `desc_sid` <=> 50016 AND `cost` <=> 9 AND `level_req` <=> 1 AND `spell` <=> -1 AND `spell_type` <=> 0 AND `recast_time` <=> 0 AND `expansion` <=> 0 AND `prev_id` <=> -1 AND `next_id` <=> -1)))) THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Twin Grip aa_ranks afterimage mismatch'; END IF;
 END IF;
 IF NOT ((SELECT COUNT(*) FROM aa_rank_effects WHERE `rank_id` <=> 49984)=0 AND NOT EXISTS (SELECT 1 FROM aa_rank_effects WHERE `rank_id` <=> 49984 AND NOT (FALSE))) THEN
  IF NOT ((SELECT COUNT(*) FROM aa_rank_effects WHERE `rank_id` <=> 49984)=0 AND NOT EXISTS (SELECT 1 FROM aa_rank_effects WHERE `rank_id` <=> 49984 AND NOT (FALSE))) THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Twin Grip aa_rank_effects preimage drift'; END IF;
  IF NOT ((SELECT COUNT(*) FROM aa_rank_effects WHERE `rank_id` <=> 49984)=0 AND NOT EXISTS (SELECT 1 FROM aa_rank_effects WHERE `rank_id` <=> 49984 AND NOT (FALSE))) THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Twin Grip aa_rank_effects afterimage mismatch'; END IF;
 END IF;
 IF NOT ((SELECT COUNT(*) FROM aa_rank_prereqs WHERE `rank_id` <=> 49984)=0 AND NOT EXISTS (SELECT 1 FROM aa_rank_prereqs WHERE `rank_id` <=> 49984 AND NOT (FALSE))) THEN
  IF NOT ((SELECT COUNT(*) FROM aa_rank_prereqs WHERE `rank_id` <=> 49984)=0 AND NOT EXISTS (SELECT 1 FROM aa_rank_prereqs WHERE `rank_id` <=> 49984 AND NOT (FALSE))) THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Twin Grip aa_rank_prereqs preimage drift'; END IF;
  IF NOT ((SELECT COUNT(*) FROM aa_rank_prereqs WHERE `rank_id` <=> 49984)=0 AND NOT EXISTS (SELECT 1 FROM aa_rank_prereqs WHERE `rank_id` <=> 49984 AND NOT (FALSE))) THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Twin Grip aa_rank_prereqs afterimage mismatch'; END IF;
 END IF;
 COMMIT;
END//
DELIMITER ;
CALL install_nightcap_twin_grip();
DROP PROCEDURE install_nightcap_twin_grip;
