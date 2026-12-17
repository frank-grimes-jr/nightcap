import copy
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import kunark_destination as target
from personal_era_policy import check_release


class Destination(unittest.TestCase):
    def test_reviewed(self):
        data = target.verify(json.loads(target.MANIFEST.read_bytes()))
        self.assertEqual(len(data["class_decisions"]), 16)
        self.assertEqual(sum(v["allow"] + v["continuity"] for v in data["class_decisions"].values()), 361)
        self.assertEqual(sum(sum(v.values()) for v in data["class_decisions"].values()), 727)
        policy = json.loads(target.CONFIG.read_bytes())
        check_release(policy, 0, 50)
        check_release(policy, 1, 60)
        policy['eras'][1]['destination'] = ''
        with self.assertRaises(ValueError):
            check_release(policy, 1, 60)

    def test_drift(self):
        data = json.loads(target.MANIFEST.read_bytes())
        for key, replacement in [("era", 2), ("credential", 1), ("cap", 65),
                                 ("added_aa_ranks", [1]), ("next_era", 2),
                                 ("class_decisions", {}), ("inputs", {})]:
            changed = copy.deepcopy(data)
            changed[key] = replacement
            with self.subTest(key=key), self.assertRaises(ValueError):
                target.verify(changed)
