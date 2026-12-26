"""Execute the native credential SQL with real rows and check paired release gates."""
import ast
import copy
import itertools
import json
from pathlib import Path
import re
import sqlite3
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import personal_era_policy as policy
import velious_destination as target


class VeliousProgression(unittest.TestCase):
    def test_persisted_chain(self):
        source = (ROOT / "server-mods/code/zone/nightcap_progression.cpp").read_text()
        body = source.split("int Earned(Client *c)", 1)[1].split("if (rows.Success())", 1)[0]
        query = "".join(ast.literal_eval(p) for p in re.findall(r'"[^"]*"', body))
        self.assertIn("id,NightcapPersonalEra::UnlockTaskId,NightcapPersonalEra::VeliousTaskId,"
                      "NightcapPersonalEra::UnlockTaskId", body)
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.execute("CREATE TABLE completed_tasks (charid INTEGER, taskid INTEGER, activityid INTEGER)")
        for kunark, velious, repeats in itertools.product((0, 1), (0, 1), (1, 3)):
            db.execute("DELETE FROM completed_tasks")
            records = [(22, 9840, -1), (22, 9841, -1), (11, 9842, -1), (11, 9840, 4), (11, 9841, 4)]
            records += [(11, 9840, -1)] * kunark + [(11, 9841, -1)] * velious
            db.executemany("INSERT INTO completed_tasks VALUES (?, ?, ?)", records * repeats)
            for char_id, expected in [(11, kunark * (1 + velious)), (22, 2), (33, 0)]:
                rows = db.execute(query.format(char_id, 9840, 9841, 9840)).fetchall()
                self.assertEqual(len(rows), expected, (char_id, kunark, velious, repeats))

    def test_destination(self):
        data = json.loads(target.MANIFEST.read_bytes())
        target.verify(data)
        for key, value in [("cap", 65), ("credentials", [9841]), ("added_aa_ranks", [999999]),
                           ("inputs", {}), ("era", 3)]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                target.verify({**data, key: value})
        policy.check_release(policy.validate(json.loads(policy.CONFIG.read_bytes())), 2, 60)

    def test_no_credential_substitution(self):
        data = json.loads(policy.CONFIG.read_bytes())
        for key, value in [("credential", 9840), ("level_cap", 65), ("name", "Luclin"),
                           ("release_ready", False), ("destination", "config/kunark-destination.json")]:
            changed = copy.deepcopy(data)
            changed["eras"][2][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                policy.validate(changed)

    def test_preserve_kunark(self):
        zone = ROOT / "server-mods/code/zone"
        sustain = (zone / "client_mods.cpp").read_text(encoding="utf8").split("bool KunarkSustain::Encounter", 1)[1].split("int KunarkSustain::Equipped", 1)[0]
        self.assertIn("CurrentExpansion) < 1", sustain)
        self.assertIn("EffectiveEra(c) < 1", sustain)
        self.assertIn("Raid(area, npc->GetNPCTypeID())", sustain)
        doors = (zone / "client_packet.cpp").read_text(encoding="utf8").split("The original Peak seal", 1)[1].split("return;", 1)[0]
        for guard in ["CurrentExpansion) >= 1", "!within_distance", "== 108", "7818", "7819"]:
            self.assertIn(guard, doors)


if __name__ == "__main__":
    unittest.main()
