"""Exercise the saved/public VP condition transition on temporary tables only."""


def transition(reverse=False):
    source, target = (1, 0) if reverse else (0, 1)
    return f"""
    START TRANSACTION;
    SELECT COUNT(*), COALESCE(SUM((id=1 AND name='VeeshanOld' AND value={source})
      OR (id=2 AND name='VeeshanNew' AND value={target})),0)
      INTO @rows, @matches FROM rc_defaults WHERE zone='veeshan' FOR UPDATE;
    SELECT COUNT(*), COALESCE(SUM(instance_id=0 AND ((id=1 AND value={source})
      OR (id=2 AND value={target}))),0) INTO @saved, @valid
      FROM rc_saved WHERE zone='veeshan' FOR UPDATE;
    SET @ok=(@rows=2 AND @matches=2 AND @saved=2 AND @valid=2);
    UPDATE rc_defaults SET value=1-value WHERE @ok AND zone='veeshan' AND id IN (1,2);
    SET @a=ROW_COUNT();
    UPDATE rc_saved SET value=1-value WHERE @ok AND zone='veeshan'
      AND instance_id=0 AND id IN (1,2);
    SELECT @a, ROW_COUNT();
    COMMIT;
    """


def exercise():
    return """
    CREATE TEMPORARY TABLE rc_defaults LIKE spawn_conditions;
    CREATE TEMPORARY TABLE rc_saved LIKE spawn_condition_values;
    INSERT INTO rc_defaults (zone,id,value,name)
      VALUES ('veeshan',1,0,'VeeshanOld'),('veeshan',2,1,'VeeshanNew');
    INSERT INTO rc_saved (zone,id,value,instance_id)
      VALUES ('veeshan',1,0,0),('veeshan',2,1,0),('unrelated',1,9,0);
    """ + transition() + transition() + transition(True) + """
    INSERT INTO rc_saved (zone,id,value,instance_id) VALUES ('veeshan',1,0,5);
    """ + transition() + """
    DELETE FROM rc_saved WHERE zone='veeshan' AND instance_id=5;
    UPDATE rc_saved SET value=0 WHERE zone='veeshan' AND id=2;
    """ + transition() + """
    SELECT GROUP_CONCAT(value ORDER BY id) FROM rc_defaults;
    SELECT GROUP_CONCAT(value ORDER BY zone,id) FROM rc_saved;
    """
