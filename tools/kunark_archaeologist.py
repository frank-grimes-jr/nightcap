"""Build Nightcap's Kunark archaeology content bundle without a DB connection."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "config/kunark-archaeologist"
PLUGIN = ROOT / "server-mods/plugins/kunark_archaeologist.pl"
ALIASES = {"Firefly Candle": "Fierfly Candle", "Dark Invocation": "The Dark Invocation"}
TITLE = "Kunark Archaeologist"
SITES = ("Taluran Dithgar Kaelana Levaios Vitratul Kuughrak Ayslare Tezrisz Rthsirez Zreksan "
         "Drethall Tikesh Nureya Dajrool Seshkar Auraline Nastiria Sarviksa Shandral Iryal").split()
NPC_IDS = {name: 995700 + i for i, name in enumerate(SITES)}
FIRIONA = [[248, 10], [326, 7], [312, 7], [441, -1], [313, -1]]
FACTIONS = {
    "Taluran": FIRIONA, "Dithgar": FIRIONA, "Kaelana": FIRIONA, "Levaios": FIRIONA,
    "Vitratul": [[318, 10]], "Nureya": [[318, 5]], "Kuughrak": [[318, 10]],
    "Ayslare": [[318, 5]], "Shandral": [[318, 10]], "Seshkar": [[318, 5]],
    "Zreksan": [[444, 5], [441, 1]], "Rthsirez": [[445, 5], [441, 1]],
    "Tezrisz": [[440, 5], [441, 1]], "Sarviksa": [[445, 5], [441, 1]],
}

WRAPPER = """# Generated from the Kunark Archaeologist catalogue. Native buckets own returns.
sub EVENT_SAY {
    plugin::archaeologist_say($client, $npc, $zonesn, $instanceid, $text);
}
sub EVENT_ITEM {
    plugin::archaeologist_handin($client, $npc, $zonesn, $instanceid,
        ($platinum || $gold || $silver || $copper), [$item1_inst, $item2_inst, $item3_inst, $item4_inst]);
}
1;
"""


def require(ok, message):
    if not ok:
        raise ValueError(message)


def load():
    return tuple(json.loads((DATA / (key + ".json")).read_bytes()) for key in ("quests", "items", "world"))


def validate(book, items, world):
    quests = book["quests"]
    require({q["id"] for q in quests} == set(range(8459, 8470)) - {8466} and len(quests) == 10, "quest ids")
    ids = [row["id"] for row in items.values()]
    require(len(ids) == len(set(ids)) and all(0 < n <= 1048575 for n in ids), "item ids")
    for name, row in items.items():
        if "Name" in row:
            require(row["Name"] == name and 910700 <= row["id"] < 910850, name)
        else:
            require(row["id"] < 200000 and len(row) == 1, name)
    npcs = {n["id"]: n for n in world["npcs"]}
    require(len(npcs) == len(world["npcs"]) and all(995700 <= i < 995850 for i in npcs), "npc ids")
    for key, i in NPC_IDS.items():
        require(npcs[i]["name"].startswith(key) and npcs[i]["role"] == "quest", key)
    drops = set(world["drops"])
    require(all(sources for sources in world["drops"].values()), "empty source")
    require(all(0 < s["chance"] <= 100 for sources in world["drops"].values() for s in sources), "chance")
    require(len(book["recipes"]) == 5, "recipes")
    outputs = set()
    for r in book["recipes"]:
        require(items[r["container"]]["bagslots"] == len(r["take"]), r["container"])
        require(set(r["take"]) <= drops, r["give"])
        outputs.add(r["give"])
    needed = set()
    rewards = set()
    for q in quests:
        available = set(drops)
        if q.get("offer"):
            available.add(q["offer"])
        for s in q["steps"]:
            require(s["npc"] in NPC_IDS and 1 <= len(s["take"]) <= 4, s)
            require(set(s["take"]) <= available, (q["name"], set(s["take"]) - available))
            needed.update(s["take"])
            available.add(s["give"])
            for r in book["recipes"]:
                if r["container"] == s["give"]:
                    needed.add(s["give"])
                    needed.update(r["take"])
                    available.add(r["give"])
        final = q["steps"][-1]
        require(q["start"] == final["npc"], q["name"])
        rewards.add(final["give"])
    require(len(rewards) == 10 and not (drops & rewards), "final rewards")
    require(needed | rewards == items.keys(), "item coverage")
    require(drops == needed - outputs - {s["give"] for q in quests for s in q["steps"]}
            - {q.get("offer") for q in quests}, "unreachable or extra loot")


def scripts(book, items, world):
    npcs = {n["id"]: n for n in world["npcs"]}
    sites = {i: dict(zone=npcs[i]["zone"], steps=[], routes=[]) for i in NPC_IDS.values()}
    display = lambda name: ALIASES.get(name, name)

    def item(name):
        return dict(id=items[name]["id"], name=display(name))

    def describe(s):
        person = npcs[NPC_IDS[s["npc"]]]
        label = person["name"].replace("_", " ").replace("Auralines Echo", "Auraline's Echo")
        pieces = ", ".join(display(n) for n in s["take"])
        lines = [f"{label} needs {pieces}.", s["hint"]]
        for r in book["recipes"]:
            if r["give"] in s["take"]:
                parts = ", ".join(display(n) for n in r["take"])
                lines.insert(0, f"Use Experiment in {r['container']} with {parts} to make {r['give']}.")
        return lines

    exchanges = {}
    for q in book["quests"]:
        chain = q["steps"]
        for person in sorted({q["start"]} | {s["npc"] for s in chain}):
            site = sites[NPC_IDS[person]]
            lines = []
            for i, s in enumerate(chain):
                if s["npc"] == person or (i == 0 and person == q["start"]):
                    lines.extend(describe(s))
            site["routes"].append(dict(id=q["id"], name=q["name"], intro=q["intro"], directions=lines))
            if person == q["start"] and q.get("offer"):
                site["offer"] = dict(item(q["offer"]), quest_id=q["id"])
        for index, s in enumerate(chain):
            npc = NPC_IDS[s["npc"]]
            take = sorted(items[name]["id"] for name in s["take"])
            key = (npc, tuple(take))
            final = index == len(chain) - 1
            directions = ([f"{q['name']} is complete. You receive {s['give']}."] if final
                          else describe(chain[index + 1]))
            if key in exchanges:
                shared = exchanges[key]
                require(not final and not shared["final"] and shared["give"] == item(s["give"]), key)
                shared["next"].extend(directions)
                continue
            step = dict(take=take, give=item(s["give"]), name=q["name"], final=q["id"] if final else 0,
                        faction=FACTIONS.get(s["npc"], []), next=directions)
            sites[npc]["steps"].append(step)
            exchanges[key] = step
    return sites


def sqlval(value):
    if isinstance(value, (int, float)):
        return str(value)
    require(isinstance(value, str) and "\\" not in value and "\n" not in value, value)
    return "'" + value.replace("'", "''") + "'"


def col(name):
    require(re.fullmatch(r"[a-zA-Z_][a-zA-Z_0-9]*", name), name)
    return chr(96) + name + chr(96)


def insert(table, row):
    return "INSERT INTO {} ({}) VALUES ({});".format(
        col(table), ",".join(map(col, row)), ",".join(map(sqlval, row.values())))


def guard(problem, reason):
    return f"IF {problem} THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT={sqlval('Archaeology: ' + reason)}; END IF;"


def npc_insert(n, loot):
    # Inherit zone-appropriate combat and appearance only. No merchant, tasks,
    # multiquest, global loot, grid, quest flags or spells on service NPCs.
    attrs = "level race gender texture helmtexture size face bodytype hp mana runspeed".split()
    if n["role"] == "enemy":
        attrs += ("class hp_regen_rate mana_regen_rate mindmg maxdmg attack_count npc_spells_id "
                  "npc_spells_effects_id npc_faction_id aggroradius assistradius MR CR DR FR PR "
                  "AC attack_speed attack_delay STR STA DEX AGI _INT WIS CHA ATK Accuracy Avoidance "
                  "slow_mitigation spellscale healscale underwater").split()
    row = dict(id=n["id"], name=n["name"], loottable_id=loot, skip_global_loot=1)
    if n["role"] == "quest":
        row.update({"class": 1, "npc_faction_id": 0, "special_abilities": "19,1^20,1^24,1^35,1",
                    "npc_aggro": 0, "aggroradius": 0, "assistradius": 0, "findable": 1,
                    "exp_mod": 0, "isquest": 1, "bodytype": 1})
    overrides = n.get("fields", {})
    require(not set(overrides) & {"id", "name", "loottable_id", "merchant_id", "multiquest_enabled"}, n["name"])
    if n["role"] == "quest":
        require(not ({"special_abilities", "npc_faction_id", "exp_mod"} & overrides.keys()), n["name"])
    row.update(overrides)
    copy = [col(a) for a in attrs if a not in row]
    columns = ",".join([*map(col, row), *copy])
    values = ",".join([*map(sqlval, row.values()), *copy])
    return f"INSERT INTO npc_types ({columns}) SELECT {values} FROM npc_types WHERE id={int(n['template'])};"


SCHEMA = """CREATE TABLE IF NOT EXISTS nightcap_archaeology (
    character_id INT UNSIGNED NOT NULL,
    quest_id SMALLINT UNSIGNED NOT NULL,
    reward_id INT UNSIGNED NOT NULL,
    reserved_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    granted_at TIMESTAMP NULL DEFAULT NULL,
    PRIMARY KEY(character_id, quest_id)
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS nightcap_archaeology_firsts (
    quest_id SMALLINT UNSIGNED NOT NULL PRIMARY KEY,
    character_id INT UNSIGNED NOT NULL,
    won_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS nightcap_archaeology_manifest (
    relation_name VARCHAR(48) PRIMARY KEY,
    revision CHAR(64) NOT NULL,
    digest CHAR(64) NOT NULL
) ENGINE=InnoDB;
"""

def plan(book, items, world):
    sql, checks = [], []
    scopes = {}

    def owns(table, scope, count):
        scopes[table] = (scope, count)

    def bounded(column):
        return column + " BETWEEN 995700 AND 995849"

    def present(table, where, message):
        checks.append(guard(f"NOT EXISTS(SELECT 1 FROM {table} WHERE {where})", message))

    new = 0
    for name, row in items.items():
        if "Name" not in row:
            present("items", f"id={row['id']} AND Name={sqlval(ALIASES.get(name, name))} AND stackable=0",
                    f"stock item {row['id']}")
            continue
        for effect in ("proceffect", "clickeffect", "focuseffect"):
            if row.get(effect, 0) > 0:
                present("spells_new", f"id={row[effect]}", f"{effect} on {name}")
        base = dict(norent=1, nodrop=0, classes=65535, races=65535, stackable=0, stacksize=1,
                    slots=0, magic=1, lore=name, price=0, clickeffect=-1, proceffect=-1, worneffect=-1,
                    focuseffect=-1, scrolleffect=-1, bardeffect=-1)
        sql.append(insert("items", base | row))
        new += 1
    owns("items", "id BETWEEN 910700 AND 910849", new)
    sql.append(insert("titles", dict(id=995700, suffix=TITLE, title_set=112)))
    owns("titles", "id=995700 OR title_set=112 OR suffix='Kunark Archaeologist'", 1)

    parts = 0
    for rid, r in enumerate(book["recipes"], 995700):
        sql.append(insert("tradeskill_recipe", dict(
            id=rid, name=r["give"], tradeskill=75, nofail=1, replace_container=1, must_learn=48,
            quest=0, enabled=1, min_expansion=1, notes=TITLE)))
        rows = [(r["container"], 0, 0, 1), (r["give"], 0, 1, 0)]
        rows.extend((item, qty, 0, 0) for item, qty in Counter(r["take"]).items())
        for key, qty, output, container in rows:
            sql.append(insert("tradeskill_recipe_entries", dict(
                recipe_id=rid, item_id=items[key]["id"], componentcount=qty,
                successcount=output, iscontainer=container)))
            parts += 1
    owns("tradeskill_recipe", bounded("id"), len(book["recipes"]))
    owns("tradeskill_recipe_entries", bounded("recipe_id"), parts)

    npcs = world["npcs"]
    loot = {n["id"] for n in npcs if n["role"] == "enemy"}
    for n in npcs:
        nid = n["id"]
        label = "KA_" + str(nid) + "_" + n["name"]
        present("spawn2", f"id={int(n['anchor'])} AND zone={sqlval(n['zone'])}", f"spawn anchor {nid}")
        present("npc_types", f"id={int(n['template'])} AND hp>0", f"template {nid}")
        if nid in loot:
            sql.append(insert("loottable", dict(id=nid, name=label, min_expansion=1)))
        sql.append(npc_insert(n, nid if nid in loot else 0))
        sql.append(insert("spawngroup", dict(id=nid, name=label)))
        sql.append(insert("spawnentry", dict(spawngroupID=nid, npcID=nid, chance=100)))
        pos = {key: n[key] for key in ("zone", "x", "y", "z", "heading", "respawntime")}
        sql.append(insert("spawn2", dict(id=nid, spawngroupID=nid, min_expansion=1, **pos)))
    owns("loottable", bounded("id"), len(loot))
    owns("npc_types", bounded("id") + " OR " + bounded("loottable_id"), len(npcs))
    owns("spawngroup", bounded("id"), len(npcs))
    owns("spawnentry", bounded("spawngroupID") + " OR " + bounded("npcID"), len(npcs))
    owns("spawn2", bounded("id") + " OR " + bounded("spawngroupID"), len(npcs))

    pairs, owners = set(), {}
    for name, sources in world["drops"].items():
        item_id = items[name]["id"]
        for s in sources:
            npc = s["npc"]
            if npc in loot:
                table = npc
            else:
                table = s["loottable_id"]
                expected = sorted(set(s["owners"]))
                require(npc in expected and table > 0, name)
                require(owners.setdefault(table, expected) == expected, table)
            if s.get("existing"):
                present("loottable_entries t JOIN lootdrop_entries d USING (lootdrop_id)",
                        f"t.loottable_id={table} AND d.item_id={item_id} AND d.chance>0 AND t.probability>0",
                        f"missing stock source {table}/{item_id}")
                continue
            require((table, item_id) not in pairs, (table, item_id))
            did = 995700 + len(pairs)
            require(did <= 995849, "loot range")
            pairs.add((table, item_id))
            sql.append(insert("lootdrop", dict(id=did, name=f"KA_{did}_{name}", min_expansion=1)))
            sql.append(insert("lootdrop_entries", dict(lootdrop_id=did, item_id=item_id,
                                                       chance=s["chance"], item_charges=1, equip_item=0)))
            sql.append(insert("loottable_entries", dict(loottable_id=table, lootdrop_id=did,
                                                       probability=100, droplimit=0, mindrop=0)))
    for table, ids in owners.items():
        checks.append(guard(f"NOT ((SELECT GROUP_CONCAT(id ORDER BY id) FROM npc_types WHERE loottable_id={table}) "
                            f"<=> '{','.join(map(str, ids))}')", f"loot owners {table}"))
    owns("lootdrop", bounded("id"), len(pairs))
    owns("lootdrop_entries", bounded("lootdrop_id"), len(pairs))
    owns("loottable_entries", bounded("lootdrop_id") + " OR " + bounded("loottable_id"), len(pairs))
    return scopes, checks, sql


def fingerprint(table, scope):
    # Include every column, even defaults and copied combat stats. JSON_ARRAY
    # preserves NULLs and boundaries. Sort row hashes, including repeated rows.
    return [
        "SELECT GROUP_CONCAT(CONCAT(CHAR(96),COLUMN_NAME,CHAR(96)) ORDER BY ORDINAL_POSITION) "
        f"INTO @cols FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='{table}';",
        "SET @stmt=CONCAT('SELECT SHA2(GROUP_CONCAT(h ORDER BY h),256) INTO @digest FROM "
        "(SELECT SHA2(JSON_ARRAY(',@cols," + sqlval(f"),256) AS h FROM {col(table)} WHERE {scope}) a") + ");",
        "SET @digest=NULL;",
        "EXECUTE IMMEDIATE @stmt;",
        guard("@digest IS NULL", f"empty digest {table}"),
    ]


def migration(action, revision, scopes, checks, changes):
    require(action in ("forward", "verify", "rollback"), action)
    install = action == "forward"
    rollback = action == "rollback"
    manifest = "nightcap_archaeology_manifest"
    tables = [*scopes, manifest, "nightcap_archaeology", "nightcap_archaeology_firsts"]
    names = ",".join(map(sqlval, tables))
    lines = ["-- MariaDB 10.11, selected database. Run with the game stopped, never --force.",
             "SET SESSION group_concat_max_len=1048576;",
             "SET SESSION sql_mode='STRICT_ALL_TABLES,NO_ENGINE_SUBSTITUTION';",
             SCHEMA if install else "", "DELIMITER //", "BEGIN NOT ATOMIC",
             "DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;",
             "START TRANSACTION;",
             guard(f"(SELECT COUNT(*) FROM information_schema.tables WHERE table_schema=DATABASE() "
                   f"AND engine='InnoDB' AND table_name IN ({names}))<>{len(tables)}", "schema")]
    if install or rollback:
        for table in ("nightcap_archaeology", "nightcap_archaeology_firsts", "player_titlesets WHERE title_set=112"):
            lines.append(guard(f"EXISTS(SELECT 1 FROM {table})", "history present, repair forward"))
    expected = 0 if install else len(scopes)
    lines.append(guard(f"(SELECT COUNT(*) FROM {manifest})<>{expected}", "wrong installation state"))
    if install:
        for table, (scope, _) in scopes.items():
            lines.append(guard(f"EXISTS(SELECT 1 FROM {col(table)} WHERE {scope})", f"occupied {table}"))
    lines.extend(checks)
    if install:
        lines.extend(changes)
    for table, (scope, count) in scopes.items():
        lines.append(guard(f"(SELECT COUNT(*) FROM {col(table)} WHERE {scope})<>{count}", f"row count {table}"))
        lines.extend(fingerprint(table, scope))
        if install:
            lines.append(f"INSERT INTO {manifest} VALUES ('{table}','{revision}',@digest);")
        else:
            lines.append(guard(f"NOT EXISTS(SELECT 1 FROM {manifest} WHERE relation_name='{table}' "
                               f"AND revision='{revision}' AND digest=@digest)", f"drift {table}"))
    if rollback:
        for table, (scope, count) in reversed(scopes.items()):
            lines.append(f"DELETE FROM {col(table)} WHERE {scope};")
            lines.append(guard(f"ROW_COUNT()<>{count}", f"inverse {table}"))
        lines.append(f"DELETE FROM {manifest} WHERE revision='{revision}';")
    lines.extend(["COMMIT;" if action != "verify" else "ROLLBACK;", "END//", "DELIMITER ;",
                  f"SELECT 'Kunark Archaeologist {action} verified' AS result;", ""])
    return "\n".join(lines)


def build(destination):
    book, items, world = load()
    validate(book, items, world)
    sites = scripts(book, items, world)
    scopes, checks, changes = plan(book, items, world)
    out = Path(destination)
    out.mkdir(parents=True, exist_ok=False)
    plugins = out / "plugins"
    plugins.mkdir()
    (plugins / PLUGIN.name).write_text(PLUGIN.read_text(encoding="utf8"), encoding="utf8", newline="\n")
    encoded = json.dumps(sites, sort_keys=True, indent=2)
    (plugins / "kunark_archaeologist_data.pl").write_text(
        "use JSON::PP ();\nmy $archaeology_data = JSON::PP::decode_json(<<'END_KA');\n"
        + encoded + "\nEND_KA\nsub archaeologist_catalog { return $archaeology_data; }\n1;\n", encoding="ascii", newline="\n")
    for key, site in sites.items():
        path = out / "quests" / site["zone"] / f"{key}.pl"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(WRAPPER, encoding="ascii", newline="\n")
    revision = sha256("\n".join(changes).encode()).hexdigest()
    for action in ("forward", "verify", "rollback"):
        (out / f"{action}.sql").write_text(migration(action, revision, scopes, checks, changes),
                                          encoding="utf8", newline="\n")
    hashes = {f.relative_to(out).as_posix(): sha256(f.read_bytes()).hexdigest()
              for f in sorted(out.rglob("*")) if f.is_file()}
    manifest = dict(revision=revision, rows={table: n for table, (_, n) in scopes.items()}, files=hashes)
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="ascii", newline="\n")
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="new private staging directory")
    print(json.dumps(build(parser.parse_args().destination)["rows"], indent=2))
