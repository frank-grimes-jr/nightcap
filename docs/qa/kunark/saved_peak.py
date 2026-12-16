"""Isolated pre-play VP saved-state rehearsal, never a shared installer."""


def stage(host, restore=False):
    import re
    if not re.fullmatch(r"[a-f0-9]{12}", host):
        raise ValueError("unexpected host")
    safety = f"""IF @@hostname <> '{host}' OR DATABASE() <> 'peq'
      OR (SELECT COUNT(*) FROM login_world_servers)<>1
      OR (SELECT COUNT(*) FROM login_world_servers WHERE long_name='Nightcap Kunark QA')<>1
      OR EXISTS(SELECT 1 FROM character_data)
      OR EXISTS(SELECT 1 FROM zone_state_spawns WHERE zone_id=108)
      OR EXISTS(SELECT 1 FROM spawn_events WHERE zone='veeshan')
      OR EXISTS(SELECT 1 FROM respawn_times r JOIN spawn2 s ON r.id=s.id WHERE s.zone='veeshan')
      THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Expected empty private fixture'; END IF;"""
    statements = """
    IF EXISTS(SELECT 1 FROM spawn_condition_values WHERE zone='veeshan')
      OR (SELECT COUNT(*) FROM rc24_saved)<>2
      OR (SELECT COUNT(*) FROM rc24_saved WHERE zone='veeshan' AND instance_id=0
      AND ((id=1 AND value=0) OR (id=2 AND value=1)))<>2
      OR (SELECT COUNT(*) FROM spawn_conditions WHERE zone='veeshan'
      AND ((id=1 AND name='VeeshanOld' AND value=1)
        OR (id=2 AND name='VeeshanNew' AND value=0)))<>2
      THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Peak migration incomplete'; END IF;
    INSERT INTO spawn_condition_values (zone,id,value,instance_id)
      SELECT zone,id,1-value,instance_id FROM rc24_saved
      WHERE zone='veeshan' AND instance_id=0 AND id IN (1,2);
    """ if restore else """
    IF EXISTS(SELECT 1 FROM rc24_saved)
      OR (SELECT COUNT(*) FROM spawn_condition_values WHERE zone='veeshan')<>2
      OR (SELECT COUNT(*) FROM spawn_condition_values WHERE zone='veeshan' AND instance_id=0
      AND ((id=1 AND value=0) OR (id=2 AND value=1)))<>2
      OR (SELECT COUNT(*) FROM spawn_conditions WHERE zone='veeshan'
      AND ((id=1 AND name='VeeshanOld' AND value=0)
        OR (id=2 AND name='VeeshanNew' AND value=1)))<>2
      THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Unexpected saved VP state'; END IF;
    INSERT INTO rc24_saved SELECT * FROM spawn_condition_values WHERE zone='veeshan';
    DELETE FROM spawn_condition_values WHERE zone='veeshan' AND instance_id=0 AND id IN (1,2);
    """
    return f"""DELIMITER //
BEGIN NOT ATOMIC
    DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
    START TRANSACTION;
    {safety}
    {statements}
    IF ROW_COUNT()<>2 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Unexpected VP count'; END IF;
    COMMIT;
END//
DELIMITER ;
"""
