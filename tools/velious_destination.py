"""Verify the integrated Velious candidate without changing game or player data."""
from collections import Counter
import gzip
import json
from pathlib import Path
import re

import kunark_destination
from personal_era_policy import source_hash
import velious_expeditions as runs
import velious_spells as spells

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "config/velious-destination.json"
INPUTS = """
era.json config/kunark-destination.json config/aa-policy.json config/sympathetic-eras.json
config/velious-classes.csv config/velious-expeditions.json config/velious-waypoints.json
config/warhelm-access.json docs/velious/spells.sql docs/velious/spells-rollback.sql
docs/velious/kael.sql server-mods/sql/2026-12-26-velious-expeditions.sql
tools/personal_era_tasks.py tools/velious_expeditions.py tools/velious_spells.py
server-mods/code/common/velious_classes.h server-mods/code/common/tunnel_kunark.h
server-mods/code/common/content/world_content_service.cpp
server-mods/code/common/type7_drops.h server-mods/code/zone/velious_kael.h
server-mods/code/zone/velious_expeditions.h server-mods/code/zone/kunark_expeditions.h
server-mods/code/zone/nightcap_progression.h server-mods/code/zone/nightcap_progression.cpp
server-mods/code/zone/task_client_state.cpp server-mods/code/zone/dungeon_service.cpp
server-mods/code/zone/client_packet.cpp server-mods/code/zone/client_process.cpp
server-mods/code/zone/client_mods.cpp server-mods/code/zone/zoning.cpp
server-mods/code/zone/zone.cpp server-mods/code/zone/spawn2.cpp server-mods/code/zone/zone_save_state.cpp
server-mods/code/zone/spawngroup.cpp
server-mods/plugins/personal_era.pl server-mods/plugins/tunnel_travel.pl
server-mods/plugins/tunnel_travel_data.pl server-mods/plugins/tunnel_resident_data.pl
server-mods/plugins/tunnel_spire_data.pl server-mods/plugins/dock_translocators.pl
server-mods/quests/ecommons/The_Ancient_Chronicler.pl server-mods/quests/ecommons/Waypoint_Master.pl
server-mods/quests/global/999240.pl server-mods/quests/global/Instance_Keeper.pl
server-mods/quests/nro/34066.pl server-mods/quests/iceclad/110073.pl server-mods/quests/veeshan/player.pl
""".split()


def expected():
    era = json.loads((ROOT / "era.json").read_bytes())
    if (era["expansion"], era["name"], era["max_level"], era["aa_open"]) != (2, "Velious", 60, True):
        raise ValueError("Expected the earned Velious 2/60 release")
    kunark_destination.verify(json.loads(kunark_destination.MANIFEST.read_bytes()))
    aa = json.loads((ROOT / era["aa_policy"]).read_bytes())
    with gzip.open(ROOT / aa["catalog"]) as stream:
        velious_ranks = [r["id"] for r in json.load(stream)["aa_ranks"] if r["expansion"] == 2]
    rank_source = (ROOT / "server-mods/code/common/nightcap_aa_policy.h").read_text(encoding="utf8")
    ranks = re.findall(r"\{(\d+), (\d+), (\d+), (\d+), (\d+)\}", rank_source)
    # Retain the tested zero-cost Dimensional Armory exception. No new AA gates.
    exceptional = [r for r in ranks if r[4] != "1"]
    if (velious_ranks or len(ranks) != 2112 or len({r[1] for r in ranks}) != 574
            or exceptional != [("16001", "16001", "1", "0", "50")]):
        raise ValueError("Review Velious AA opportunities, held-class policy and rank ceilings")
    runs.validate()
    counts = spells.generate(check=True)
    routes = Counter(row["route"] for row in spells.roster())
    if counts != {"assignments": 77, "ids": 67, "offers": 30} or routes != {"Tunnel": 30, "Drop": 45, "Quest": 2}:
        raise ValueError("Velious spell acquisition coverage changed")
    return dict(version=1, era=2, credentials=[9840, 9841], cap=60, existing_aa_ranks=len(ranks),
                added_aa_ranks=[], spells=counts, acquisition=dict(routes),
                keeper_zones=sorted(runs.KEEPERS), waypoints=sorted(p["id"] for p in runs.POINTS),
                kael_stock_instance=30113, inputs={name: source_hash(ROOT / name) for name in sorted(INPUTS)})


def verify(candidate):
    if candidate != expected():
        raise ValueError("Velious destination drift. Review source, pairing and evidence before release.")
    return candidate


if __name__ == "__main__":
    result = verify(json.loads(MANIFEST.read_bytes()))
    print(f"Verified {len(result['inputs'])} paired inputs for earned Velious. No server changes.")
