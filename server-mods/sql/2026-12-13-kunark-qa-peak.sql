-- Follow the Kunark QA gear migration. Run with the private game closed.
DELIMITER //
BEGIN NOT ATOMIC
 DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
 START TRANSACTION;
 IF @kunark_qa_host IS NULL OR @kunark_qa_host<>@@hostname OR
   (SELECT COUNT(*) FROM login_world_servers WHERE long_name='Nightcap Kunark QA')<>1 OR
   (SELECT COUNT(*) FROM rule_values WHERE ruleset_id=1 AND rule_name='Expansion:CurrentExpansion' AND rule_value='1')<>1 OR
   (SELECT COUNT(*) FROM spawn_conditions WHERE zone='veeshan' AND ((id=1 AND value=1) OR (id=2 AND value=0)))<>2 OR
   (SELECT COUNT(*) FROM items WHERE id BETWEEN 963220 AND 963228 AND augtype=2097152)<>9 THEN
   SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Expected original Peak on QA';
 END IF;
 CREATE TEMPORARY TABLE gear(base_id INT PRIMARY KEY,focus_id INT,worn_id INT,chest INT);
 INSERT INTO gear VALUES
 (1602,3537,0,1),(10845,3525,0,1),(24623,3513,0,1),(24604,3525,0,1),
 (10851,0,2687,0),(10913,0,1299,0),(10892,3501,0,0),(10914,3537,0,0),
 (6670,3501,0,0),(6673,3501,0,0),(6200,0,2191,0),(24615,3513,0,0),
 (24622,0,2191,0),(5606,0,2191,0);
 CREATE TEMPORARY TABLE targets AS SELECT gear.*,base_id+delta AS item_id FROM gear
 CROSS JOIN (SELECT 0 delta UNION ALL SELECT 200000 UNION ALL SELECT 400000 UNION ALL SELECT 600000) t;
 IF (SELECT COUNT(*) FROM items i JOIN targets t ON i.id=t.item_id
  WHERE i.focuseffect=-1 AND i.worneffect=-1 AND i.focustype=0 AND i.worntype=0
    AND (t.chest=0 OR (i.slots=131072 AND i.augslot3type=0 AND i.augslot3visible=1
      AND 22 NOT IN(i.augslot1type,i.augslot2type,i.augslot4type,i.augslot5type,i.augslot6type))))<>56 THEN
   SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Peak gear preimage mismatch';
 END IF;
 UPDATE items i JOIN targets t ON i.id=t.item_id SET
 i.focuseffect=IF(t.focus_id>0,t.focus_id,i.focuseffect),i.focustype=IF(t.focus_id>0,6,i.focustype),
 i.worneffect=IF(t.worn_id>0,t.worn_id,i.worneffect),i.worntype=IF(t.worn_id>0,2,i.worntype),
 i.augslot3type=IF(t.chest=1,22,i.augslot3type);
 COMMIT;
END//
DELIMITER ;
