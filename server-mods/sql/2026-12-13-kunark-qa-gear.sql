-- Disposable QA realm only. Apply once with empty zones and paired native build.
DELIMITER //
BEGIN NOT ATOMIC
 DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
 START TRANSACTION;
 IF @@hostname <> @kunark_qa_host OR @kunark_qa_host IS NULL OR
    (SELECT COUNT(*) FROM login_world_servers WHERE long_name='Nightcap Kunark QA')<>1 OR
    (SELECT COUNT(*) FROM rule_values WHERE ruleset_id=1 AND rule_name='Expansion:CurrentExpansion' AND rule_value='1')<>1 OR
    (SELECT COUNT(*) FROM spawn_conditions WHERE zone='veeshan' AND
      ((id=1 AND value=0 AND name='VeeshanOld') OR (id=2 AND value=1 AND name='VeeshanNew')))<>2 OR
    EXISTS(SELECT 1 FROM spawn_condition_values WHERE zone='veeshan') OR
    EXISTS(SELECT 1 FROM zone_state_spawns WHERE zone_id=108) OR
    EXISTS(SELECT 1 FROM spawn_events WHERE zone='veeshan') THEN
   SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Expected untouched private Kunark realm and dormant Peak';
 END IF;

 CREATE TEMPORARY TABLE gear(base_id INT PRIMARY KEY,focus_id INT,worn_id INT,chest INT);
 -- Existing spells only. Haste, healing, mana, damage, regeneration and attack.
 INSERT INTO gear VALUES
 (1268,3537,0,1),(1606,3537,0,1),(1626,0,2687,0),(1627,3501,0,0),
 (3203,0,2687,1),(4516,0,2687,1),(4520,0,2191,0),(4523,0,2687,1),
 (4527,3537,0,0),(4530,3501,0,1),(4534,3537,0,0),(4537,0,2191,1),
 (4541,3537,0,0),(4544,3501,0,1),(4548,3525,0,0),(4551,0,2191,1),
 (4555,0,2687,0),(4558,0,2687,1),(4562,0,2191,0),(4565,3501,0,1),
 (4569,3525,0,0),(4572,3501,0,1),(4576,3537,0,0),(4582,3525,0,0),
 (5461,0,2191,1),(5465,3537,0,0),(5809,0,2687,1),(6674,3513,0,0),
 (6675,3537,0,0),(6676,3537,0,0),(6677,3513,0,0);
 CREATE TEMPORARY TABLE targets AS SELECT gear.*,base_id+delta AS item_id FROM gear
 CROSS JOIN (SELECT 0 delta UNION ALL SELECT 200000 UNION ALL SELECT 400000 UNION ALL SELECT 600000) t;
 IF (SELECT COUNT(*) FROM items i JOIN targets t ON i.id=t.item_id
  WHERE i.focuseffect=-1 AND i.worneffect=-1 AND i.focustype=0 AND i.worntype=0
    AND (t.chest=0 OR (i.slots=131072 AND i.augslot3type=0 AND i.augslot3visible=1
      AND 22 NOT IN(i.augslot1type,i.augslot2type,i.augslot4type,i.augslot5type,i.augslot6type))))<>124 THEN
   SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Unexpected focus, worn or socket preimage';
 END IF;
 UPDATE items i JOIN targets t ON i.id=t.item_id SET
 i.focuseffect=IF(t.focus_id>0,t.focus_id,i.focuseffect),i.focustype=IF(t.focus_id>0,6,i.focustype),
 i.worneffect=IF(t.worn_id>0,t.worn_id,i.worneffect),i.worntype=IF(t.worn_id>0,2,i.worntype),
 i.augslot3type=IF(t.chest=1,22,i.augslot3type);
 CREATE TEMPORARY TABLE trophies(idx INT PRIMARY KEY,npc INT,lt INT,label VARCHAR(64),hp INT,mana INT,ac INT,atk INT,heal INT,dmg INT);
 INSERT INTO trophies VALUES
 (0,102112,1128,'Sathir''s Bloodstone',50,0,0,10,0,0),
 (1,89154,331,'Trakanon''s Heartscale',75,0,10,0,0,0),
 (2,91093,4475,'Talendor''s Ember',0,50,0,0,10,10),
 (3,108509,87652,'Silverwing''s Mercy',0,75,0,0,15,0),
 (4,108510,87653,'Phara Dar''s Aegis',100,0,10,0,0,0),
 (5,108511,87654,'Xygoz''s Dream',0,75,0,0,0,15),
 (6,108512,87655,'Druushk''s Fury',50,0,0,15,0,0),
 (7,108513,87656,'Nexona''s Twilight',50,50,0,0,5,10),
 (8,108517,87657,'Hoshkar''s Ward',75,0,5,0,10,0);
 IF EXISTS(SELECT 1 FROM items WHERE id BETWEEN 963220 AND 963228) OR
    EXISTS(SELECT 1 FROM lootdrop WHERE id BETWEEN 990100 AND 990108) OR
    EXISTS(SELECT 1 FROM lootdrop_entries WHERE lootdrop_id BETWEEN 990100 AND 990108 OR item_id BETWEEN 963220 AND 963228) OR
    EXISTS(SELECT 1 FROM loottable_entries WHERE lootdrop_id BETWEEN 990100 AND 990108) OR
    (SELECT COUNT(*) FROM npc_types n JOIN trophies t ON n.loottable_id=t.lt)<>9 OR
    (SELECT COUNT(*) FROM npc_types n JOIN trophies t ON n.loottable_id=t.lt AND n.id=t.npc)<>9 OR
    (SELECT COUNT(*) FROM items WHERE id=963203 AND name='Underfoot Sliver' AND itemtype=54 AND slots=131072
      AND augtype=2097152 AND loregroup=-1 AND ac=6 AND hp=40 AND mr=10)<>1 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Unexpected trophy, source or loot allocation';
 END IF;
 CREATE TEMPORARY TABLE model LIKE items;
 INSERT INTO model SELECT * FROM items WHERE id=963203;
 FOR r IN (SELECT * FROM trophies ORDER BY idx) DO
   UPDATE model SET id=963220+r.idx,name=r.label,lore=r.label,icon=946+r.idx,
     hp=r.hp,mana=r.mana,ac=r.ac,attack=r.atk,healamt=r.heal,spelldmg=r.dmg,mr=0,reqlevel=IF(r.idx<3,55,60),reclevel=IF(r.idx<3,55,60);
   INSERT INTO items SELECT * FROM model;
   INSERT INTO lootdrop(id,name,min_expansion,max_expansion) VALUES(990100+r.idx,r.label,1,-1);
   INSERT INTO lootdrop_entries(lootdrop_id,item_id,item_charges,equip_item,chance,multiplier,min_expansion,max_expansion)
      VALUES(990100+r.idx,963220+r.idx,1,0,100,1,1,-1);
   INSERT INTO loottable_entries(loottable_id,lootdrop_id,multiplier,droplimit,mindrop,probability)
      VALUES(r.lt,990100+r.idx,1,1,1,20);
 END FOR;
 UPDATE spawn_conditions SET value=IF(id=1,1,0) WHERE zone='veeshan' AND id IN(1,2);
 IF (SELECT COUNT(*) FROM items WHERE id BETWEEN 963220 AND 963228 AND loregroup=-1 AND slots=131072)<>9 THEN
   SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Unexpected trophy count';
 END IF;
 COMMIT;
END//
DELIMITER ;
