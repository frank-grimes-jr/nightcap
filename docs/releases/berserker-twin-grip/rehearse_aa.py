"""Check the AA SQL against synthetic ownership in a private disposable database."""
import argparse
import importlib.util
import json
from pathlib import Path
import re
import time

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("thj_rehearsal", HERE.parent / "thj-aa-completion/rehearse_pool.py")
thj = importlib.util.module_from_spec(spec)
spec.loader.exec_module(thj)
from berserker_twin_grip_aa import ABILITY, RANK_ROW, FAMILY, RANK, install_sql
from wpm_migration import equal_group


def rehearse(container, schema_file):
    def sql(command, check=True):
        return thj.docker("exec", "-i", container, "mariadb", "-uroot", "--batch", "--skip-column-names",
                          data="USE probe;\n" + command, check=check)

    for _ in range(60):
        if thj.docker("exec", container, "cat", "/proc/1/comm").stdout.strip() in ("mariadbd", "mysqld"):
            if thj.docker("exec", container, "mariadb", "-uroot", "-NBe", "SELECT 1", check=False).returncode == 0:
                break
        time.sleep(1)
    else:
        raise RuntimeError("Disposable database failed to start")

    thj.docker("exec", container, "mariadb", "-uroot", "-e", "CREATE DATABASE probe")
    source = schema_file.read_text(encoding="utf8")
    _, _, previous, _ = thj.pool.build()
    ddl = []
    for table in thj.pool.KEYS:
        match = re.search(r"CREATE TABLE `" + table + r"` \(.*?\) ENGINE=\w+[^;]*;", source, re.S)
        ddl.append(re.sub(r"\bENGINE=\w+", "ENGINE=InnoDB", match.group()))
    ddl.extend(["ALTER TABLE aa_ability ADD COLUMN auto_grant_enabled TINYINT NOT NULL DEFAULT 0;",
                "CREATE TABLE character_alternate_abilities(id INT,aa_id INT,aa_value INT,charges INT,PRIMARY KEY(id,aa_id)) ENGINE=InnoDB;",
                "INSERT INTO character_alternate_abilities VALUES (1,113,1,0);"])
    for table in thj.pool.KEYS:
        ddl.extend(thj.seed(table, previous[table]))
    sql("\n".join(ddl))
    baseline = sql("CHECKSUM TABLE " + ",".join(thj.pool.KEYS)).stdout

    def refuses(fragment):
        result = sql(install_sql(), check=False)
        assert result.returncode and fragment in result.stderr, result.stderr

    sql(f"INSERT INTO character_alternate_abilities VALUES (1,{RANK},1,0)")
    refuses("orphaned ownership")
    sql(f"DELETE FROM character_alternate_abilities WHERE aa_id={RANK}")
    sql(f"INSERT INTO aa_rank_prereqs (rank_id,aa_id,points) VALUES ({RANK},26,1)")
    refuses("preimage drift")
    assert sql(f"SELECT COUNT(*) FROM aa_ability WHERE id={FAMILY}").stdout.strip() == "0"
    sql(f"DELETE FROM aa_rank_prereqs WHERE rank_id={RANK}")
    sql(f"UPDATE aa_ranks SET next_id={RANK} WHERE id=113")
    refuses("identifiers already referenced")
    rank = next(r for r in previous["aa_ranks"] if r["id"] == 113)
    sql(f"UPDATE aa_ranks SET next_id={rank['next_id']} WHERE id=113")
    sql(install_sql())
    sql(f"INSERT INTO character_alternate_abilities VALUES (1,{RANK},1,0)")
    sql(install_sql())
    saved_ownership = sql("SELECT * FROM character_alternate_abilities ORDER BY id,aa_id").stdout
    assert sql(f"SELECT level_req,cost FROM aa_ranks WHERE id={RANK}").stdout.strip() == "1\t9"
    sql(f"UPDATE aa_ranks SET level_req=50 WHERE id={RANK}")
    sql(f"INSERT INTO aa_rank_prereqs (rank_id,aa_id,points) VALUES ({RANK},26,1)")
    refuses("preimage drift")
    assert sql(f"SELECT level_req FROM aa_ranks WHERE id={RANK}").stdout.strip() == "50"
    sql(f"DELETE FROM aa_rank_prereqs WHERE rank_id={RANK}")
    sql(f"UPDATE aa_ranks SET cost=10 WHERE id={RANK}")
    refuses("preimage drift")
    assert sql(f"SELECT level_req,cost FROM aa_ranks WHERE id={RANK}").stdout.strip() == "50\t10"
    sql(f"UPDATE aa_ranks SET cost=9 WHERE id={RANK}")
    sql(install_sql())
    sql(install_sql())
    assert sql("SELECT * FROM character_alternate_abilities ORDER BY id,aa_id").stdout == saved_ownership
    for table, row in (("aa_ability", ABILITY), ("aa_ranks", RANK_ROW)):
        assert sql("SELECT " + equal_group(table, {"id": row["id"]}, [row])).stdout.strip() == "1"
    sql(f"UPDATE aa_ranks SET cost=10 WHERE id={RANK}")
    refuses("preimage drift")
    assert sql("SELECT aa_id FROM character_alternate_abilities ORDER BY aa_id").stdout.splitlines() == ["113", str(RANK)]
    sql(f"DELETE FROM aa_ability WHERE id={FAMILY}; DELETE FROM aa_ranks WHERE id={RANK};")
    assert sql("CHECKSUM TABLE " + ",".join(thj.pool.KEYS)).stdout == baseline
    return {"status": "passed", "image": thj.IMAGE, "engine": sql("SELECT VERSION()").stdout.strip(),
            "covered": ["full predecessor catalog", "orphaned ownership", "foreign chain",
                        "late child drift with atomic rollback", "installation", "replay after ownership",
                        "owned level-50 to level-1 upgrade and replay", "atomic rollback of level change",
                        "price drift refusal on old and new ranks", "unrelated tables and synthetic ownership preserved"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("schema", type=Path, help="EQEmu utils/sql/peq_aa_tables_post_rework.sql")
    args = parser.parse_args()
    cid = thj.docker("run", "-d", "--rm", "--pull=never", "--network=none", "--tmpfs",
                     "/var/lib/mysql:rw,size=768m", "-e", "MYSQL_ALLOW_EMPTY_PASSWORD=yes", thj.IMAGE).stdout.strip()
    if not re.fullmatch("[a-f0-9]{64}", cid):
        raise RuntimeError("Expected a fresh disposable container")
    try:
        result = rehearse(cid, args.schema)
    finally:
        thj.docker("stop", "--time=15", cid)
    print(json.dumps(result, indent=2))
