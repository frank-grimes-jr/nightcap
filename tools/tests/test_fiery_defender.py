"""Run with the pinned requirements-paladin.txt dependency."""
import json
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from lupa.lua51 import LuaRuntime

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "docs/quests/fiery-defender"
sys.path.insert(0, str(ROOT / "tools"))
import audit_hole
import fiery_defender_maps as maps


class FieryDefender(unittest.TestCase):
    def test_lua_routes(self):
        lua = LuaRuntime()
        lua.globals().root_path = ROOT.as_posix() + "/"
        lua.execute("local read = loadfile; loadfile = function(p) return read(root_path .. p) end")
        lua.execute((ROOT / "tools/tests/fiery_defender.lua").read_text())

    def test_one_location_cannot_cover_two_spawns_or_floors(self):
        actual = {1: ((20,30,0), {"a"}), 2: ((21,30,0), {"b"}),
                  3: ((90,90,90), {"instance_keeper"})}
        ref = {4: ((20,30,0), {"b"}), 5: ((21,30,30), {"a"}), 6: ((90,90,90), {"c"})}
        pairs, missing = audit_hole.match(actual, ref, 12)
        self.assertEqual(pairs, {1: (4, 0)})
        self.assertEqual(missing, [5, 6])

    def test_prevent_partial_and_conditional_comparisons(self):
        with self.assertRaises(ValueError):
            audit_hole.parse_reference("<html>error</html>")
        with self.assertRaises(ValueError):
            audit_hole.live_points([{"point": "1", "version": "1"}])
        base = dict.fromkeys("version disabled flags cond min_time max_time s_min e_min grid".split(), "0")
        base.update(point="2", s_max="-1", e_max="-1", loc_y="1", loc_x="2", loc_z="3",
                    name="#Test_", chance="100")
        homes, _, gated, _ = audit_hole.live_points([base, dict(base, point="3", s_min="6"),
                                                   dict(base, point="4", e_max="0")])
        self.assertEqual(homes, {2: ((1,2,3), {"test"})})
        self.assertEqual(gated, [3,4])

    def test_markers_preserve_both_map_styles_and_refuse_drift(self):
        with tempfile.TemporaryDirectory() as temp:
            src = Path(temp)
            for theme in ("Nightcap", "Nightcap Dark"):
                (src/theme).mkdir()
                path = src/theme/"hole_1.txt"
                path.write_bytes(b"unrelated\r\n" + maps.OLD + b" 0, 0, 0, 2, Keeper_of_the_Tombs\r\n")
            maps.stage(src, src/"result")
            for theme in ("Nightcap", "Nightcap Dark"):
                original = (src/theme/"hole_1.txt").read_bytes()
                edited = (src/"result"/theme/"hole_1.txt").read_bytes()
                self.assertEqual(edited.replace(maps.NEW, maps.OLD), original)
                self.assertIn(b"P -567.0000, -803.0000, -670.0000,", edited)
            with self.assertRaises(ValueError):
                maps.stage(src/"result", src/"duplicate")
            self.assertFalse((src/"duplicate").exists())

    def test_coverage_and_placement(self):
        summary = json.loads((DOC / "summary.json").read_bytes())
        rows = audit_hole.read_tsv(DOC / "points.tsv")
        missing = audit_hole.read_tsv(DOC / "reference-gaps.tsv")
        homes = {int(r["spawn"]):r for r in rows}
        self.assertEqual(len(rows), len(homes))
        self.assertEqual(len(rows), summary["points"])
        self.assertEqual(Counter(r["result"] for r in rows), summary["results"])
        self.assertEqual(len(missing)+summary["paired_by_radius"]["12"], summary["reference"])
        self.assertEqual([r["spawn"] for r in rows if "keeper_of_the_tombs" in r["nightcap_names"]], ["16075"])
        self.assertEqual(homes[16075]["result"], "same names")
        self.assertEqual(homes[9310000]["nightcap_names"], "master_yael")
        self.assertIn(16074, summary["gated"])
        self.assertTrue(all(r["pool_total"]=="100" and
                            (r["grid"]=="0" or int(r["waypoints"])>=2) for r in rows))
        proof = json.loads((DOC / "keeper-geometry.json").read_bytes())
        position = proof["map"]["points"][0]
        self.assertEqual([position[axis] for axis in "yxz"], [803,567,-670])
        self.assertEqual(tuple(float(homes[16075]["loc_"+axis]) for axis in "yxz"), (803,567,-670))
        self.assertEqual(len(proof["routes"]), 4)
        self.assertTrue(all(r["complete"] for pair in proof["routes"] for r in pair))
        self.assertEqual(proof["coverage"]["home"],len(rows))
        self.assertEqual(proof["coverage"]["grid"],summary["waypoints"])
