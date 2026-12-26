import copy
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from personal_era_policy import CONFIG, HEADER, check_release, generate, validate


class PersonalEraPolicy(unittest.TestCase):
    def setUp(self):
        self.policy = json.loads(CONFIG.read_text(encoding='utf8'))

    def test_current_permission_baseline_and_generation(self):
        validate(self.policy)
        self.assertEqual(len(self.policy['spells']), 1308)
        self.assertEqual(len(self.policy['aa_ranks']), 2112)
        self.assertEqual(HEADER.read_text(encoding='utf8'), generate(self.policy))
        check_release(self.policy, 0, 50)

    def test_no_unreviewed_future_release_or_cap(self):
        for era in (-1, 3, 6, 99):
            with self.subTest(era=era), self.assertRaises(ValueError):
                check_release(self.policy, era)
        with self.assertRaises(ValueError):
            check_release(self.policy, 0, 60)
        check_release(self.policy, 1, 60)
        check_release(self.policy, 2, 60)
        with self.assertRaises(ValueError):
            check_release(self.policy, 2, 65)
        with self.assertRaises(ValueError):
            check_release(self.policy, 1, 50)
        self.policy['eras'][1]['credential'] = 0
        with self.assertRaises(ValueError):
            validate(self.policy)

    def test_no_silent_removal_addition_or_reclassification(self):
        for field in ('spells', 'aa_ranks'):
            for mutation in ('remove', 'add', 'duplicate', 'reclassify'):
                policy = copy.deepcopy(self.policy)
                if mutation == 'remove':
                    policy[field].pop()
                elif mutation == 'add':
                    policy[field].append(dict(id=999999, first_era=0, kind='normal-compatibility', evidence='invented'))
                elif mutation == 'duplicate':
                    policy[field].append(policy[field][-1])
                else:
                    policy[field][0]['first_era'] = 1
                with self.subTest(field=field, mutation=mutation), self.assertRaises(ValueError):
                    validate(policy)

    def test_source_drift_rejects_manifest(self):
        self.policy['sources'][0]['sha256'] = '0' * 64
        with self.assertRaises(ValueError):
            validate(self.policy)

    def test_native_policy_global_ceiling_and_unknown_id_denial(self):
        from test_multiclass_spell_access import SpellAccess
        native = HEADER.read_text(encoding='utf8').replace('#pragma once', '')
        SpellAccess.compile_and_run(self, '#include <cassert>\n' + native + r'''
int main() {
 using namespace NightcapPersonalEra;
 for(int global=0;global<25;++global) for(int earned=0;earned<25;++earned) {
  const auto era=EffectiveEra(global,earned);
  assert(era==std::min({global,earned,2}));
 }
 assert(IsUnlockTask(9840) && IsUnlockTask(9841) && !IsUnlockTask(9842));
 assert(EffectiveEra(-1,2)==0 && EffectiveEra(2,-1)==0);
 assert(EffectiveEra(0,1)==0 && EffectiveEra(1,0)==0 && EffectiveEra(1,1)==1);
 assert(LevelCap(0)==50 && LevelCap(1)==60 && LevelCap(2)==60);
 for(const auto &row:Spells) assert(RequiredSpellEra(row.id)==0);
 for(const auto &row:AARanks) assert(RequiredAAEra(row.id)==0);
 assert(RequiredSpellEra(0)==-1 && RequiredSpellEra(999999)==-1);
 assert(RequiredSpellEra(44381)==0 && RequiredSpellEra(44382)==0);
 assert(RequiredSpellEra(44383)==-1);
 assert(RequiredAAEra(-1)==-1 && RequiredAAEra(999999)==-1);
}
''')


if __name__ == '__main__':
    unittest.main()
