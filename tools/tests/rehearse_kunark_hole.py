"""Rehearse on disposable MariaDB only. Supply DDL and Hole content-only fixtures."""
import argparse
import subprocess
import time
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SQL = ROOT / "server-mods/sql"
MOVE = (SQL / "2026-12-18-fiery-defender.sql").read_text()
PROFILES = (SQL / "2026-12-18-kunark-hole.sql").read_text()
APPLY = "SET @hole_action='apply';\n" + PROFILES
UNDO = "SET @hole_action='undo';\n" + PROFILES


def run(folder):
    name = "hole-sql-" + uuid.uuid4().hex[:12]
    subprocess.run(["docker", "run", "--rm", "-d", "--network", "none", "--name", name,
                    "--tmpfs", "/var/lib/mysql:rw,size=512m", "-e", "MARIADB_ALLOW_EMPTY_ROOT_PASSWORD=1",
                    "mariadb:10.11", "--skip-networking"], check=True)

    def sql(statement, error=None):
        result = subprocess.run(["docker", "exec", "-i", name, "mariadb", "-BN", "--raw"],
                                input=statement.encode(), capture_output=True)
        if error:
            assert result.returncode and error.encode() in result.stderr, result.stderr[-800:]
        else:
            assert result.returncode == 0, result.stderr[-800:]
        return result.stdout

    try:
        for _ in range(60):
            if not subprocess.call(["docker", "exec", name, "sh", "-c",
                    'test "$(cat /proc/1/comm)" = mariadbd && mariadb-admin ping --silent']):
                break
            time.sleep(1)
        tables = ["npc_types", "spawn2", "spawngroup", "spawnentry"]
        use = "USE rehearsal;\n"
        sql("CREATE DATABASE rehearsal;\n" + use + "\n".join(
            (folder / (table + ".sql")).read_text(encoding="utf-8-sig") for table in ["schema", *tables]))
        snapshot = use + "\n".join("SELECT * FROM " + t + " ORDER BY 1,2;" for t in
                                    tables + ["zone_state_spawns", "respawn_times", "spawn2_disabled"])
        before = sql(snapshot)
        sql(use + PROFILES, "Select apply")
        sql(use + APPLY, "Check Keeper")
        sql(use + "SET @keeper_action='apply';\n" + MOVE)
        fixed = sql(snapshot)
        sql(use + "INSERT INTO spawngroup(id,name) VALUES(9320001,'occupied');\n" + APPLY, "ID conflict")
        sql(use + "DELETE FROM spawngroup WHERE id=9320001;")
        assert sql(snapshot) == fixed
        sql(use + APPLY)
        applied = sql(snapshot)
        assert applied != fixed
        print(sql(use + "SELECT id,name,level,class,race,bodytype,hp,loottable_id,npc_spells_id "
                  "FROM npc_types WHERE id BETWEEN 39200 AND 39205 ORDER BY id;").decode())
        sql(use + APPLY, "replay")
        assert applied == sql(snapshot)
        sql(use + "UPDATE npc_types SET hp=1 WHERE id=39201;\n" + UNDO, "changed profiles")
        sql(use + "UPDATE npc_types SET hp=6474 WHERE id=39201;")
        sql(use + "INSERT INTO zone_state_spawns(zone_id,instance_id,npc_id,spawn2_id,spawngroup_id,x,y,z,heading,respawn_time,variance,enabled) "
            "VALUES(39,0,39200,15882,9320023,273,-17,-355,387,640,0,1);\n" + UNDO, "saved public population")
        sql(use + "DELETE FROM zone_state_spawns WHERE spawn2_id=15882;")
        assert applied == sql(snapshot)
        sql(use + UNDO)
        assert fixed == sql(snapshot)
        sql(use + "SET @keeper_action='undo';\n" + MOVE)
        assert before == sql(snapshot)
        print("Guarded apply, collision, replay, drift, saved-state block and full data rollback passed")
    finally:
        subprocess.run(["docker", "stop", name], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture_dir", type=Path)
    run(parser.parse_args().fixture_dir)
