"""Exercise the archaeology bundle against an isolated MariaDB copy of PEQ content."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import kunark_archaeologist as ka

LOCAL = "akk-stack-mariadb-1"
LOGIN = "--defaults-extra-file=/run/local-secrets/client.cnf"


def docker(*args, data=None, error=None):
    p = subprocess.run(["docker", *args], input=data, capture_output=True, timeout=150)
    if error:
        if not p.returncode or error.encode() not in p.stderr:
            raise AssertionError((error, p.stderr[-1000:]))
    elif p.returncode:
        raise RuntimeError(p.stderr.decode(errors="replace")[-1400:])
    return p.stdout


def snapshot(items, world, tables):
    # All source operations are read-only. Never extract character data.
    base = ["exec", LOCAL, "mariadb-dump", LOGIN, "--no-tablespaces", "--single-transaction",
            "--skip-lock-tables", "--skip-triggers", "--skip-add-drop-table", "--skip-comments"]
    dump = docker(*base, "--no-data", "peq", *tables, "player_titlesets", "spells_new")
    ids = lambda seq: "(" + ",".join(map(str, sorted(set(seq)))) + ")"
    loot = ids(s["loottable_id"] for drops in world["drops"].values() for s in drops if "loottable_id" in s)
    stock = ids(i["id"] for i in items.values() if "Name" not in i)
    anchors = ids(n["anchor"] for n in world["npcs"])
    templates = ids(n["template"] for n in world["npcs"])
    for table, predicate in {
        "spells_new": "id IN " + ids(r[k] for r in items.values()
            for k in ("clickeffect", "proceffect", "focuseffect") if k in r),
        "items": f"id IN {stock}",
        "spawn2": f"id IN {anchors}",
        "npc_types": f"id IN {templates} OR loottable_id IN {loot}",
        "loottable": f"id IN {loot}",
        "loottable_entries": f"loottable_id IN {loot}",
        "lootdrop_entries": f"item_id IN {stock}",
    }.items():
        dump += docker(*base, "--no-create-info", "--where=" + predicate, "peq", table)
    return dump


def test(bundle, manifest):
    _, items, world = ka.load()
    schema = snapshot(items, world, list(manifest["rows"]))
    image = docker("inspect", "-f", "{{.Image}}", LOCAL).decode().strip()
    container = "nightcap-archaeology-" + uuid.uuid4().hex[:12]
    docker("run", "--rm", "--network", "none", "--tmpfs", "/var/lib/mysql", "--name", container,
           "-e", "MARIADB_ALLOW_EMPTY_ROOT_PASSWORD=yes", "-e", "MARIADB_DATABASE=fixture",
           "-d", image)

    def sql(command, error=None):
        data = command.encode() if isinstance(command, str) else command
        return docker("exec", "-i", container, "mariadb", "-BN", "fixture", data=data, error=error).strip()

    def digest():
        h = hashlib.sha256()
        for table in manifest["rows"]:
            for line in sorted(sql("SELECT * FROM " + table).splitlines()):
                h.update(line + b"\n")
        return h.hexdigest()

    try:
        for _ in range(70):
            try:
                if sql("SELECT 1") == b"1":
                    break
            except RuntimeError:
                pass
            time.sleep(0.5)
        sql(schema)
        forward, verify, undo = [(bundle / (f + ".sql")).read_bytes() for f in ("forward", "verify", "rollback")]
        baseline = digest()
        sql("INSERT INTO titles(id,title_set) VALUES(995700,99)")
        sql(forward, "occupied titles")
        sql("DELETE FROM titles WHERE id=995700")
        assert digest() == baseline
        sql(forward.replace(b"INSERT INTO \x60titles\x60", b"SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='injected'; INSERT INTO \x60titles\x60", 1), "injected")
        assert digest() == baseline
        sql(forward)
        sql(verify)
        sql(forward, "wrong installation state")
        sql("UPDATE items SET price=price+1 WHERE id=910700")
        sql(undo, "drift items")
        sql("UPDATE items SET price=price-1 WHERE id=910700")
        sql(verify)
        for q in ka.load()[0]["quests"]:
            reward = items[q["steps"][-1]["give"]]["id"]
            for char in (1, 2, 1):
                row = f"({char},{q['id']},{reward})"
                count = sql("INSERT IGNORE INTO nightcap_archaeology(character_id,quest_id,reward_id) "
                            f"VALUES{row}; SELECT ROW_COUNT()")
                if count == b"1":
                    sql(f"UPDATE nightcap_archaeology SET granted_at=NOW() WHERE character_id={char} AND quest_id={q['id']}; "
                        f"INSERT IGNORE INTO nightcap_archaeology_firsts (quest_id,character_id) VALUES ({q['id']},{char})")
        assert sql("SELECT COUNT(*) FROM nightcap_archaeology WHERE granted_at IS NOT NULL") == b"20"
        assert sql("SELECT COUNT(*) FROM nightcap_archaeology_firsts WHERE character_id=1") == b"10"
        sql(undo, "history present")
        sql("DELETE FROM nightcap_archaeology_firsts; DELETE FROM nightcap_archaeology")
        sql(undo)
        assert digest() == baseline
        sql(forward)
        sql(verify)
        sql(undo)
        assert digest() == baseline
        print(json.dumps(dict(before_and_after=baseline, revision=manifest["revision"], rows=manifest["rows"],
                              checks="collision, transaction fault, install, verify, replay, drift, receipts, inverse twice")))
    finally:
        docker("stop", "-t", "12", container)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as parent:
        out = Path(parent) / "bundle"
        test(out, ka.build(out))
