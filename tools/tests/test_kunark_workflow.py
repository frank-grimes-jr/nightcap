"""Exercise the private QA workflow without running the game or accessing a database."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
QA = ROOT / "docs/qa/kunark"
sys.path.insert(0, str(ROOT / "tools/skills/nightcap-kunark-qa/scripts"))
sys.path.insert(0, str(QA))
import batch
import native
import paired
import run


class KunarkWorkflow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plans = run.read(QA / "step-plans.csv")
        cls.rows = run.read(QA / "step-trials.csv")

    def check_matrix(self, rows):
        return run.reconcile(self.plans, rows, paired.DRAGONS, paired.SEEDS)

    def test_recorded_matrix(self):
        result = self.check_matrix(self.rows)
        self.assertEqual(result["remaining"], [])
        self.assertEqual(len(result["scores"]), 282)
        self.assertEqual(sum(i["wins"] for i in result["scores"]), 100)
        self.assertEqual(len(self.check_matrix(self.rows[1:])["remaining"]), 1)
        for bad in [self.rows[1], dict(self.rows[0], aa="99999"), dict(self.rows[0], min_gap="0")]:
            with self.assertRaises(ValueError):
                self.check_matrix([bad, *self.rows[1:]])

    def test_private_adapter(self):
        folder = ROOT / "artifacts/realm/balance/round19"
        if not (folder / "step19.json").is_file():
            self.skipTest("Requires private round 19 exports")
        cases, flags, groups = native.prepare(folder, {p["plan"]: p for p in self.plans})
        self.assertEqual(len(groups), 47)
        for row in self.rows:
            name, boss = row["plan"], int(row["boss"])
            data, env = native.configure(cases[name], flags[name], boss, row["seed"], None)
            self.assertEqual(groups[name], row["runner"])
            self.assertEqual(data["encounter"]["npc_id"], boss)
            self.assertEqual(env["NIGHTCAP_BALANCE_RNG_SEED"], row["seed"])

    def test_resume(self):
        plan = self.plans[0]
        name = plan["plan"]
        cases = {name: {"builds": [{"test_character_id": 1}]}}
        matrix = run.reconcile([plan], [], paired.DRAGONS, [11])
        calls = []

        def fight(label, boss, seed, stage):
            calls.append(boss)
            if len(calls) == 3:
                raise TimeoutError()
            return next(row for row in self.rows if row["plan"] == label
                        and row["boss"] == str(boss) and int(row["seed"]) == seed)

        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(TimeoutError):
                batch.execute(matrix, cases, folder, "a" * 64, fight)
            rows = batch.execute(matrix, cases, folder, "a" * 64, fight)
            self.assertEqual(len(calls), 7)
            self.assertFalse(run.reconcile([plan], rows, paired.DRAGONS, [11])["remaining"])
            batch.execute(matrix, cases, folder, "b" * 64, fight)
            self.assertEqual(len(calls), 13)
            Path(folder, "active.lock").touch()
            with self.assertRaises(FileExistsError):
                batch.execute(matrix, cases, folder, "b" * 64, fight)


if __name__ == "__main__":
    unittest.main()
