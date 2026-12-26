"""Test generated Velious SQL against a disposable, offline MariaDB only.

Source reads use the LocalDev game configuration inside its container.
Only public content and empty table definitions enter the fixture.
"""
import json
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import velious_expeditions as v

EXPORT = """
import json, os, subprocess, sys
config = json.load(open('/srv/nightcap/eqemu_config.json'))['server']['database']
os.environ['MYSQL_PWD'] = config['password']
command = ['mariadb-dump', '--skip-comments', '--skip-lock-tables', '--skip-add-locks',
           '--skip-triggers', '--no-tablespaces', '--quick', '--skip-add-drop-table',
           '-h', config['host'], '-u', config['username'], config['db']]
tables, rows = json.loads(sys.argv[1])
subprocess.run(command+['--no-data']+tables, check=True)
for table, where in rows.items():
    subprocess.run(command+['--no-create-info', '--where='+where, table], check=True)
"""


def capture():
    spawns = ",".join(str(b["spawn"]) for d in v.DUNGEONS for b in d["bosses"])
    npcs = ",".join(str(b["npc"]) for d in v.DUNGEONS for b in d["bosses"])
    tables = list(v.TABLES) + ["zone", "character_tasks", "character_activities", "completed_tasks",
                               "zone_state_spawns", "player_titlesets", "nightcap_character_waypoints"]
    rows = {
        "npc_types": f"id IN (999233,999240,{npcs})",
        "titles": "id=398",
        "zone": "version=0 AND expansion=2",
        "spawn2": f"id IN ({spawns})",
        "spawnentry": f"npcID IN (999240,{npcs})",
        "spawngroup": "id=999240",
        "tasks": "id IN (9744,9745)",
        "task_activities": "taskid IN (9744,9745)",
        "nightcap_waypoints": "zone_id IN (113,760)",
    }
    return subprocess.check_output(["docker", "exec", "akk-stack-eqemu-server-1", "python3", "-c",
                                    EXPORT, json.dumps([tables, rows])])


def test():
    fixture = capture()
    # No shared network, files, ports or mounts. Delete only this freshly created ID.
    cid = subprocess.check_output(["docker", "run", "-d", "--network", "none", "--pull=never",
                                   "-e", "MARIADB_ALLOW_EMPTY_ROOT_PASSWORD=1",
                                   "-e", "MARIADB_DATABASE=fixture", "mariadb:10.11"], text=True).strip()
    cli = ["docker", "exec", "-i", cid, "mariadb", "-uroot", "-BN", "fixture"]

    def sql(query, expected_error=None):
        result = subprocess.run(cli, input=query if isinstance(query, bytes) else query.encode(),
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if expected_error:
            if not result.returncode or not any(
                line.startswith(b"ERROR 1644 (45000)") and expected_error.encode() in line
                for line in result.stderr.splitlines()
            ):
                raise RuntimeError("Expected refusal " + expected_error + ": " + result.stderr[-500:].decode())
        elif result.returncode:
            raise RuntimeError(result.stderr[-800:].decode())
        return result.stdout.decode().strip()

    try:
        for _ in range(90):
            if subprocess.check_output(["docker", "exec", cid, "cat", "/proc/1/comm"]).strip() == b"mariadbd":
                if subprocess.run(cli, input=b"SELECT 1", capture_output=True).returncode == 0:
                    break
            time.sleep(1)
        else:
            raise TimeoutError("Disposable MariaDB did not finish startup")
        sql(fixture)
        migration = v.MIGRATION.read_text(encoding="utf-8")
        if migration != v.compile_sql():
            raise ValueError("Stale SQL")
        before = sql("CHECKSUM TABLE " + ",".join(v.TABLES))
        original_npcs = sql("SELECT * FROM npc_types ORDER BY id")
        for zone, label in ((110, "iceclad"), (128, "Sleeper access")):
            sql(f"UPDATE zone SET bypass_expansion_check=1 WHERE zoneidnumber={zone}")
            sql(migration, "Recheck " + label)
            sql(f"UPDATE zone SET bypass_expansion_check=0 WHERE zoneidnumber={zone}")
        sql(migration.replace("s.id=20360", "s.id=0"), "Recheck High Shaman Drogik")
        sql(migration.replace("  COMMIT;", "  SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='late refusal';"),
            "late refusal")
        if sql("CHECKSUM TABLE " + ",".join(v.TABLES)) != before:
            raise ValueError("Refusal changed content")
        sql(migration)
        if sql("SELECT * FROM npc_types WHERE id NOT BETWEEN 997960 AND 997965 ORDER BY id") != original_npcs:
            raise ValueError("Pre-existing NPC definition changed")
        fields = sql("SELECT column_name FROM information_schema.columns WHERE table_schema=DATABASE() "
                     "AND table_name='npc_types' AND column_name NOT IN ('id','lastname')").splitlines()
        compare = " AND ".join(f"(a.{c} <=> b.{c})" for c in (chr(96) + k + chr(96) for k in fields))
        if sql(f"SELECT COUNT(*) FROM npc_types a JOIN npc_types b ON b.id=999233 "
               f"WHERE a.id BETWEEN 997960 AND 997965 AND {compare}") != "6":
            raise ValueError("Keeper clone mismatch")
        if sql("SELECT COUNT(*) FROM task_activities WHERE taskid BETWEEN 9766 AND 9777 "
               "AND goalmethod=2 AND step=0 AND goalcount=1") != "42":
            raise ValueError("Activity mismatch")
        after = sql("CHECKSUM TABLE " + ",".join(v.TABLES))
        sql(migration, "Occupied Velious keys")
        if sql("CHECKSUM TABLE " + ",".join(v.TABLES)) != after:
            raise ValueError("Replay changed content")
        print("Passed: read-only source fixture, mismatch, late rollback, guarded insert, clones and replay")
    finally:
        subprocess.run(["docker", "rm", "-fv", cid], check=True, stdout=subprocess.DEVNULL)


if __name__ == "__main__":
    test()
