"""Guarded compact item migration using independently captured complete-row hashes."""
import re
import item_stat_rounding as policy


def generate(capture, reverse=False):
    columns = capture['columns']
    if (columns != sorted(set(columns)) or not {'id', *policy.FIELDS} <= set(columns)
            or any(not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', c) for c in columns)):
        raise ValueError('Invalid captured item schema')
    rows = capture['items']
    if not rows or len({r['id'] for r in rows}) != len(rows):
        raise ValueError('Empty or duplicate item identities')
    fields = sorted(policy.FIELDS)
    targets = []
    for row in rows:
        if not policy.eligible(row):
            raise ValueError('Non-equipment target')
        if any(not re.fullmatch('[0-9a-f]{64}', row[k]) for k in ('before_hash','after_hash')):
            raise ValueError('Invalid full-row fingerprints')
        after = policy.apply(row)
        if row['before_hash'] == row['after_hash'] or all(row[f] == after[f] for f in fields):
            raise ValueError('Unchanged migration target')
        left, right = (row['after_hash'],row['before_hash']) if reverse else (row['before_hash'],row['after_hash'])
        values = row if reverse else after
        targets.append('('+','.join([str(row['id']),"'"+left+"'","'"+right+"'"]+
                                   [str(values[f]) for f in fields])+')')
    proc='nightcap_item_rounding_20261205'+('_rollback' if reverse else '')
    fingerprint="SHA2(CONCAT_WS('|',"+','.join("IFNULL(HEX(CAST(`"+c+"` AS CHAR CHARACTER SET utf8mb4)),'NULL')" for c in columns)+'),256)'
    sql=['SET NAMES utf8mb4;',f'DROP PROCEDURE IF EXISTS {proc};',
         'DROP TEMPORARY TABLE IF EXISTS nightcap_rounding;',
         'CREATE TEMPORARY TABLE nightcap_rounding (id INT UNSIGNED PRIMARY KEY, before_hash CHAR(64) CHARACTER SET ascii, after_hash CHAR(64) CHARACTER SET ascii,'+
         ','.join('`'+f+'` BIGINT NOT NULL' for f in fields)+') ENGINE=InnoDB;']
    for start in range(0,len(targets),500):
        sql.append('INSERT INTO nightcap_rounding VALUES '+','.join(targets[start:start+500])+';')
    sql += ['DELIMITER //',f'CREATE PROCEDURE {proc}() BEGIN',
        ' DECLARE finished BOOL DEFAULT FALSE; DECLARE ident INT UNSIGNED; DECLARE old_hash CHAR(64); DECLARE new_hash CHAR(64); DECLARE actual CHAR(64);',
        ' DECLARE targets CURSOR FOR SELECT id,before_hash,after_hash FROM nightcap_rounding ORDER BY id;',
        ' DECLARE CONTINUE HANDLER FOR NOT FOUND SET finished=TRUE;',
        ' DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;',
        ' SET TRANSACTION ISOLATION LEVEL SERIALIZABLE; START TRANSACTION;',
        " IF (SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='items' AND ENGINE='InnoDB')<>1 OR EXISTS(SELECT 1 FROM information_schema.TRIGGERS WHERE TRIGGER_SCHEMA=DATABASE() AND EVENT_OBJECT_TABLE='items') THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Unexpected item storage'; END IF;",
        f" IF (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='items')<>{len(columns)} OR (SELECT COUNT(*) FROM nightcap_rounding)<>{len(rows)} THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Rounding schema or staging drift'; END IF;",
        ' OPEN targets; preflight: LOOP',
        ' FETCH targets INTO ident,old_hash,new_hash; IF finished THEN LEAVE preflight; END IF;',
        " IF (SELECT COUNT(*) FROM items WHERE id=ident)<>1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Missing rounding item'; END IF;",
        f' SELECT {fingerprint} INTO actual FROM items WHERE id=ident FOR UPDATE;',
        " IF actual<>old_hash AND actual<>new_hash THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Rounding full-row drift'; END IF;",
        ' END LOOP; CLOSE targets;',
        ' UPDATE items i JOIN nightcap_rounding v ON i.id=v.id SET '+','.join('i.`'+f+'`=v.`'+f+'`' for f in fields)+';',
        ' SET finished=FALSE; OPEN targets; postflight: LOOP',
        ' FETCH targets INTO ident,old_hash,new_hash; IF finished THEN LEAVE postflight; END IF;',
        f' SELECT {fingerprint} INTO actual FROM items WHERE id=ident;',
        " IF actual<>new_hash THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Rounding afterimage mismatch'; END IF;",
        ' END LOOP; CLOSE targets; COMMIT; END//','DELIMITER ;',f'CALL {proc}();',
        f'DROP PROCEDURE {proc};','DROP TEMPORARY TABLE nightcap_rounding;','']
    return '\n'.join(sql)
