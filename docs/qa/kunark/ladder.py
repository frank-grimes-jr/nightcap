"""Stock Kunark only. Generate one reversible, snapshot-guarded MariaDB update."""
import csv
import hashlib
import io
from pathlib import Path

ROOT = Path(__file__).parent
FIELDS = "hp mana healamt spelldmg attack mr fr cr pr dr".split()
JEWELS = {11584: "fr cr", 14709: "mr dr", 14714: "pr dr", 62234: "fr cr"}
ARMOR = {4: "mr", 128: "fr", 1536: "pr", 4096: "dr", 524288: "cr",
         131072: "mr fr cr", 262144: "pr dr"}


def snapshot():
    with (ROOT / "ladder-stock.csv").open() as f:
        return {int(r["id"]): {k: v if k == "name" else int(v) for k, v in r.items()}
                for r in csv.DictReader(f)}


def candidate(stock):
    with (ROOT / "progression.csv").open() as f:
        allowed = {int(r["id"]) for r in csv.DictReader(f) if r["group"] == "class"}
    if len(allowed) != 77 or set(stock) != {i + t * 200000 for i in allowed | JEWELS.keys() for t in range(4)}:
        raise ValueError("Unexpected stock families")
    result = {}
    for i, row in stock.items():
        tier, base = divmod(i, 200000)
        out = result[i] = row.copy()
        if base in JEWELS:
            saves = JEWELS[base]
        else:
            saves = ARMOR[row["slots"]]
            if tier < 2:
                # Close half the remaining gap on vital stats, retain the higher tiers.
                above = stock[i + 200000]
                for field in FIELDS[:5]:
                    gap = above[field] - row[field]
                    if gap > 0:
                        add = max(5, (gap // 10) * 5)
                        if field in ("attack", "healamt", "spelldmg"):
                            add = 5
                        out[field] += min(gap, add)
        for field in saves.split():
            out[field] = max(row[field], 5 * (tier + 1))
    for i, row in result.items():
        if i >= 200000 and any(row[k] < result[i - 200000][k] for k in FIELDS):
            raise ValueError(f"Tier regression at {i}")
    return result


def fresh_snapshot():
    data = (ROOT / "ladder-classic.csv").read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != "d6a802e784b57d0eab7666ac408a213fffb7cf5049d533bd5fe95287f312282d":
        raise ValueError("Unreviewed Classic preimage")
    live = {int(r["id"]): {k: v if k == "name" else int(v) for k, v in r.items()}
            for r in csv.DictReader(io.StringIO(data.decode()))}
    stock = snapshot()
    if live.keys() != stock.keys():
        raise ValueError("Different item families")
    for i, row in stock.items():
        for field, value in row.items():
            if value == live[i][field]:
                continue
            if i < 200000 or field not in FIELDS[:5] or live[i][field] > value:
                raise ValueError(f"Unexpected Classic drift at {i}/{field}")
    return live


def sql(reverse=False, *, fresh_classic=False):
    before = snapshot()
    after = candidate(before)
    if fresh_classic:
        before = fresh_snapshot()
    if reverse:
        before, after = after, before
    keys = ["classes", "slots"] + FIELDS
    values = []
    for i, r in before.items():
        if r == after[i]:
            continue
        numbers = [r[k] for k in keys] + [after[i][k] for k in FIELDS]
        values.append(f"({i},0x{r['name'].encode().hex()}," + ",".join(map(str, numbers)) + ")")
    columns = ",".join(k + " INT" for k in keys + ["new_" + k for k in FIELDS])
    guard = " AND ".join("i." + k + "=s." + k for k in keys)
    changes = ",".join("i." + k + "=s.new_" + k for k in FIELDS)
    return f"""
CREATE TEMPORARY TABLE ladder12(id INT PRIMARY KEY,name VARBINARY(255),{columns});
INSERT INTO ladder12 VALUES {','.join(values)};
START TRANSACTION;
SELECT COUNT(*) INTO @ok FROM items i JOIN ladder12 s USING(id)
 WHERE BINARY i.name=s.name AND {guard} AND i.itemclass=0
 AND @kunark_qa_host=@@hostname AND NOT EXISTS(SELECT 1 FROM character_data)
 AND EXISTS(SELECT 1 FROM rule_values WHERE ruleset_id=1
            AND rule_name='Expansion:CurrentExpansion' AND rule_value='1') FOR UPDATE;
UPDATE items i JOIN ladder12 s USING(id) SET {changes}
 WHERE @ok={len(values)} AND BINARY i.name=s.name AND {guard};
SELECT @ok,ROW_COUNT();
COMMIT;
DROP TEMPORARY TABLE ladder12;
"""


def prioritize(ids, chain, needs):
    """Stable dependency-first ordering within the existing candidate list."""
    allowed = set(ids)
    previous = {n: i for i, n in chain.items() if n in allowed and i in allowed}
    out, visiting, done = [], set(), set()

    def visit(i):
        if i in done or i not in allowed:
            return
        if i in visiting:
            raise ValueError("AA prerequisite cycle")
        visiting.add(i)
        if i in previous:
            visit(previous[i])
        for first, points in needs.get(i, ()):
            rank = first
            for _ in range(points):
                visit(rank)
                rank = chain.get(rank, 0)
                if rank <= 0:
                    break
        visiting.remove(i)
        done.add(i)
        out.append(i)

    for i in ids:
        visit(i)
    return out
