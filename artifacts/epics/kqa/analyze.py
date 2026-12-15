"""Summarize retained isolated Kunark diagnostics. Run with the evidence directory as argument."""
import csv
import json
import statistics
import sys
from collections import Counter
from pathlib import Path

root = Path(sys.argv[1])
classes = "Warrior Cleric Paladin Ranger Shadow_Knight Druid Monk Bard Rogue Shaman Necromancer Wizard Magician Enchanter Beastlord Berserker Warrior_split".split()
targets = {102112: "Venril", 89154: "Trakanon", 91093: "Talendor"}


def read(name, extension=".json"):
    return json.loads((root / (name + extension)).read_bytes())


def damage(encounter, source):
    return sum(max(0, event["hp_before"] - max(0, event["hp_after"]))
               for event in encounter["damage_ledger"]
               if event["depth"] == 0 and event["source"] == source)


def check_tasks():
    for i in range(1, 17):
        n = 2 if i in (4, 15) else 1
        for prefix in ("grant", "j"):
            rows = [read(f"{prefix}-{i}-{s}") for s in range(n + 2)]
            for step, row in enumerate(rows):
                state = row["journal"]
                assert state["completed"] == (step >= n)
                assert state["history"] == (step > n)
                assert state["active"] == (step < n)
                if step in range(1, n + 1):
                    assert state["loaded"]
            if n == 2:
                assert rows[0]["journal"]["first"] and rows[0]["journal"]["second"]
                assert rows[1]["journal"]["first"] != rows[1]["journal"]["second"]
        if n == 2:
            pair = read(f"pair{i}")
            assert pair["cursor"] == 2 and pair["journal"]["completed"]


def encounters(writer):
    counts = Counter()
    writer.writerow("class target mode reward spent trials mean_dps mean_seconds deaths timeouts kills".split())
    for i, name in enumerate(classes, 1):
        for boss, label in targets.items():
            for mode, seeds in (("b", (1, 2, 3)), ("prep", (4,))):
                controls = {}
                for arm in (0, 1):
                    times, rates, results = [], [], Counter()
                    for seed in seeds:
                        key = f"{mode}-{i}-{boss}-{arm}-{seed}"
                        record = read(key)
                        case = read(key, ".in")
                        build = case["builds"][0]
                        assert build["level"] == 60 and record["builds"][0]["aa_spent"] == 200
                        for item in build["equipment"]:
                            if item["slot"] in ([12] if i == 7 else [13, 14]):
                                item["id"] -= 800000 * arm
                        assert controls.setdefault(seed, case) == case
                        e = record["encounter"]
                        assert e["npc_id"] == boss
                        assert all(e["initial_state"][k] for k in ("npc_engaged", "npc_ai"))
                        assert e["initial_state"]["npc_has_spells"] == (boss != 102112)
                        if mode == "prep":
                            buffs = e["preparation"]["final_state"]["buffs"]
                            assert {1539, 20, 488} <= {b["spell"] for b in buffs}
                        times.append(e["elapsed_ms"] / 1000)
                        rates.append(damage(e, e["player_entity_id"]) / times[-1])
                        results[e["result"]] += 1
                        counts[mode, arm, label, e["result"]] += 1
                    writer.writerow([name, label, mode, ("original", "ascended")[arm], 200, len(times),
                                     round(statistics.mean(rates), 1), round(statistics.mean(times), 1),
                                     results["player_death"], results["timeout"], results["boss_death"]])
    print(counts, file=sys.stderr)


def pets():
    totals = Counter()
    for i, spell in [(5, 442), (10, 166), (11, 443), (13, 633), (13, 1936), (14, 690), (15, 2631)]:
        for boss in targets:
            for arm in (0, 1):
                probe = read(f"primaryP-{i}-{spell}-{boss}-{arm}")["pet_probe"]
                pet, = probe["final"]["pets"]
                assert pet["spell"] == spell and pet["owner_id"] == probe["player_entity_id"]
                assert probe["final"]["class_pets"][0] == {"class": i, "entity_id": pet["entity_id"]}
                fight = probe["combat"]
                assert fight["commands"] and pet["entity_id"] in fight["pet_ids"]
                totals[spell, damage(fight, pet["entity_id"]) > 0] += 1
    print(totals, file=sys.stderr)


def clicks():
    for owner in (2, 6, 7, 10, 11, 12, 13, 14):
        held = read(f"click{owner}")["pet_probe"]["actions"][0]
        assert not held["permitted"] and not held["started"]
        for arm in (0, 1):
            test = read(f"primaryControl-{owner}-{arm}")["pet_probe"]
            result = test["actions"][0]
            assert result["permitted"] and result["spell"] == held["spell"]
            if owner == 14:
                assert result["minimum"] == 255 and not result["started"]
                assert any(event.get("string_id") == 197 for event in test["events"])
            elif owner == 13:
                assert test["final"]["pets"][0]["spell"] == 1936
            elif owner != 2:
                assert result["buff"]
    for flag in (False, True):
        log = (root / f"primaryRez{flag}.log").read_text()
        assert ("Rez to world Fixture 1524 10000 928001" in log) == flag


check_tasks()
clicks()
pets()
encounters(csv.writer(sys.stdout, lineterminator="\n"))
