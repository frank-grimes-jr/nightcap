import unittest
from pathlib import Path
from unittest.mock import patch

import successor_build as subject


class SuccessorInputs(unittest.TestCase):
    def config(self):
        paths = ['/retained/attack.cpp.o'] + ['/retained/unit'+str(i)+'.o' for i in range(143)]
        return dict(inputs={p:'pin' for p in paths}, link=['clang++',*paths,'-o','old-zone'],
                    extra_sources={}, zone=Path('old-zone'))

    def test_exactly_one_successor_object_and_other_143_preserved(self):
        original = self.config()
        retained = {p:h for p,h in original['inputs'].items() if not p.endswith('/attack.cpp.o')}
        with patch.object(subject,'legacy_inputs',return_value=original), patch.object(subject.build,'check_inputs') as guard:
            result = subject.production_inputs()
        self.assertEqual(guard.call_count,1)
        self.assertEqual(len(guard.call_args.args[0]),6)
        self.assertEqual({p:h for p,h in result['inputs'].items() if Path(p).name != 'attack.cpp.o'},retained)
        self.assertEqual(len(result['inputs']),144)
        self.assertEqual(result['predecessor'],subject.DIRECT)
        self.assertEqual(subject.build.EXPECTED['production'],subject.EXPECTED['production'])

    def test_predecessor_reader_failure_restores_successor_identity(self):
        with patch.object(subject,'legacy_inputs',side_effect=RuntimeError('drift')):
            with self.assertRaisesRegex(RuntimeError,'drift'):
                subject.production_inputs()
        self.assertEqual(subject.build.EXPECTED['production'],subject.EXPECTED['production'])

    def test_ambiguous_combat_input_refused(self):
        config = self.config()
        config['inputs']['/other/attack.cpp.o']='pin'
        with patch.object(subject,'legacy_inputs',return_value=config),patch.object(subject.build,'check_inputs'):
            with self.assertRaisesRegex(RuntimeError,'exactly one'):
                subject.production_inputs()

    def test_no_local_or_old_baseline_object_continuation(self):
        for payload in [dict(target='local',verified_baseline=False),dict(target='production',verified_baseline=True)]:
            with self.assertRaisesRegex(RuntimeError,'fresh production'):
                subject.native_build(payload)


if __name__=='__main__':
    unittest.main()
