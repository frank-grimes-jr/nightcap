"""Compile actual XP/AA callers with controlled progression-service responses.

These are caller integration tests. Credential persistence, release-era policy,
GM exemptions and cache lifecycle belong to the progression module's tests.
"""
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]


def xp_cases():
    import test_level_aa_integration as integration
    harness = integration.h
    harness.CASES = r'''
void scaled() {
 reset();rules["AA:LevelBasedPointsPerLevel"]=20;rules["AA:PassiveExpPercent"]=10;
 rules["AA:ExpPerPoint"]=1000000;rules["Character:ExpMultiplier"]=1;
 rules["Character:MaxExpLevel"]=65;NightcapProgression::test_level_cap=50;
}
Client at(int level) {Client c;c.level=level;c.m_pp.exp=c.GetEXPForLevel(level);return c;}
int main() {
 scaled();Client c=at(50);uint64 span=c.GetEXPForLevel(51)-c.GetEXP();
 c.AddEXP(Quest,span+1);
 check(c.GetLevel()==50 && c.GetEXP()==c.GetEXPForLevel(51),"personal cap blocks next level under a higher server cap");
 check(c.GetAAPoints()==2,"capped character retains passive AA");
 scaled();c=at(49);c.AddEXP(Quest,c.GetEXPForLevel(55)-c.GetEXP());
 check(c.GetLevel()==50 && c.GetEXP()==c.GetEXPForLevel(51),"multi-level award cannot cross personal cap");
 scaled();c=at(49);const uint64 multi=c.GetEXPForLevel(55)-c.GetEXP();
 const auto personal_award=c.CalculateLevelBasedAAExp(multi,multi);
 rules["Character:MaxExpLevel"]=50;NightcapProgression::test_level_cap=0;
 check(c.CalculateLevelBasedAAExp(multi,multi)==personal_award,"AA crossing-span integration uses the same effective personal cap");
 scaled();NightcapProgression::test_level_cap=60;c=at(50);
 c.AddEXP(Quest,c.GetEXPForLevel(51)-c.GetEXP());
 check(c.GetLevel()==51,"committed progression can admit next level");
 scaled();NightcapProgression::test_level_cap=60;rules["Character:MaxExpLevel"]=50;c=at(50);
 c.AddEXP(Quest,c.GetEXPForLevel(51)-c.GetEXP()+1);
 check(c.GetLevel()==50,"personal entitlement cannot exceed existing server cap");
 // A failed credential read may lower an effective cap. Never use it to erase
 // existing above-cap progress; genuine losses and resurrection still work.
 scaled();c=at(60);const uint64 saved=c.GetEXP()+12345;c.m_pp.exp=saved;
 c.SetEXP(Quest,saved+100000,1000000);
 check(c.GetLevel()==60 && c.GetEXP()==saved && c.GetAAPoints()==1,"above-cap normal gains freeze while earned XP and AA survive");
 c.SetEXP(Death,c.GetEXPForLevel(60)-1,c.GetAAXP());
 check(c.GetLevel()==59 && c.GetEXP()==c.GetEXPForLevel(60)-1,"genuine death loss above cap retains normal delevel behavior");
 c.SetEXP(Quest,saved,c.GetAAXP(),true);
 check(c.GetLevel()==60 && c.GetEXP()==saved,"resurrection above cap restores legitimate XP and level");
 scaled();c=at(60);c.m_pp.exp=c.GetEXPForLevel(61);
 const uint64 full_bar=c.GetEXP();c.SetEXP(Quest,full_bar+1,c.GetAAXP());
 check(c.GetLevel()==60 && c.GetEXP()==full_bar,"full saved above-cap bar does not level on a frozen award");
 scaled();c=at(50);c.SetAAExperiencePercent(100);c.m_pp.expAA=123456;
 c.AddEXP(Quest,c.GetEXPForLevel(51)-c.GetEXP());
 check(c.GetLevel()==50 && c.GetEXP()==c.GetEXPForLevel(50) && c.GetAAPoints()==20 && c.GetAAXP()==123456,"focused AA remains level-independent at personal cap");
 scaled();c=at(1);c.AddEXP(Quest,1000);
 check(c.GetLevel()==2 && c.GetAAPoints()==2,"level-one permitted AA earning remains unchanged");
 std::cout<<checks<<" personal-era XP integration checks, "<<failures<<" failures\n";
 return failures?1:0;
}
'''
    sys.argv = [sys.argv[0]]
    harness.main()


def aa_cases():
    from verify_aa_tbs_native import STUBS, method
    from test_aa_availability import execute
    source = (ROOT / 'server-mods/code/zone/aa.cpp').read_text(encoding='utf8')
    execute(STUBS + '\n' + method(source, 'bool Mob::CanUseAlternateAdvancementRank(') + r'''
int main() {
 Client c;unsigned checked=0;
 for(const auto& p:NightcapAA::Ranks) {
  AA::Ability a;a.id=p.ability_id;a.classes=6;
  AA::Rank r;r.id=p.rank_id;r.current_value=p.ordinal;r.expansion=p.expansion;r.base_ability=&a;
  c.level=p.level;c.mask=2;NightcapProgression::test_allows_aa=true;
  assert(c.CanUseAlternateAdvancementRank(&r));
  NightcapProgression::test_allows_aa=false;
  assert(!c.CanUseAlternateAdvancementRank(&r));
  NightcapProgression::test_allows_aa=true;c.mask=8;
  assert(!c.CanUseAlternateAdvancementRank(&r));
  c.mask=2;if(p.level>1){c.level=1;assert(!c.CanUseAlternateAdvancementRank(&r));}
  c.level=p.level;++r.current_value;assert(!c.CanUseAlternateAdvancementRank(&r));
  ++checked;
 }
 // This client-only feature must not gate NPC or bot advancement.
 const auto p=NightcapAA::Ranks[0];AA::Ability a;a.id=p.ability_id;a.classes=2;
 AA::Rank r;r.id=p.rank_id;r.current_value=p.ordinal;r.expansion=p.expansion;r.base_ability=&a;
 c.client=false;NightcapProgression::test_allows_aa=false;
 assert(c.CanUseAlternateAdvancementRank(&r));
 std::cout<<checked<<" curated ranks checked through actual eligibility method\n";
}
''')


class PersonalEraIntegration(unittest.TestCase):
    def test_actual_xp_callers(self):
        subprocess.run([sys.executable, str(Path(__file__).resolve()), '--xp'], check=True)

    def test_actual_aa_eligibility(self):
        subprocess.run([sys.executable, str(Path(__file__).resolve()), '--aa'], check=True)


if __name__ == '__main__':
    if '--xp' in sys.argv:
        xp_cases()
    elif '--aa' in sys.argv:
        aa_cases()
    else:
        unittest.main()
