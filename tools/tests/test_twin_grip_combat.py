"""Run the actual Twin Grip entitlement, hand timers, pairing and offhand roll."""
import unittest

import test_free_trade as native


class TwinGripCombat(unittest.TestCase):
    def test_pair_timers_and_all_dual_wield_rolls(self):
        methods = []
        for name, signatures in (
            ('aa', ['bool Client::HasBerserkerTwinGrip(']),
            ('inventory', ['bool Client::CanUseTwinGripWeapon(']),
            ('mob', ['bool Client::IsBerserkerTwinGripEquipped(', 'bool Mob::CanThisClassDualWield(']),
            ('attack', ['void Client::SetAttackTimer(', 'bool Client::CheckDualWield(',
                        'EQ::skills::SkillType Mob::AttackAnimation(']),
        ):
            source = (native.CODE / f'zone/{name}.cpp').read_text(encoding='utf-8')
            methods.extend(native.body(source, signature) for signature in signatures)
        fixture = (native.ROOT / 'tools/tests/fixtures/twin_grip_combat.cpp').read_text()
        native.FreeTradeTests.compile_run(self, fixture.replace('// NATIVE METHODS', '\n'.join(methods)))


if __name__ == '__main__':
    unittest.main()
