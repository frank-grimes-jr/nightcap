"""Validate native Kunark trials and produce a paired six-dragon scorecard."""
from collections import Counter, defaultdict
import csv
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
DRAGONS = dict(zip(("108509", "108510", "108511", "108512", "108513", "108517"),
                   ("Silverwing", "Phara Dar", "Xygoz", "Druushk", "Nexona", "Hoshkar")))
SEEDS = range(11, 16)


def read(name):
    with (HERE / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def group_trials(rows, *, extended=()):
    expected = Counter((boss, str(seed)) for boss in DRAGONS for seed in SEEDS)
    plans = defaultdict(list)
    for row in rows:
        plans[row["plan"]].append(row)
    if not plans:
        raise ValueError("Empty trial set")
    for plan, series in plans.items():
        if Counter((r["boss"], r["seed"]) for r in series) != expected:
            raise ValueError(f"Unpaired or duplicate fight in {plan}")
        for key in ("aa", "hp", "mana_start", "ac", "sd", "heal"):
            if len({r[key] for r in series}) != 1:
                raise ValueError(f"{key} changed within {plan}")
        for row in series:
            result = row["outcome"]
            if result not in ("timeout", "npc_death", "player_death"):
                raise ValueError(f"Unrecognized combat outcome in {plan}")
            limit = 1800 if plan in extended else 900
            if not 0 < float(row["seconds"]) <= limit or (
                    result == "timeout" and float(row["seconds"]) != limit):
                raise ValueError(f"Invalid duration in {plan}")
    return plans


def score(rows, *, extended=()):
    for name, series in sorted(group_trials(rows, extended=extended).items()):
        wins = Counter(r["boss"] for r in series if r["outcome"] == "npc_death")
        outcomes = Counter(r["outcome"] for r in series)
        yield dict(plan=name, aa=series[0]["aa"],
                   **{label: wins[boss] for boss, label in DRAGONS.items()},
                   wins=sum(wins.values()), deaths=outcomes["player_death"],
                   timeouts=outcomes["timeout"],
                   median_seconds=round(median(float(r["seconds"]) for r in series), 2))


if __name__ == "__main__":
    rows = list(score(read("paired-trials.csv")))
    with (HERE / "paired-summary.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
