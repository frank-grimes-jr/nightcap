import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools'))
import personal_era_tasks as p


class TaskContract(unittest.TestCase):
    def setUp(self):
        self.before = json.loads((ROOT/'docs/quests/personal-era/task-fixture.json').read_bytes())

    def test_shape_and_no_rewards(self):
        after = p.plan(self.before)
        task = after['rows']['tasks'][0]
        self.assertEqual((task['type'], task['repeatable'], task['min_level'], task['max_level']), ('2','0','50','0'))
        for field in ('cash_reward','exp_reward','reward_points','reward_point_type','faction_reward','faction_amount'):
            self.assertEqual(task[field], '0')
        self.assertEqual(task['reward_id_list'], '')
        rows = after['rows']['task_activities']
        self.assertEqual([r['step'] for r in rows], ['0']*4+['1'])
        self.assertEqual([r['activitytype'] for r in rows], ['2']*4+['4'])
        self.assertEqual(rows[3]['npc_match_list'], '76007|72003')
        self.assertEqual(rows[3]['zones'], '72;76;186')
        self.assertEqual(rows[4]['zone_version'], '0')
        self.assertTrue(all(r['goalcount']=='1' and r['optional']=='0' and r['req_activity_id']=='-1' for r in rows))

    def test_every_reference_blocks_plan(self):
        for table in p.REFERENCES:
            before = copy.deepcopy(self.before)
            before['counts'][table] = 1
            with self.subTest(table=table), self.assertRaises(ValueError):
                p.plan(before)

    def test_velious_journal_is_separate_and_unrewarded(self):
        with self.assertRaises(ValueError):
            p.plan(self.before, 9841)
        self.before['scopes'] = p.scopes_for(9841)
        after = p.plan(self.before, 9841)
        task = after['rows']['tasks'][0]
        self.assertEqual([task[k] for k in ('id','title','type','min_level','max_level','repeatable')],
                         ['9841','The Road to Velious','2','60','0','0'])
        self.assertTrue(all(task[k] == '0' for k in ('cash_reward','exp_reward','reward_points','faction_reward')))
        self.assertEqual(task['reward_id_list'], '')
        self.assertIn("Then defeat Phara Dar in public Veeshan's Peak", task['description'])
        rows = after['rows']['task_activities']
        self.assertEqual([r['activityid'] for r in rows], ['0','1','2','3','4','5'])
        self.assertEqual([r['npc_match_list'] for r in rows], ['102112','89154','105153','86014|91093','108510','999220'])
        self.assertEqual([r['zones'] for r in rows], ['102','89','105','86;91','108','22'])
        self.assertEqual([r['zone_version'] for r in rows], ['-1']*4+['0','0'])
        self.assertEqual([r['step'] for r in rows], ['0']*4+['1','2'])
        self.assertEqual([r['activitytype'] for r in rows], ['2']*5+['4'])
        self.assertEqual(rows[4]['description_override'], 'Defeat Phara Dar')
        self.assertEqual(rows[5]['description_override'], 'Speak with The Ancient Chronicler')
        self.assertTrue(all(r['taskid']=='9841' and r['goalcount']=='1' and r['optional']=='0' and
                            r['req_activity_id']=='-1' and r['goalmethod']=='0' for r in rows))
        forward = p.migration(self.before, after, 9841)
        rollback = p.migration(after, self.before, 9841)
        self.assertNotIn('9840', forward + rollback)
        self.assertEqual(forward.count('INSERT INTO `'), 7)
        self.assertNotIn('DELETE FROM', forward)
        self.assertNotIn('npc_types', forward + rollback)
        for table, column in p.REFERENCES.items():
            for sql in [forward, rollback]:
                self.assertIn(f'FROM `{table}` WHERE `{column}`=9841 FOR UPDATE', sql)
            before = copy.deepcopy(self.before)
            before['counts'][table] = 1
            with self.assertRaises(ValueError):
                p.plan(before, 9841)
        after['rows']['tasks'][0]['id'] = '9840'
        with self.assertRaises(ValueError):
            p.migration(self.before, after, 9841)

    def test_velious_rejects_old_journal_and_wrong_peak_or_hail(self):
        self.before['scopes'] = p.scopes_for(9841)
        after = p.plan(self.before, 9841)
        stale = copy.deepcopy(after)
        rows = stale['rows']['task_activities']
        del rows[4]
        rows[4].update(activityid='4', step='1')
        with self.assertRaisesRegex(ValueError, 'occupied'):
            p.plan(stale, 9841)
        for left, right in [(self.before, stale), (stale, self.before)]:
            with self.assertRaisesRegex(ValueError, 'migration content'):
                p.migration(left, right, 9841)
        for index, changes in [(4, {'npc_match_list':'108048'}), (4, {'zone_version':'-1'}),
                               (4, {'step':'0'}), (4, {'optional':'1'}), (5, {'step':'1'})]:
            altered = copy.deepcopy(after)
            altered['rows']['task_activities'][index].update(changes)
            with self.subTest(index=index, changes=changes), self.assertRaisesRegex(ValueError, 'migration content'):
                p.migration(self.before, altered, 9841)

    def test_content_collision_and_partial_refuse(self):
        for table in p.SCOPES:
            before = copy.deepcopy(self.before)
            before['rows'][table] = [{}]
            with self.assertRaises(ValueError):
                p.plan(before)

    def test_inverse_retains_all_reference_guards(self):
        sql = p.migration(p.plan(self.before), self.before)
        for table, column in p.REFERENCES.items():
            self.assertIn(f'FROM `{table}` WHERE `{column}`=9840 FOR UPDATE', sql)
            self.assertNotIn(f'DELETE FROM `{table}`', sql)
        self.assertIn('BINARY CAST(`title` AS CHAR)', sql)
        self.assertLess(sql.index('DELETE FROM `task_activities`'), sql.index('DELETE FROM `tasks`'))

    def test_schema_and_transaction_guards(self):
        sql = p.migration(self.before, p.plan(self.before))
        self.assertIn('SERIALIZABLE', sql)
        self.assertIn('ROLLBACK; RESIGNAL', sql)
        self.assertIn('Schema column count drift tasks', sql)
        self.assertIn('Unexpected trigger tasks', sql)
        self.assertEqual(sql.count('INSERT INTO `'), 6)

    def test_lf_and_fresh_package(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)/'package'
            p.package(self.before, out)
            self.assertNotIn(b'\r', (out/'forward.sql').read_bytes())
            with self.assertRaises(FileExistsError):
                p.package(self.before, out)


if __name__ == '__main__':
    unittest.main()
