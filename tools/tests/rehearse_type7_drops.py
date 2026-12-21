"""Rehearse against only a 16-item Classic export in a fresh, networkless MariaDB."""
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from type7_drops import catalog, items, migration


def run(dump):
    data = catalog()
    sql = migration(data)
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
        execute("CREATE TABLE lootdrop_entries(item_id INT PRIMARY KEY); INSERT INTO lootdrop_entries VALUES(186400)")
        execute(sql, "Conflicting loot")
        execute("DELETE FROM lootdrop_entries; INSERT INTO items (id,Name) VALUES(386433,'occupied')")
        execute(sql, "Occupied or incomplete")
        execute("DELETE FROM items WHERE id=386433; INSERT INTO items (id,Name) VALUES(555,'Dewcut Quartz of Insight')")
        execute(sql, "Conflicting loot")
        execute("DELETE FROM items WHERE id=555")
        controls = "SELECT * FROM items WHERE id>=963200 ORDER BY id"
        before = execute(controls)
        execute(sql.replace("IF @matches<>192", "IF @matches<>193"), "afterimage drift")
        assert execute("SELECT COUNT(*) FROM items") == "16"
        rows = sorted(items(data), key=lambda row: row["id"])
        fields = list(rows[0])
        check = "SELECT " + ",".join(fields) + " FROM items WHERE id<963200 ORDER BY id"
        expected = "\n".join("\t".join(str(r[key]) for key in fields) for r in rows)
        for _ in range(2):
            execute(sql)
            assert execute(check) == expected
            assert execute(controls) == before
        execute("UPDATE items SET proceffect=7 WHERE id=786447")
        execute(sql, "afterimage drift")
        assert execute("SELECT proceffect FROM items WHERE id=786447") == "7"
        execute("DELETE FROM items WHERE id=186400")
        execute(sql, "Occupied or incomplete")
        assert execute("SELECT COUNT(*) FROM items") == "207"
        print(execute("SELECT VERSION()"), "192 exact rows, 16 controls, replay, conflict, drift, partial and rollback passed")
    finally:
        subprocess.run(["docker", "stop", container], check=True, stdout=subprocess.DEVNULL)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions")
    run(Path(sys.argv[1]))
