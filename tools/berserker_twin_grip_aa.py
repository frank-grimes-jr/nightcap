"""Generate the Twin Grip AA content and optionally stage its unsigned RoF2 text."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path

from aa_tbs_policy import compile_policy, header
from thj_aa_completion_pool import build as build_predecessor
from thj_custom_aa import client_text
from wpm_migration import migration, predicate

ROOT = Path(__file__).resolve().parents[1]
RELEASE = ROOT / "docs/releases/berserker-twin-grip"
FIXTURE = "tools/fixtures/berserker-twin-grip-catalog.json.gz"
FAMILY, RANK, SID = 30205, 49984, 50016
NAME = "Twin Grip"
LEVEL, COST = 1, 9
TEXT = {SID: (NAME, "", "",
              "Wield a two-handed melee weapon in each hand. Equip your primary weapon first. "
              "Drag another eligible two-handed weapon into your Secondary slot. "
              "While both are equipped, you gain Dual Wield at the Monk cap for your level "
              "or your own skill if higher. The second weapon rolls separately on its own timer. "
              "If you also have the Rogue class, you can Backstab with either weapon in the pair. "
              "Each strike uses the stronger eligible weapon. One-handed piercing weapons deal "
              "25 percent more Backstab damage. Two-handed piercing weapons deal 40 percent more "
              "Backstab damage. Two-handed slashing and blunt weapons "
              "used with Twin Grip deal 25 percent less Backstab damage. Your usual frontal "
              "Backstab requirements still apply.")}
SIGNED_DBSTR = "8275a51e3a9c9bd118c0ee228f445895ea03d2f007acfee59b451b3cf2b41549"
SIGNED_TWIN_GRIP_DBSTR = "8a6b6635a32f4d7b8f5ee950d2ba6c4d164c25db7a4b91922a807f3830a3e95f"
SIGNED_DIRECT_EQUIP_DBSTR = "2c44c6dd51c41a22824a58eac73229e5cd09d9d27a84b015722d44017789888c"
SIGNED_DUAL_WIELD_DBSTR = "718a2f1191bad80702d93e2ab53581eda54724a601a97eed1894f2bfd09bf286"

ABILITY = dict(id=FAMILY, name=NAME, category=-1, classes=1 << 15, races=65535,
               drakkin_heritage=127, deities=131071, status=0, type=3, charges=0,
               grant_only=0, first_rank_id=RANK, enabled=1, reset_on_death=0, auto_grant_enabled=0)
RANK_ROW = dict(id=RANK, upper_hotkey_sid=-1, lower_hotkey_sid=-1, title_sid=SID,
                desc_sid=SID, cost=COST, level_req=LEVEL, spell=-1, spell_type=0,
                recast_time=0, expansion=0, prev_id=-1, next_id=-1)


def install_sql():
    groups = [dict(table="aa_ability", key={"id": FAMILY}, before=[], after=[ABILITY]),
              dict(table="aa_ranks", key={"id": RANK}, before=[], after=[RANK_ROW])]
    for table in ("aa_rank_effects", "aa_rank_prereqs"):
        groups.append(dict(table=table, key={"rank_id": RANK}, before=[], after=[]))
    old_rank = dict(RANK_ROW, level_req=50)
    guard = f""" IF EXISTS (SELECT 1 FROM aa_ability WHERE (first_rank_id={RANK} OR name='Twin Grip') AND id<>{FAMILY})
 OR EXISTS (SELECT 1 FROM aa_ranks WHERE (prev_id={RANK} OR next_id={RANK} OR
     {SID} IN (title_sid, desc_sid, upper_hotkey_sid, lower_hotkey_sid)) AND id<>{RANK})
 OR EXISTS (SELECT 1 FROM aa_rank_prereqs WHERE aa_id={FAMILY})
 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Twin Grip identifiers already referenced'; END IF;
 IF EXISTS (SELECT 1 FROM character_alternate_abilities WHERE aa_id={RANK})
 AND (NOT EXISTS (SELECT 1 FROM aa_ability WHERE id={FAMILY}) OR NOT EXISTS (SELECT 1 FROM aa_ranks WHERE id={RANK}))
 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Twin Grip has orphaned ownership'; END IF;
 UPDATE aa_ranks SET level_req={LEVEL} WHERE {predicate(old_rank)}
 AND EXISTS (SELECT 1 FROM aa_ability WHERE {predicate(ABILITY)});"""
    name = "install_nightcap_twin_grip"
    sql = migration(groups, name, before_changes=guard).replace("WPM", "Twin Grip")
    return f"DROP PROCEDURE IF EXISTS {name};\n" + sql


def outputs():
    _, _, tables, policy = build_predecessor()
    # Never reassign existing PEQ, client string, or native-only identities.
    if (any(a["id"] == FAMILY or a["first_rank_id"] == RANK or a["name"] == NAME for a in tables["aa_ability"])
            or any(RANK in (r["id"], r["prev_id"], r["next_id"]) or
                   SID in (r["title_sid"], r["desc_sid"], r["upper_hotkey_sid"], r["lower_hotkey_sid"])
                   for r in tables["aa_ranks"])
            or any(r["rank_id"] == RANK for r in tables["aa_rank_effects"])
            or any(r["rank_id"] == RANK or r["aa_id"] == FAMILY for r in tables["aa_rank_prereqs"])
            or any(r["rank_id"] == RANK or r["ability_id"] == FAMILY for r in policy["native_ranks"])):
        raise ValueError("Twin Grip allocation collides with the preceding catalog")
    for table, row in (("aa_ability", ABILITY), ("aa_ranks", RANK_ROW)):
        tables[table].append(row)
        tables[table].sort(key=lambda item: item["id"])
    policy.update(id="berserker-twin-grip", catalog=FIXTURE,
                  notes="THJ AA completion with the Classic Twin Grip candidate.")
    policy["rank_caps"][str(FAMILY)] = 1
    policy["minimum_levels"][str(FAMILY)] = LEVEL
    catalog = (json.dumps(tables, separators=(",", ":")) + "\n").encode()
    return {
        ROOT / FIXTURE: gzip.compress(catalog, mtime=0),
        ROOT / "config/aa-policy.json": (json.dumps(policy, indent=2) + "\n").encode(),
        ROOT / "server-mods/code/common/nightcap_aa_policy.h": header(compile_policy(tables, policy), policy, tables).encode(),
        RELEASE / "aa-forward.sql": install_sql().encode(),
    }


def stage_text(source, output):
    raw = source.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest in (SIGNED_TWIN_GRIP_DBSTR, SIGNED_DIRECT_EQUIP_DBSTR, SIGNED_DUAL_WIELD_DBSTR):
        # The first release appended precisely two rows to the preceding signed file.
        # Recover that exact predecessor before reusing the collision-checked writer.
        raw, marker, _ = raw.rpartition(f"{SID}^1^Twin Grip\r\n".encode("ascii"))
        if not marker:
            raise ValueError("Missing signed Twin Grip title")
    if hashlib.sha256(raw).hexdigest() != SIGNED_DBSTR:
        raise ValueError("Expected a verified Twin Grip predecessor dbstr_us.txt")
    candidate = client_text(raw, TEXT)
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        if output.read_bytes() != candidate:
            raise ValueError(f"Different asset already exists at {output}")
    else:
        with output.open("xb") as handle:
            handle.write(candidate)
    return hashlib.sha256(candidate).hexdigest()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--client", nargs=2, type=Path, metavar=("SIGNED_DBSTR", "OUTPUT_DBSTR"))
    args = parser.parse_args()
    if args.client:
        print(stage_text(*args.client))
    else:
        for path, expected in outputs().items():
            if args.check:
                saved = path.read_bytes()
                if path.suffix == ".gz":
                    saved, expected = gzip.decompress(saved), gzip.decompress(expected)
                elif b"\r\n" in saved:
                    saved = saved.replace(b"\r\n", b"\n")
                if saved != expected:
                    raise SystemExit(f"Stale Twin Grip output: {path}")
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(expected)
