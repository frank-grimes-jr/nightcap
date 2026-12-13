"""Cross-check independent native, quest, task and migration contracts."""
import json
import re
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
MODS = ROOT / "server-mods"
ZONE = MODS / "code/zone"
QUESTS = MODS / "quests"
SQL = (MODS / "sql/2026-12-13-kunark-epics.sql").read_text()
HEADER = (MODS / "code/common/kunark_epics.h").read_text()
REWARDS = {int(i): (int(c), int(j)) for c, i, j in re.findall(
    r"\{(\d+), (\d+), (\d+)\}, //", HEADER)}
PINS = json.loads((ROOT / "docs/quests/kunark-epics/preimages.json").read_text())


class KunarkEpicTests(unittest.TestCase):
    def test_mappings_cover_every_class_and_do_not_infer_an_orb_from_a_staff(self):
        self.assertEqual(len(REWARDS), 18)
        self.assertEqual(sorted(c for c, _ in REWARDS.values()), sorted([*range(1,17),4,15]))
        self.assertNotIn(11566, REWARDS)
        self.assertEqual(REWARDS[28034], (13, 828034))
        for original, (_, ascended) in REWARDS.items():
            self.assertEqual(ascended, original + 800000)
        for zone in ("poknowledge", "ecommons"):
            script = (QUESTS / zone / "Epic_Forgemaster.pl").read_text()
            entries = re.findall(r"=> \[(\d+), (\d+)\]", script)
            self.assertEqual({int(i): int(c) for c, i in entries},
                             {i: c for i, (c, _) in REWARDS.items()})
            self.assertNotRegex(script, r"RemoveItem|summonitem|givecash|CountItem")

    def test_paired_scripts_and_task_credits(self):
        grants = set()
        for name, digest in PINS.items():
            if name != "emeraldjungle/Elder_Animist_Dumul.pl":
                self.assertRegex(digest, r"^[0-9a-f]{64}$")
            script = (QUESTS / name).read_text(encoding="utf8")
            for original in re.findall(r"GrantEpic\((\d+)\)", script):
                self.assertIn(f"CanReceiveEpic({original})", script)
                grants.add(int(original))
        self.assertEqual(grants, set(REWARDS) - {10908, 10099})
        self.assertIn("RecordEpic(10099)", (QUESTS/"fearplane/Irak_Altil.lua").read_text())
        trades = (ZONE/"tradeskills.cpp").read_text()
        self.assertEqual(trades.count("spec.recipe_id == 9834 && !user->CanReceiveEpic(10908)"), 2)
        self.assertIn("spec->recipe_id == 9834 && itr->first == 10908", trades)
        self.assertEqual(trades.count("GrantEpic(10908)"), 1)
        tasks = re.findall(r"\((98\d\d),2,'Epic 1.0 - ", SQL)
        self.assertEqual(list(map(int, tasks)), list(range(9851,9867)))
        credits = re.findall(r"\((98\d\d),([01]),-1,[01],3,2,1,", SQL)
        self.assertEqual(sorted(credits), sorted((str(9850+c),str(int(i in (8496,20488))))
                                                for i,(c,_) in REWARDS.items()))

    def test_live_activity_selector_all_classes_and_reverse_pairs(self):
        import os
        import test_free_trade as native
        base = Path(os.environ.get("EQEMU_SOURCE", "E:/EQ_Local_Dev/akk-stack/code"))
        selector = native.body((base/"common/tasks.h").read_text(), "ActiveElements GetActiveElements(")
        rows = re.findall(r"\((98\d\d),([01]),(-?\d+),(\d+),3,2,1,", SQL)
        cases = []
        for task in range(9851, 9867):
            data = [(int(i), int(req), int(step)) for t,i,req,step in rows if int(t)==task]
            self.assertEqual([a[0] for a in data], [0,1] if task in (9854,9865) else [0])
            cases.append("check({" + ",".join("{%d,%d}" % (req,step) for _,req,step in data) + "});")
        native.FreeTradeTests.compile_run(self, r"""
#include <array>
#include <algorithm>
#include <cassert>
#include <limits>
#include <vector>
constexpr int MAXACTIVITIESPERTASK=20, ActivityCompleted=2;
struct ActiveElements { bool is_task_complete; std::vector<int> active; };
struct Data { int req_activity_id,step; bool optional=false; };
struct State { int activity_state=0; };
#ifdef _MSC_VER
#pragma warning(disable:4018)
#else
#pragma GCC diagnostic ignored "-Wsign-compare"
#endif
template<typename Td,typename Ts>
""" + selector + r"""
void check(std::vector<Data> data) {
 for(int first=0; first<int(data.size()); ++first) {
  std::vector<State> states(data.size());
  for(int n=0; n<int(data.size()); ++n) {
   auto result=GetActiveElements(data,states,data.size());
   int i=(first+n)%int(data.size());
   assert(!result.is_task_complete && result.active.size()==data.size()-n);
   assert(std::find(result.active.begin(),result.active.end(),i)!=result.active.end());
   states[i].activity_state=ActivityCompleted;
  }
  auto final_state=GetActiveElements(data,states,data.size());
  assert(final_state.is_task_complete && final_state.active.empty());
 }
}
int main(){
""" + "\n".join(cases) + "\n}")


    def test_merchant_and_alternate_sources(self):
        merchants = (ZONE/"zone.cpp").read_text()
        for start in ("void Zone::LoadNewMerchantData(", "void Zone::LoadMerchants("):
            method = merchants.split(start,1)[1].split("\n}",1)[0]
            self.assertIn("e.item == 19436", method)
            self.assertIn("e.merchantid == 99312", method)
        self.assertNotRegex(SQL, r"(?i)(DELETE FROM|UPDATE|INSERT INTO) (rule_values|character_\w+|merchantlist|spells_new)\b")
        self.assertIn("21623,'emeraldjungle',0,4220,240,31.13,0,300,1,2", SQL)
        self.assertEqual({int(x) for x in re.findall(
            r"\{\d+, \d+, \d+, \d+, \d+, (\d+), \d+\}", HEADER)},
            {4393,9052,9053,9054,60207,60208})
        for field in ("inventory", "character_data", "character_tasks", "completed_tasks"):
            self.assertNotRegex(SQL, rf"(?i)(DELETE FROM|UPDATE|INSERT INTO) {field}\b")


if __name__ == "__main__":
    unittest.main()
