-- Apply with the AA catalog and zone build during a coordinated release.
-- Identify (305) supplies a stock RoF2 item-click token. The zone handles the
-- real ring and suppresses the follow-up cast. All gear stays in character_pet_armor.
DROP TEMPORARY TABLE IF EXISTS nightcap_dimensional_ring;
CREATE TEMPORARY TABLE nightcap_dimensional_ring LIKE items;
INSERT INTO nightcap_dimensional_ring
    (id, Name, lore, itemclass, itemtype, slots, classes, races, icon, idfile,
     nodrop, norent, nopet, loregroup, stacksize, maxcharges, price, sellrate,
     clickeffect, clicktype, clicklevel, clicklevel2, clickname)
VALUES
    (990055, 'Dimensional Armory Ring', 'A key to your Magician pet''s equipment', 0, 29,
     98304, 4096, 65535, 615, 'IT63', 0, 255, 1, -1, 1, -1, 0, 0,
     305, 1, 50, 50, 'Open Dimensional Armory');

DELIMITER //
BEGIN NOT ATOMIC
    DECLARE present_id INT DEFAULT NULL;
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET present_id = NULL;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;
    START TRANSACTION;
    SELECT id INTO present_id FROM items WHERE id = 990055 FOR UPDATE;
    IF present_id IS NULL THEN
        INSERT INTO items SELECT * FROM nightcap_dimensional_ring;
    ELSEIF (SELECT COUNT(*) FROM (
        SELECT r.*, BINARY r.Name AS exact_name, BINARY r.lore AS exact_lore,
               BINARY r.clickname AS exact_clickname FROM nightcap_dimensional_ring AS r
        EXCEPT
        SELECT i.*, BINARY i.Name, BINARY i.lore, BINARY i.clickname FROM items AS i WHERE i.id = 990055
    ) AS changed) <> 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Dimensional Armory Ring item ID collision or definition drift';
    END IF;
    COMMIT;
END//
DELIMITER ;
DROP TEMPORARY TABLE nightcap_dimensional_ring;
