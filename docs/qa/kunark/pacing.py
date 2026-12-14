"""Emit guarded private Kunark QA SQL for an offline world. Use --undo for reversal."""
import csv
from pathlib import Path
import sys

ROOT = Path(__file__).parent


def records(file, count):
    with (ROOT / file).open() as source:
        rows = list(csv.reader(source))[1:]
    if len(rows) != count or len({row[0] for row in rows}) != count:
        raise ValueError(file)
    return ',\n'.join('(' + ','.join(str(int(v)) if v.isdigit() else '0x' + v.encode().hex()
                                     for v in row) + ')' for row in rows)


def migration(undo=False):
    a, b = ('new', 'old') if undo else ('old', 'new')
    prior, target = ('0', 'f.weight') if undo else ('f.weight', '0')
    return f"""DELIMITER //
BEGIN NOT ATOMIC
 DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
 START TRANSACTION;
 IF @kunark_qa_host IS NULL OR @kunark_qa_host<>@@hostname OR
    (SELECT COUNT(*) FROM login_world_servers)<>1 OR
    (SELECT COUNT(*) FROM login_world_servers WHERE long_name='Nightcap Kunark QA')<>1 OR
    (SELECT COUNT(*) FROM rule_values WHERE ruleset_id=1 AND
     ((rule_name='Expansion:CurrentExpansion' AND rule_value='1') OR
      (rule_name='Zone:GlobalLootMultiplier' AND rule_value='4')))<>2 OR
    (SELECT COUNT(*) FROM spawn_conditions WHERE zone='veeshan'
      AND ((id=1 AND value=1) OR (id=2 AND value=0)))<>2 OR
    EXISTS(SELECT 1 FROM spawn_condition_values WHERE zone='veeshan' AND instance_id=0) OR
    (SELECT COUNT(*) FROM npc_types WHERE npc_faction_id=9632)<>120 THEN
   SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Expected private original Peak after earned rewards';
 END IF;
 CREATE TEMPORARY TABLE pacing(spawn INT PRIMARY KEY,zone VARCHAR(32),gid INT,npc INT,
   old_time INT,old_var INT,new_time INT,new_var INT);
 CREATE TEMPORARY TABLE deferred(gid INT PRIMARY KEY,npc INT,weight INT);
 INSERT INTO pacing VALUES {records('timers.csv',103)};
 INSERT INTO deferred VALUES {records('echoes.csv',44)};
 IF (SELECT COUNT(*) FROM pacing p JOIN spawn2 s ON s.id=p.spawn AND s.zone=p.zone
    AND s.spawngroupID=p.gid AND s.version IN (0,-1) JOIN spawnentry e ON e.spawngroupID=p.gid
    AND e.npcID=p.npc AND e.chance=100 JOIN zone z ON z.short_name=p.zone AND z.version=0
    AND z.expansion=1 WHERE s.respawntime=p.{a}_time AND s.variance=p.{a}_var)<>103 OR
    (SELECT COUNT(*) FROM deferred f JOIN spawnentry e ON e.spawngroupID=f.gid AND e.npcID=f.npc
     WHERE e.chance={prior} AND f.npc IN(89139,103161))<>44 OR
    (SELECT COUNT(*) FROM spawnentry WHERE npcID IN(89139,103161))<>44 OR
    (SELECT COUNT(*) FROM spawn2 s JOIN deferred f ON s.spawngroupID=f.gid)<>51 OR
    EXISTS(SELECT 1 FROM deferred f JOIN spawn2 s ON s.spawngroupID=f.gid
      WHERE s.zone<>IF(f.npc=89139,'sebilis','chardok')) OR
    EXISTS(SELECT 1 FROM deferred f WHERE NOT EXISTS(SELECT 1 FROM spawnentry e
      WHERE e.spawngroupID=f.gid AND e.npcID<>f.npc AND e.chance>0 AND e.min_expansion<=1
      AND (e.max_expansion<0 OR e.max_expansion>=1) AND e.condition_value_filter=1
      AND COALESCE(e.content_flags,'')='' AND COALESCE(e.content_flags_disabled,'')='')) THEN
   SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Spawn, alternative or timer drift';
 END IF;
 IF EXISTS(SELECT 1 FROM respawn_times r JOIN pacing p ON p.spawn=r.id WHERE r.instance_id=0) OR
    EXISTS(SELECT 1 FROM zone_state_spawns WHERE npc_id IN(89139,103161)
      AND instance_id=0 AND is_corpse=0) OR
    EXISTS(SELECT 1 FROM zone_state_spawns s JOIN pacing p ON s.spawn2_id=p.spawn
      WHERE s.instance_id=0 AND s.is_corpse=0 AND
      (s.npc_id<>p.npc OR s.respawn_time<>p.{a}_time OR s.variance<>p.{a}_var)) THEN
   SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Reconcile active timers or saved actors before install';
 END IF;
 UPDATE spawn2 s JOIN pacing p ON p.spawn=s.id
    SET s.respawntime=p.{b}_time,s.variance=p.{b}_var;
 UPDATE zone_state_spawns s JOIN pacing p ON p.spawn=s.spawn2_id AND p.npc=s.npc_id
    SET s.respawn_time=p.{b}_time,s.variance=p.{b}_var WHERE s.instance_id=0 AND s.is_corpse=0;
 UPDATE spawnentry e JOIN deferred f ON f.gid=e.spawngroupID AND f.npc=e.npcID SET e.chance={target};
 DROP TEMPORARY TABLE pacing,deferred;
 COMMIT;
END//
DELIMITER ;
"""


if __name__ == '__main__':
    print(migration('--undo' in sys.argv))
