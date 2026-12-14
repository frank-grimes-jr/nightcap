"""Private Kunark QA only. Emit a guarded one-time migration or a scoped undo."""
from pathlib import Path
import csv
from progression import TIERS

ROOT = Path(__file__).parent
STATS = ('hp', 'mana', 'healamt', 'spelldmg', 'attack')


def floors():
    with (ROOT / 'earned.csv').open(encoding='utf8') as f:
        for row in csv.DictReader(f):
            for t, suffix in enumerate(TIERS):
                stats = [5 * ((int(row[k]) * (t + 2) + 12) // 25) for k in STATS]
                yield (int(row['id']) + 200000*t, row['name'] + suffix,
                       int(row['classes']), int(row['slots']), *stats)


def migration(undo=None):
    def item(i, name, mask, slots, *values):
        numbers = values if undo is None else undo[i]
        return f"({i},0x{name.encode().hex()},{mask},{slots}," + ','.join(map(str, numbers)) + ')'

    rows = ',\n'.join(item(*r) for r in floors())
    goblins = ','.join(str(int(r.split('\t')[0])) for r in (ROOT / 'goblins.tsv').read_text().splitlines())
    assignments = ','.join(f'i.{k}=GREATEST(i.{k},f.{k})' if undo is None else f'i.{k}=f.{k}' for k in STATS)
    old, new = (673, 9632) if undo is None else (9632, 673)
    expected = 0 if undo is None else 1
    extra = """
 INSERT INTO npc_faction (id,name,primaryfaction,ignore_primary_assist)
 VALUES (9632,'Kunark QA Mountain Death goblins',259,0);
 INSERT INTO npc_faction_entries (npc_faction_id,faction_id,value,npc_value,temp)
 VALUES (9632,259,-5,1,0),(9632,451,5,0,0);
 INSERT INTO lootdrop (id,name,min_expansion,max_expansion)
 VALUES (963229,'Kunark QA Crescent wrist',1,-1);
 INSERT INTO lootdrop_entries (lootdrop_id,item_id,item_charges,equip_item,chance,multiplier,min_expansion,max_expansion)
 VALUES (963229,1613,1,1,100,1,1,-1);
 INSERT INTO loottable_entries (loottable_id,lootdrop_id,multiplier,droplimit,mindrop,probability)
 VALUES (337,963229,1,1,1,2);
""" if undo is None else """
 DELETE FROM loottable_entries WHERE lootdrop_id=963229 AND loottable_id=337;
 DELETE FROM lootdrop_entries WHERE lootdrop_id=963229 AND item_id=1613;
 DELETE FROM lootdrop WHERE id=963229;
 DELETE FROM npc_faction_entries WHERE npc_faction_id=9632;
 DELETE FROM npc_faction WHERE id=9632;
"""
    return f"""DELIMITER //
BEGIN NOT ATOMIC
 DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
 START TRANSACTION;
 IF @kunark_qa_host IS NULL OR @kunark_qa_host<>@@hostname OR
   (SELECT COUNT(*) FROM login_world_servers)<>1 OR
   (SELECT COUNT(*) FROM login_world_servers WHERE long_name='Nightcap Kunark QA')<>1 OR
   (SELECT COUNT(*) FROM rule_values WHERE ruleset_id=1 AND rule_name='Expansion:CurrentExpansion' AND rule_value='1')<>1 OR
   (SELECT COUNT(*) FROM items WHERE id=604516 AND attack>=15 AND hp>=130)<>1 OR
   (SELECT COUNT(*) FROM npc_types WHERE id IN ({goblins}) AND race=137 AND npc_faction_id={old})<>120 OR
   (SELECT COUNT(*) FROM npc_types WHERE npc_faction_id=9632)<>{120*expected} OR
   (SELECT COUNT(*) FROM npc_faction WHERE id=9632)<>{expected} OR
   (SELECT COUNT(*) FROM npc_faction_entries WHERE npc_faction_id=9632)<>{2*expected} OR
   (SELECT COUNT(*) FROM npc_faction_entries WHERE npc_faction_id=673)<>2 OR
   (SELECT COUNT(*) FROM npc_faction_entries WHERE npc_faction_id=673 AND temp=0 AND
     ((faction_id=259 AND value=-5 AND npc_value=1) OR (faction_id=451 AND value=1 AND npc_value=0)))<>2 OR
   (SELECT COUNT(*) FROM npc_types WHERE loottable_id=337)<>3 OR
   (SELECT COUNT(*) FROM npc_types WHERE loottable_id=337 AND id IN (104014,104037,104040))<>3 OR
   (SELECT COUNT(*) FROM lootdrop WHERE id=963229)<>{expected} OR
   (SELECT COUNT(*) FROM lootdrop_entries WHERE lootdrop_id=963229 OR item_id=1613)<>{expected} OR
   (SELECT COUNT(*) FROM loottable_entries WHERE lootdrop_id=963229)<>{expected} THEN
   SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Unexpected private realm, prior migration or source drift';
 END IF;
 CREATE TEMPORARY TABLE earned(id INT PRIMARY KEY,name VARBINARY(255),classes INT,slots INT,
     hp INT,mana INT,healamt INT,spelldmg INT,attack INT);
 INSERT INTO earned VALUES {rows};
 IF (SELECT COUNT(*) FROM earned f JOIN items i USING(id) WHERE BINARY i.name=f.name AND i.classes=f.classes
   AND i.slots=f.slots AND i.itemclass=0)<>276 THEN
   SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Unexpected earned gear identity';
 END IF;
 UPDATE items i JOIN earned f USING(id) SET {assignments};
 UPDATE npc_types SET npc_faction_id={new} WHERE id IN ({goblins}) AND npc_faction_id={old};
 {extra}
 DROP TEMPORARY TABLE earned;
 COMMIT;
END//
DELIMITER ;
"""


if __name__ == '__main__':
    print(migration())
