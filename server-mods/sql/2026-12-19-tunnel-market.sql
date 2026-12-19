-- Install with tools/tunnel_market.py on a stopped, backed-up multi-offer market.
DELIMITER //
CREATE OR REPLACE PROCEDURE nightcap_market_refresh(
  IN current_era INT, IN current_loot INT, IN current_buy DECIMAL(12,6), IN world_boot BOOLEAN)
rotation: BEGIN
  DECLARE finished, active, expected_loot, previous_era INT DEFAULT 0;
  DECLARE actor_npc, actor_zone, chosen INT;
  DECLARE expected_buy DECIMAL(12,6);
  DECLARE generation BIGINT UNSIGNED;
  DECLARE last_roll TIMESTAMP;
  DECLARE cities CURSOR FOR
    SELECT npc_id,zone_id FROM nightcap_market_actors WHERE kind='find' ORDER BY RAND();
  DECLARE CONTINUE HANDLER FOR NOT FOUND SET finished=1;
  DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;

  START TRANSACTION;
  -- Trade locks this row first too. A second world tick sees the new deadline.
  SELECT enabled,epoch+1,loot_multiplier,buy_cost_mod,rotated_at,expansion
    INTO active,generation,expected_loot,expected_buy,last_roll,previous_era
    FROM nightcap_market_state WHERE id=1 FOR UPDATE;
  IF finished OR active<>1 OR current_era NOT BETWEEN 0 AND 30 THEN
    ROLLBACK;
    LEAVE rotation;
  END IF;
  IF current_loot<>expected_loot OR current_buy<>expected_buy THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Reprice market for changed earning rules';
  END IF;
  IF NOT world_boot THEN
    IF previous_era<>current_era THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Restart world after an era change';
    END IF;
    IF last_roll IS NOT NULL AND CURRENT_TIMESTAMP < last_roll + INTERVAL 3 HOUR THEN
      ROLLBACK;
      LEAVE rotation;
    END IF;
    DELETE FROM nightcap_market_offers WHERE zone_id=22 AND kind IN ('sell','buy');
    -- The generation is global. Carry city stock forward, including spent finds.
    UPDATE nightcap_market_offers SET epoch=generation WHERE kind='find';
  ELSE
    DELETE FROM nightcap_market_offers;
    -- Keep the existing one-per-city, two-per-item startup lottery.
    OPEN cities;
    city_loop: LOOP
      FETCH cities INTO actor_npc,actor_zone;
      IF finished THEN LEAVE city_loop; END IF;
      SET chosen=(
        SELECT c.item_id FROM nightcap_market_catalog c JOIN items i ON i.id=c.item_id
        WHERE c.pool='find' AND c.min_expansion<=current_era
          AND (c.max_expansion<0 OR c.max_expansion>=current_era)
          AND i.nodrop<>0 AND i.norent<>0 AND i.stackable=0 AND i.maxcharges=0
          AND i.itemclass=0 AND i.questitemflag=0 AND i.attuneable=0
          AND c.buy_cp<c.sell_cp AND c.buy_cp<c.find_cp
          AND (SELECT COUNT(*) FROM nightcap_market_offers o WHERE o.item_id=c.item_id)<2
          AND NOT EXISTS (SELECT 1 FROM merchantlist m JOIN npc_types n ON n.merchant_id=m.merchantid
                          WHERE m.item=c.item_id AND n.id=actor_npc)
        ORDER BY (SELECT COUNT(*) FROM nightcap_market_offers o WHERE o.item_id=c.item_id), RAND() LIMIT 1
      );
      INSERT INTO nightcap_market_offers(npc_id,epoch,zone_id,kind,item_id,price_cp)
        SELECT actor_npc,generation,actor_zone,'find',item_id,find_cp
        FROM nightcap_market_catalog WHERE item_id=chosen;
    END LOOP;
    CLOSE cities;
  END IF;

  -- Index two independent 14-item lists. Each step is coprime to 14 so every
  -- trader reaches every item. Different steps break up fixed pairs and bids.
  INSERT INTO nightcap_market_offers(npc_id,epoch,zone_id,kind,item_id,price_cp)
  WITH actors AS (
    SELECT npc_id,kind,ROW_NUMBER() OVER(PARTITION BY kind ORDER BY npc_id)-1 AS pos
    FROM nightcap_market_actors WHERE zone_id=22 AND kind IN ('sell','buy')
  ), slots AS (
    SELECT a.*,IF(current_era=0,0,s.slot) AS era,
           IF(current_era=0,2*a.pos+s.slot,a.pos) AS idx
    FROM actors a CROSS JOIN (SELECT 0 AS slot UNION ALL SELECT 1) s
  ), stock AS (
    SELECT c.*,ROW_NUMBER() OVER(PARTITION BY c.min_expansion ORDER BY c.item_id)-1 AS pos,
           COUNT(*) OVER(PARTITION BY c.min_expansion) AS pool_size
    FROM nightcap_market_catalog c JOIN items i ON i.id=c.item_id
    WHERE c.pool='tunnel' AND c.min_expansion<=current_era
      AND (c.max_expansion<0 OR c.max_expansion>=current_era)
      AND i.nodrop<>0 AND i.norent<>0 AND i.stackable=0 AND i.maxcharges=0
      AND i.itemclass=0 AND i.questitemflag=0 AND i.attuneable=0
      AND c.buy_cp>0 AND c.buy_cp<c.sell_cp AND c.buy_cp<c.find_cp
      AND NOT EXISTS (SELECT 1 FROM merchantlist m WHERE m.item=c.item_id)
  )
  SELECT a.npc_id,generation,22,a.kind,c.item_id,IF(a.kind='sell',c.sell_cp,c.buy_cp)
  FROM slots a JOIN stock c ON c.min_expansion=a.era AND c.pool_size=14
    AND c.pos=MOD(a.idx + MOD(generation,14)*IF(a.era=0,5,9) + IF(a.kind='buy',8,0),14);
  IF ROW_COUNT()<>32 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Incomplete tunnel roster or unsafe stock';
  END IF;
  UPDATE nightcap_market_state SET epoch=generation,expansion=current_era,rotated_at=CURRENT_TIMESTAMP WHERE id=1;
  COMMIT;
END //

CREATE OR REPLACE PROCEDURE nightcap_market_rotate(
  IN current_era INT, IN current_loot INT, IN current_buy DECIMAL(12,6))
BEGIN
  CALL nightcap_market_refresh(current_era,current_loot,current_buy,1);
END //
DELIMITER ;
