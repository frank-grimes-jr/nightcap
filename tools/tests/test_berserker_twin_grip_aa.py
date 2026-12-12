import gzip
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import berserker_twin_grip_aa as grip
from aa_tbs_policy import compile_policy
from thj_custom_aa import client_text


class TwinGripContent(unittest.TestCase):
    def test_predecessor_extended_by_one_purchased_class_rank(self):
        _, _, before, previous_policy = grip.build_predecessor()
        catalog = json.loads(gzip.decompress((grip.ROOT / grip.FIXTURE).read_bytes()))
        policy = json.loads((grip.ROOT / "config/aa-policy.json").read_bytes())
        legal = compile_policy(catalog, policy)
        extra = [r for r in legal if r["ability_id"] == grip.FAMILY]
        self.assertEqual(extra, [dict(rank_id=49984, ability_id=30205, ordinal=1, level=1,
                                      expansion=0, classes=32768, name="Twin Grip", prereqs={})])
        self.assertEqual([r for r in legal if r not in extra], compile_policy(before, previous_policy))
        catalog["aa_ability"].remove(grip.ABILITY)
        catalog["aa_ranks"].remove(grip.RANK_ROW)
        self.assertEqual(catalog, before)
        self.assertEqual((grip.RANK_ROW["cost"], grip.RANK_ROW["spell"], grip.RANK_ROW["next_id"]), (9, -1, -1))
        self.assertFalse(grip.ABILITY["grant_only"] or grip.ABILITY["auto_grant_enabled"])
        native = (grip.ROOT / "server-mods/code/common/berserker_twin_grip_aa.h").read_text()
        for name, value in (("Family", grip.FAMILY), ("Rank", grip.RANK), ("MinimumLevel", grip.LEVEL)):
            self.assertIn(f" {name} = {value};", native)
        self.assertEqual((grip.RELEASE / "aa-forward.sql").read_text(), grip.install_sql())

    def test_passive_client_rows_preserve_other_bytes_and_reject_collisions(self):
        raw = b"50015^1^Return Bash^0\r\n"
        output = client_text(raw, grip.TEXT)
        self.assertTrue(output.startswith(raw))
        self.assertEqual(output.count(b"50016^"), 2)
        self.assertIn(b"50016^1^Twin Grip", output)
        self.assertIn(b"50016^4^", output)
        self.assertNotIn(b"#twingrip", output)
        self.assertIn(b"Drag another eligible two-handed weapon into your Secondary slot", output)
        self.assertIn(b"Dual Wield at the Monk cap for your level or your own skill if higher", output)
        self.assertIn(b"second weapon rolls separately on its own timer", output)
        self.assertIn(b"Rogue class", output)
        self.assertIn(b"Backstab with either weapon in the pair", output)
        self.assertIn(b"Each strike uses the stronger eligible weapon", output)
        self.assertIn(b"One-handed piercing weapons deal 25 percent more Backstab damage", output)
        self.assertIn(b"Two-handed piercing weapons deal 40 percent more Backstab damage", output)
        self.assertIn(b"Two-handed slashing and blunt weapons used with Twin Grip deal 25 percent less Backstab damage", output)
        self.assertIn(b"frontal Backstab requirements still apply", output)
        self.assertEqual(client_text(output, grip.TEXT), output)
        for conflict in (raw + b"50016^1^Other\n", output + b"50016^1^Twin Grip\n"):
            with self.assertRaisesRegex(ValueError, "collision"):
                client_text(conflict, grip.TEXT)


if __name__ == "__main__":
    unittest.main()
