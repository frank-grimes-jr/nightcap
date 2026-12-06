"""Compile actual melee eligibility, interruption, movement and stun source paths."""
from pathlib import Path
import subprocess
import unittest

import test_free_trade as native


def marked_block(source, marker):
    start=source.index(marker)
    brace=source.index('{',start)
    depth=1;end=brace+1
    while depth:
        depth+=(source[end]=='{')-(source[end]=='}');end+=1
    return source[start:end]


class DirectHealChanneling(unittest.TestCase):
    def fixture(self, baseline=False):
        attack=(native.CODE/'zone/attack.cpp').read_text()
        spells=(native.CODE/'zone/spells.cpp').read_text()
        helper=native.body(attack,'static bool IsMeleeProtectedDirectHeal(')
        if baseline:
            attack=subprocess.check_output(['git','show','8d63e14bd24650ae40e57011af263d163bcf8f17:server-mods/code/zone/attack.cpp'],cwd=native.ROOT,text=True)
            predicate='const bool protected_direct_heal = false; (void)protected_direct_heal; (void)attacker; (void)skill_used; (void)iBuffTic; (void)FromDamageShield;'
            bash=marked_block(attack,'if (IsCasting() && !EQ::ValueWithin(casting_spell_id, 859, 1023))')
            hit=marked_block(attack,'if (IsCasting()) { //shouldnt interrupt on regular spell damage')
        else:
            start=attack.index('const bool melee_disruption =')
            end=attack.index('IsMeleeProtectedDirectHeal(casting_spell_id);',start)+len('IsMeleeProtectedDirectHeal(casting_spell_id);')
            predicate=attack[start:end]
            bash=marked_block(attack,'if (IsCasting() && !protected_direct_heal && !EQ::ValueWithin')
            hit=marked_block(attack,'if (IsCasting() && !protected_direct_heal) { //shouldnt interrupt')
        start=spells.index('\t\tif\n\t\t(',spells.index('else // not bard, check movement'))
        channel=marked_block(spells[start:],spells[start:start+8])
        stun=native.body(spells,'void Mob::Stun(int duration)')
        fixture=(native.ROOT/'tools/tests/fixtures/direct_heal_channeling.cpp').read_text()
        for marker,text in [('HELPER',helper),('PREDICATE',predicate),('BASH',bash),('HIT',hit),('CHANNEL',channel),('STUN',stun),('BASELINE','true' if baseline else 'false')]:
            fixture=fixture.replace('// '+marker,text)
        return fixture

    def test_shipping_baseline_interrupts_the_same_heals(self):
        native.FreeTradeTests.compile_run(self,self.fixture(baseline=True))

    def test_candidate_melee_only_scope_and_retained_interruptions(self):
        native.FreeTradeTests.compile_run(self,self.fixture())

    def test_non_melee_casting_implementation_is_unchanged(self):
        # The patch must not silently replace movement, stun, silence, cancel or
        # healing-strength code while claiming only melee disruption changed.
        for path in ('zone/spells.cpp','zone/effects.cpp','zone/client_packet.cpp'):
            before=subprocess.check_output(['git','show','8d63e14bd24650ae40e57011af263d163bcf8f17:server-mods/code/'+path],cwd=native.ROOT)
            after=(native.CODE/path).read_bytes()
            self.assertEqual(before.replace(b'\r\n',b'\n'),after.replace(b'\r\n',b'\n'),path)


if __name__=='__main__':unittest.main()
