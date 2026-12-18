"""Exercise a fresh disposable MariaDB, never a running game schema. Pass a DDL-only dump."""
import argparse
import subprocess
import time
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MOVE = (ROOT / "server-mods/sql/2026-12-18-fiery-defender.sql").read_text()
FORWARD = "SET @keeper_action='apply';\n" + MOVE
UNDO = "SET @keeper_action='undo';\n" + MOVE
SEED = """
INSERT INTO spawn2(id,spawngroupID,zone,version,x,y,z,heading,respawntime,variance,min_expansion,max_expansion)
VALUES(16075,10318,'hole',0,266,-179,-290.38,0,172800,34560,1,-1),
(9310000,9310000,'hole',0,210,733,-892.9,256,259200,43200,0,5);
INSERT INTO spawnentry(spawngroupID,npcID,chance,min_expansion,max_expansion)
VALUES(10318,39116,100,-1,-1);
INSERT INTO respawn_times(id,start,duration,expire_at,instance_id) VALUES(16075,100,172800,172900,0);
INSERT INTO spawn2_disabled(spawn2_id,instance_id,disabled) VALUES(16075,9,1);
"""
STATE = """INSERT INTO zone_state_spawns(id,zone_id,instance_id,is_corpse,is_zone,npc_id,spawn2_id,
spawngroup_id,x,y,z,heading,hp,loot_data,respawn_time,variance,enabled) VALUES """
PROTECTED = STATE + """
(1,39,9,0,0,39116,16075,10318,266,-179,-290.28,8,100,'private',172800,34560,1),
(2,39,0,1,0,39116,16075,10318,266,-179,-290.28,8,0,'corpse',172800,34560,1),
(3,39,0,0,0,39138,9310000,9310000,210,733,-892.9,256,40000,'other',259200,43200,1);
"""
LIVE = STATE + "(4,39,0,0,0,39116,16075,10318,266,-179,-290.28,75,12500,'29000',172800,34560,1);"
DEAD = STATE + "(4,39,0,0,0,0,16075,10318,266,-179,-290.38,0,0,'empty',172800,34560,1);"
SNAP = "\n".join("SELECT * FROM " + t + " ORDER BY 1;" for t in
                 ("spawn2", "spawnentry", "zone_state_spawns", "respawn_times", "spawn2_disabled"))


def run(ddl):
    name = "defender-test-" + uuid.uuid4().hex[:12]
    subprocess.run(["docker","run","--rm","-d","--network","none","--name",name,
                    "--tmpfs","/var/lib/mysql:rw,size=512m","-e","MARIADB_ALLOW_EMPTY_ROOT_PASSWORD=1",
                    "mariadb:10.11","--skip-networking"], check=True)

    def sql(statement, error=None):
        result = subprocess.run(["docker","exec","-i",name,"mariadb","-BN","--raw"],
                                text=True, input=statement, capture_output=True)
        if error:
            assert result.returncode and error in result.stderr, result.stderr
        else:
            assert result.returncode == 0, result.stderr
        return result.stdout

    try:
        for _ in range(60):
            if not subprocess.call(["docker","exec",name,"sh","-c",
                    'test "$(cat /proc/1/comm)" = mariadbd && mariadb-admin ping --silent']):
                break
            time.sleep(1)
        print(sql("SELECT version();"))
        for kind, checkpoint in (("living",LIVE),("dead",DEAD),("empty","")):
            use = f"USE {kind};\n"
            sql(f"CREATE DATABASE {kind};\n" + use + ddl + "\n" + SEED + PROTECTED + checkpoint)
            before = sql(use + SNAP)
            sql(use + MOVE, "Select apply")
            sql(use + FORWARD)
            after = sql(use + SNAP)
            expected = before.replace("266.000000\t-179.000000\t-290.380005",
                                      "567.000000\t803.000000\t-670.000000", 1)
            if checkpoint:
                expected = "\n".join(
                    row.replace("266\t-179\t-290.28","567\t803\t-670").replace(
                        "266\t-179\t-290.38","567\t803\t-670") if row.startswith("4\t39\t") else row
                    for row in expected.split("\n"))
            assert before != after and expected == after, after
            sql(use + FORWARD, "Keeper home changed")
            assert after == sql(use + SNAP)
            sql(use + UNDO)
            assert before == sql(use + SNAP)
            print(kind, "apply, scoped readback, replay refusal, exact undo passed")
        for i, (change, message) in enumerate([
            ("UPDATE spawn2 SET x=12 WHERE id=16075;", "Keeper home changed"),
            ("UPDATE spawnentry SET chance=90;", "Unexpected Keeper spawn pool"),
            ("UPDATE zone_state_spawns SET x=42 WHERE id=4;", "Inspect unexpected"),
            (LIVE.replace("(4,39", "(5,39"), "Inspect unexpected"),
            ("CREATE TRIGGER injected BEFORE UPDATE ON zone_state_spawns FOR EACH ROW "
             "SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='injected failure';", "injected failure")
        ]):
            use = f"USE fault{i};\n"
            sql(f"CREATE DATABASE fault{i};\n" + use + ddl + "\n" + SEED + PROTECTED + LIVE + change)
            before = sql(use + SNAP)
            sql(use + FORWARD, message)
            assert before == sql(use + SNAP)
        print("5 drift, duplicate and mid-transaction fault controls passed")
    finally:
        subprocess.run(["docker","stop",name], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("schema", type=Path)
    run(parser.parse_args().schema.read_text(encoding="utf-8-sig"))
