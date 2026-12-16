"""Round 19 adapter. Prepare on Windows, execute only inside the isolated measurement worker."""
import argparse
from collections import Counter
import copy
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

import batch

PROBES = {"step19": "finalprobe", "repeat19": "slowprobe"}
SCRATCH = Path("/tmp/nightcap-balance-peak1214")


def load(path):
    return json.loads(path.read_bytes())


def prepare(directory, plans):
    cases, flags, groups = {}, {}, {}
    for group in PROBES:
        inputs = load(directory / (group + ".json"))
        options = load(directory / (group + "flags.json"))
        if inputs.keys() != options.keys() or cases.keys() & inputs.keys():
            raise ValueError("Missing flags or overlapping case groups")
        for name, data in inputs.items():
            if not re.fullmatch(r"[A-Za-z0-9_]+", name) or name not in plans:
                raise ValueError(f"Unknown case {name}")
            if any(not key.startswith("QA_") for key in options[name]):
                raise ValueError(f"Unexpected environment option for {name}")
            plan = plans[name]
            build, = data["builds"]
            encounter = data["encounter"]
            gear = Counter("+".join(str(i["id"]) for i in [item, *item.get("augments", [])])
                           for item in build["equipment"])
            ranks = {int(token.split("/")[0]) for token in plan["purchases"].split()}
            if (gear != Counter(plan["gear"].split()) or build["level"] != 60
                    or "/".join(map(str, build["classes"])) != plan["classes"]
                    or build["aa_budget"] != int(plan["budget"])
                    or not ranks <= set(build["aa_rank_ids"])
                    or encounter["pace10"] != int(plan["pace"]) or encounter["duration_ms"] != 900000):
                raise ValueError(f"Plan differs from private case {name}")
            groups[name] = group
        cases.update(inputs)
        flags.update(options)
    if cases.keys() != plans.keys():
        raise ValueError("Incomplete private input set")
    return cases, flags, groups


def configure(case, flags, boss, seed, position):
    data = copy.deepcopy(case)
    encounter = data["encounter"]
    encounter.update(npc_id=boss, npc_position=position)
    classes = data["builds"][0]["classes"]
    monk = classes[2] == 7
    special = boss in (108511, 108513)
    use_disc = classes[0] == 1 and (not monk or special)
    env = dict(NIGHTCAP_BALANCE_RNG_SEED=str(seed), QA_HEAL="55" if monk else "65",
               QA_DISC="4503" if use_disc else "0", QA_MEND=str(int(monk)),
               QA_CLEAN="1", QA_RESERVE="2100" if special else "1200")
    if boss == 108511:
        encounter["hold19"] = encounter.get("test_hold", 0)
    if boss == 108513 and encounter.get("test_hot"):
        encounter.update(hot19=encounter["test_hot"], switch14=False)
        env["QA_CLEAN"] = "0"
    env.update(flags)
    if encounter.pop("switch14", False) and special:
        encounter["adaptive"] = True
        env.update(QA_CLEAN="0", QA_HEAL="65")
    return data, env


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("plans", type=Path)
    parser.add_argument("matrix", type=Path)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--fixtures", type=Path, help="Private manifest with character_ids and state_sha256")
    args = parser.parse_args()
    folder = args.directory.resolve()
    matrix = load(args.matrix)
    if hashlib.sha256(args.plans.read_bytes()).hexdigest() != matrix["plans_sha256"]:
        parser.error("Plan hash mismatch")
    with args.plans.open(encoding="utf-8-sig", newline="") as stream:
        plans = {row["plan"]: row for row in csv.DictReader(stream)}
    cases, flags, groups = prepare(folder, plans)
    expected = {(n, str(b), s) for n in cases for b in (108509,108510,108511,108512,108513,108517)
                for s in matrix["seeds"]}
    jobs = matrix["remaining"]
    if len(jobs) != len(expected) or set(map(tuple, jobs)) != expected:
        parser.error("Require the entire six-dragon matrix")
    for name, boss, seed in jobs:
        configure(cases[name], flags[name], int(boss), seed, None)
    print(f"Prepared {len(cases)} plans, {len(jobs)} fights", file=sys.stderr)
    if not args.execute:
        return
    if Path.cwd() != SCRATCH or not args.fixtures or not __debug__:
        parser.error("Require isolated measurement worker, fixture manifest and assertions")
    database = load(SCRATCH / "eqemu_config.json")["server"]["database"]
    fixtures = load(args.fixtures)
    owned = {int(c["builds"][0]["test_character_id"]) for c in cases.values()}
    if (database["host"] != "nc-peak-measure1214" or owned != set(fixtures["character_ids"])
            or not re.fullmatch("[0-9a-f]{64}", fixtures["state_sha256"])):
        parser.error("Scratch database or fixture mismatch")
    positions = load(SCRATCH / "pool.json")["pos"]
    reader = folder / "read19.py"
    digest = hashlib.sha256(json.dumps([flags, groups, fixtures, positions], sort_keys=True).encode())
    for path in [Path(__file__), Path(batch.__file__), reader, *map(Path, PROBES.values())]:
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1048576), b""):
                digest.update(block)

    def fight(name, boss, seed, stage):
        group = groups[name]
        data, env = configure(cases[name], flags[name], boss, seed, positions[str(boss)])
        char_id = int(data["builds"][0]["test_character_id"])
        output = stage / group
        output.mkdir()
        base = output / f"{name}-{boss}-{seed}"
        source = base.with_suffix(".in")
        source.write_text(json.dumps(data))
        subprocess.run(["mariadb", "-h", database["host"], "-u", database["username"], "peq",
                        "-e", f"DELETE FROM timers WHERE char_id={char_id}"],
                       env=dict(os.environ, MYSQL_PWD=database["password"]), check=True, timeout=30)
        clean = {k: v for k, v in os.environ.items() if not k.startswith("QA_")}
        with base.with_suffix(".log").open("wb") as log:
            subprocess.run(["./" + PROBES[group], "tests:balance", source, base.with_suffix(".json")],
                           env={**clean, **env}, stdout=log, stderr=subprocess.STDOUT, timeout=180, check=True)
        subprocess.run([sys.executable, "-B", reader], cwd=stage, check=True, stdout=subprocess.DEVNULL)
        with (stage / "score19.csv").open(newline="") as stream:
            row, = csv.DictReader(stream)
        ranks = load(stage / "score19-ranks.json")[name]
        if set(ranks) != {int(v.split("/")[0]) for v in plans[name]["purchases"].split()}:
            raise ValueError(f"Unexpected purchased ranks for {name}")
        return row

    rows = batch.execute(matrix, cases, SCRATCH / "kunark-batches", digest.hexdigest(), fight)
    writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)


if __name__ == "__main__":
    main()
