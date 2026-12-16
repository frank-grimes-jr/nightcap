"""Validate the private pre-VP entry matrix from sanitized native outputs."""
import unittest
import paired
import roles


class EntryTrials(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = paired.read("entry-trials.csv")
        cls.groups = paired.group_trials(cls.rows)
        cls.plans = {i["plan"]: i for i in paired.read("entry-plans.csv")}

    def test_complete(self):
        self.assertEqual(len(self.rows), 1770)
        self.assertEqual(self.groups.keys(), self.plans.keys())
        self.assertEqual(paired.read("entry-summary.csv"),
                         [{k: str(v) for k, v in i.items()} for i in roles.summarize(self.rows)])
        for i in self.rows:
            plan = self.plans[i["plan"]]
            self.assertEqual(i["classes"], plan["classes"])
            self.assertFalse(i["missing"])
            self.assertEqual(i["pace"], plan["pace"])
            self.assertGreaterEqual(int(i["min_gap"]), int(i["pace"]))
            if int(i["nuke_gap"]):
                self.assertGreaterEqual(int(i["nuke_gap"]), int(plan["interval"]))

    def test_matched_replay(self):
        previous = {(r["plan"], r["boss"], r["seed"]): r for r in paired.read("pressure-trials.csv")}
        for k, old in (("monk", "fixmonkwindow"), ("rogue", "fixstabprecision6"),
                       ("mage", "fixmagicianrobe800"), ("necro", "fixnecrorobe800")):
            for r in self.groups[k]:
                ref = previous[old, r["boss"], r["seed"]]
                self.assertEqual({field: r[field] for field in ref},
                                 dict(ref, plan=k, runner=r["runner"]))

    def test_costs(self):
        for k, p in self.plans.items():
            costs = [tuple(map(int, v.split("/"))) for v in p["purchases"].split()]
            self.assertEqual(len(costs), len(set(i for i, _ in costs)))
            self.assertEqual(sum(cost for _, cost in costs), int(self.groups[k][0]["aa"]))
            self.assertLessEqual(int(self.groups[k][0]["aa"]), int(p["budget"]))
            self.assertIn(int(p["budget"]), (1800, 2400, 3402))

    def test_gear(self):
        sources = {int(i["base"]): i for i in paired.read("entry-sources.csv")}
        for p in self.plans.values():
            slots = p["gear"].split()
            self.assertEqual(len(slots), 20)
            for cell in slots:
                for piece in cell.split("+"):
                    source = sources[int(piece) % 200000]
                    self.assertTrue(source["npc"])
                    self.assertNotIn(source["zone"], ("", "veeshan", "veeshanpeak"))
            self.assertEqual(p["gear"].count("+"), 5)

    def test_cooldowns(self):
        for r in self.rows:
            disc = self.plans[r["plan"]]["disc"]
            allowed = {disc} if disc != "0" else set()
            if disc in ("4499", "4503"):
                allowed.add("4670")
            self.assertLessEqual(set(filter(None, r["disc_ids"].split("/"))), allowed)
            self.assertEqual(int(r["discs"]), int(r["primary_starts"]) + int(r["fort_starts"]))
            if int(r["primary_starts"]):
                self.assertGreater(int(r["disc_timer"]), 0)
        for k in ("mixrogue", "mixmage", "mixnecro"):
            self.assertTrue(all(int(i["discs"]) == 0 for i in self.groups[k]))
            for suffix in ("stone", "void"):
                self.assertTrue(any(int(i["primary_starts"]) for i in self.groups[k + suffix]))

    def test_grades_and_rings(self):
        for k in ("monk", "rogue", "mage", "necro"):
            p = self.plans[k]
            normal = self.plans[k + "normal"]
            self.assertEqual(normal["purchases"], p["purchases"])
            grade = " ".join("+".join(str(int(i) % 200000) for i in slot.split("+"))
                             for slot in p["gear"].split())
            self.assertEqual(grade, normal["gear"])
            if k == "necro":
                continue
            for suffix, item in (("jacinth", "14699"), ("diamond", "14707")):
                expected = p["gear"].split()
                expected[15] = item
                self.assertEqual(expected, self.plans[k + suffix]["gear"].split())
                self.assertEqual(p["purchases"], self.plans[k + suffix]["purchases"])

    def test_caster_controls(self):
        for k, alt in (("mage", "1663"), ("necro", "1618")):
            for suffix in ("alt", "save", "delay"):
                for field in ("purchases", "gear", "pace", "disc"):
                    self.assertEqual(self.plans[k][field], self.plans[k + suffix][field])
            self.assertEqual(self.plans[k + "alt"]["spell"], alt)
            self.assertEqual(self.plans[k + "save"]["reserve"], "3000")
            self.assertEqual(self.plans[k + "delay"]["interval"], "12000")

    def test_resist_pairs(self):
        for k in ("monk", "rogue", "mage"):
            p = self.plans[k]
            for suffix in ("bare", "magic", "fire"):
                other = self.plans[k + suffix]
                self.assertEqual(p["purchases"], other["purchases"])
                self.assertEqual(p["gear"].split()[2:], other["gear"].split()[2:])
                self.assertEqual(p["gear"].split()[0], other["gear"].split()[0])
                if suffix == "bare":
                    self.assertEqual(p["gear"], other["gear"])


if __name__ == "__main__":
    unittest.main()
