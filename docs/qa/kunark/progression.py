"""Generate private QA SQL. The operator must set @kunark_qa_host separately."""
import csv
from pathlib import Path

MANIFEST = Path(__file__).with_name('progression.csv')
STATS = ('hp', 'mana', 'healamt', 'attack')
TIERS = ('', ' (Polished)', ' (Exalted)', ' (Ascended)')


def floors():
    seen = set()
    with MANIFEST.open(encoding='utf8') as source:
        for row in csv.DictReader(source):
            base = int(row['id'])
            assert 0 < base < 200000 and base not in seen
            seen.add(base)
            for tier, suffix in enumerate(TIERS):
                # 40/60/80/100 percent, rounded to nearest five
                stats = tuple(5 * ((int(row[k]) * (tier + 2) + 12) // 25) for k in STATS)
                yield (base + tier * 200000, row['name'] + suffix,
                       int(row['classes']), int(row['slots']), *stats)


def migration():
    rows = ',\n'.join(f"({i},0x{name.encode().hex()},{mask},{slot}," +
                      ','.join(map(str, stats)) + ')'
                      for i, name, mask, slot, *stats in floors())
    return f"""DELIMITER //
BEGIN NOT ATOMIC
 DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
 START TRANSACTION;
 IF @kunark_qa_host IS NULL OR @kunark_qa_host<>@@hostname OR
   (SELECT COUNT(*) FROM login_world_servers)<>1 OR
   (SELECT COUNT(*) FROM login_world_servers WHERE long_name='Nightcap Kunark QA')<>1 OR
   (SELECT COUNT(*) FROM rule_values WHERE ruleset_id=1 AND rule_name='Expansion:CurrentExpansion' AND rule_value='1')<>1 OR
   (SELECT COUNT(*) FROM zone WHERE version=0 AND expansion=1 AND
    ((zoneidnumber=89 AND short_name='sebilis' AND flag_needed IN ('','Trakanon Idol')) OR
     (zoneidnumber=105 AND short_name='charasis' AND flag_needed IN ('','Key to Charasis')) OR
     (zoneidnumber=108 AND short_name='veeshan' AND min_level=55)))<>3 OR
   (SELECT COUNT(*) FROM doors WHERE zone='charasis' AND doorid IN (8,10,11,35,40,46)
    AND keyitem=0 AND lockpick=0)<>6 THEN
   SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Wrong QA realm or zone state';
 END IF;
 CREATE TEMPORARY TABLE floors(id INT PRIMARY KEY, name VARBINARY(255), classes INT,
   slots INT, hp INT, mana INT, healamt INT, attack INT);
 INSERT INTO floors VALUES {rows};
 IF (SELECT COUNT(*) FROM floors f JOIN items i USING(id) WHERE BINARY i.name=f.name
     AND i.classes=f.classes AND i.slots=f.slots AND i.itemclass=0)<>484 THEN
   SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Unexpected Kunark item identity';
 END IF;
 UPDATE items i JOIN floors f USING(id) SET
   i.hp=GREATEST(i.hp,f.hp), i.mana=GREATEST(i.mana,f.mana),
   i.healamt=GREATEST(i.healamt,f.healamt), i.attack=GREATEST(i.attack,f.attack);
 UPDATE zone SET flag_needed='' WHERE version=0 AND expansion=1 AND zoneidnumber IN (89,105);
 DROP TEMPORARY TABLE floors;
 COMMIT;
END//
DELIMITER ;
"""


if __name__ == '__main__':
    print(migration())
