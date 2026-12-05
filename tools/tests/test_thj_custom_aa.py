import json
from pathlib import Path
import sys
import unittest
import test_free_trade as native

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
import thj_aa_client as client
import thj_custom_aa as aa


class CustomAATest(unittest.TestCase):
    def test_riposte_dispatch_on_mixed_monk_builds(self):
        source = (TOOLS.parent/"server-mods/code/zone/attack.cpp").read_text(encoding="utf-8")
        method = source[source.index("void Mob::DoRiposte("):source.index("void Mob::ApplyMeleeDamageMods(")]
        native.FreeTradeTests.compile_run(self, r"""
#include <cassert>
#include <initializer_list>
using int32 = int;
#define LogCombat(...) ((void)0)
enum { CANT_SEE_TARGET };
namespace Chat { enum { TooFarAway }; }
namespace Class { enum { Monk }; }
namespace EQ { namespace invslot { enum { slotPrimary }; } namespace skills { enum { SkillBash=10 }; } }
namespace SBIndex { enum { DOUBLE_RIPOSTE_CHANCE, DOUBLE_RIPOSTE_SKILL_ATK_CHANCE, DOUBLE_RIPOSTE_SKILL }; }
struct Zone { struct Rand { int roll=1; bool Roll(int chance) {return roll<=chance;} } random; } fixture;
auto *zone=&fixture;
struct Mob {
    struct Bonuses { int DoubleRiposte=0; int GiveDoubleRiposte[3]={}; } aabonuses, spellbonuses, itembonuses;
    bool monk=false, facing=true; int bash=0, kick=0, attacks=0;
    bool IsFacingMob(Mob*) const {return facing;} bool HasDied() const {return false;}
    bool HasCombatClass(int) const {return monk;} bool IsClient() const {return true;}
    void MessageString(int,int){} Mob* CastToClient(){return this;}
    void Attack(Mob*,int,bool){++attacks;}
    void MonkSpecialAttack(Mob*,int skill){assert(skill!=10);++kick;}
    void DoClassAttacks(Mob*,int skill,bool riposte){assert(skill==10 && riposte);++bash;}
    void DoRiposte(Mob*);
};
""" + method + r"""
int main(){
    Mob attacker, defender;
    defender.aabonuses.GiveDoubleRiposte[2]=10;
    for(bool monk : {false,true}){
        defender.monk=monk;
        for(int chance : {20,35,50}){
            defender.aabonuses.GiveDoubleRiposte[1]=chance;
            int previous=defender.bash;
            zone->random.roll=chance; attacker.DoRiposte(&defender);
            zone->random.roll=chance+1; attacker.DoRiposte(&defender);
            assert(defender.bash==previous+1 && defender.kick==0);
        }
    }
    defender.aabonuses.GiveDoubleRiposte[2]=21;
    zone->random.roll=1; attacker.DoRiposte(&defender); assert(defender.kick==1);
    defender.facing=false; attacker.DoRiposte(&defender); assert(defender.kick==1);
}
""")

    def test_catalog_identity_price_chain_and_native_effects(self):
        data = aa.catalog()
        families = {a["id"]: a for a in data["aa_ability"]}
        ranks = {r["id"]: r for r in data["aa_ranks"]}
        self.assertEqual(len(families), 5)
        self.assertEqual(len(ranks), 11)
        self.assertEqual(len({r["title_sid"] for r in ranks.values()}), 5)
        for family, prices in {17785: [0], 17786: [5]*5, 16001: [0], 30203: [0], 30204: [3,6,9]}.items():
            current = families[family]["first_rank_id"]
            previous = -1
            for cost in prices:
                rank = ranks[current]
                self.assertLess(current, 50000)
                self.assertEqual((cost,previous), (rank["cost"],rank["prev_id"]))
                previous, current = current, rank["next_id"]
            self.assertEqual(-1, current)
        self.assertEqual(families[30204]["classes"], 5)
        self.assertEqual(families[30203]["classes"], 128)
        effects = data["aa_rank_effects"]
        self.assertEqual([(r["base1"], r["base2"]) for r in effects if r["effect_id"]==224],
                         [(20,10),(35,10),(50,10)])
        self.assertEqual([(r["base1"], r["base2"]) for r in effects if r["effect_id"]==185], [(10,-1)])
        self.assertEqual(json.loads(aa.CATALOG.read_text()), data)
        self.assertEqual((aa.RELEASE/"custom-forward.sql").read_text(), aa.install(data))

    def test_strings_preserve_other_rows_and_refuse_duplicate_or_occupied_identifiers(self):
        titles = b"119^1^Finishing Blow^0\r\n71234^4^unrelated\n"
        rows = b"".join(f"{sid}^4^Old text^0\r\n".encode() for sid in client.DESCRIPTIONS)
        result = client.strings(titles + rows)
        self.assertTrue(result.startswith(titles))
        self.assertEqual(result, client.strings(result))
        self.assertIn(b"50014^1^Troubadour's Weapon Mastery\r\n", result)
        for damaged in (rows + rows, rows + b"50011^1^Other ability\n", titles):
            with self.assertRaises(ValueError):
                client.strings(damaged)

    def test_spell_patch_preserves_bytes_and_requires_two_matching_rows(self):
        def spell(number):
            fields = [b"0"] * 237
            fields[:2] = [number, b"Volatile Mana Blaze"]
            fields[16:18] = [b"3", b"10"]
            return b"^".join(fields)
        raw = b"unrelated\n" + spell(b"11069") + b"\r\n" + spell(b"11070")
        expected = raw.replace(b"^3^10^", b"^4^10^")
        self.assertEqual(client.spells(raw), expected)
        self.assertEqual(client.spells(expected), expected)
        for damaged in (raw.replace(b"11069", b"11070"), raw.replace(b"^3^10^", b"^5^10^")):
            with self.assertRaises(ValueError):
                client.spells(damaged)


if __name__ == "__main__":
    unittest.main()
