"""Rehearse against only a 16-item Classic export in a fresh, networkless MariaDB."""
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from raid_trophies import STATS, migration, upgraded


def run(dump):
    sql = migration()
    gear = (ROOT / "server-mods/sql/2026-12-13-kunark-qa-gear.sql").read_text()
    # Use the original Kunark template and copy loop without the world/loot writes.
    seed = ("DELIMITER //\nBEGIN NOT ATOMIC\n CREATE TEMPORARY TABLE trophies" +
            gear.split("CREATE TEMPORARY TABLE trophies", 1)[1].split(" IF EXISTS", 1)[0] +
            " CREATE TEMPORARY TABLE model" +
            gear.split("CREATE TEMPORARY TABLE model", 1)[1].split("   INSERT INTO lootdrop(", 1)[0] +
            " END FOR;\nEND//\nDELIMITER ;\n")
    container = subprocess.check_output([
        "docker", "run", "--rm", "--detach", "--network=none", "--tmpfs", "/var/lib/mysql",
        "-e", "MARIADB_ALLOW_EMPTY_ROOT_PASSWORD=1", "-e", "MARIADB_DATABASE=rehearsal",
        "mariadb:10.11", "--skip-networking"], text=True).strip()

    def execute(query, failure=None):
        reply = subprocess.run(["docker", "exec", "-i", container, "mariadb", "-uroot", "-BN", "rehearsal"],
                               input=query, text=True, capture_output=True, encoding="utf-8")
        if failure:
            if not reply.returncode or failure not in reply.stderr:
                raise RuntimeError("Expected rejection " + failure + " " + reply.stderr[-500:])
        elif reply.returncode:
            raise RuntimeError(reply.stderr[-900:])
        return reply.stdout.strip()

    try:
        for _ in range(90):
            try:
                if execute("SELECT COUNT(*) FROM mysql.user") and execute("SELECT 1") == "1":
                    break
            except RuntimeError:
                pass
            time.sleep(1)
        execute(dump.read_text(encoding="utf-8-sig"))
        assert execute("SELECT COUNT(*) FROM items") == "16"
        execute(sql, "Missing trophy")
        execute(seed)
        execute("INSERT INTO items (id,Name) VALUES (963216,'gap'),(963232,'collision')")
        execute(sql, "occupied tier")
        execute("DELETE FROM items WHERE id=963232; UPDATE items SET proceffect=7 WHERE id=963220")
        execute(sql, "baseline drift")
        assert execute("SELECT COUNT(*) FROM items") == "26"
        execute("UPDATE items SET proceffect=(SELECT proceffect FROM items WHERE id=963203) WHERE id=963220")
        # Reject faults after both writes, with all original stats and the gap intact.
        signature = execute("SELECT GROUP_CONCAT(CONCAT(id,'/',hp) ORDER BY id) FROM items")
        fault = sql.replace("IF @matches<>100", "IF @matches<>101")
        execute(fault, "afterimage drift")
        assert execute("SELECT GROUP_CONCAT(CONCAT(id,'/',hp) ORDER BY id) FROM items") == signature
        execute(sql)
        fields = ["id", "Name", "loregroup", "reqlevel", "reclevel", "augtype", "slots", *sorted(STATS)]
        check = "SELECT " + ",".join(fields) + " FROM items WHERE id<>963216 ORDER BY id"
        expected = "\n".join("\t".join(str(r[key]) for key in fields)
                             for r in sorted(upgraded(), key=lambda r: r["id"]))
        assert execute(check) == expected
        execute(sql)
        assert execute(check) == expected
        execute("UPDATE items SET hp=1 WHERE id=963324")
        execute(sql, "afterimage drift")
        assert execute("SELECT hp FROM items WHERE id=963324") == "1"
        assert execute("SELECT Name FROM items WHERE id=963216") == "gap"
        print(execute("SELECT VERSION()"), "100 matched, replay, gap, missing, collision, proc drift, late rollback and tier drift passed")
    finally:
        subprocess.run(["docker", "stop", container], check=True, stdout=subprocess.DEVNULL)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions")
    run(Path(sys.argv[1]))
