import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from pipeline import ROOT, audit, brief, load, main, observe, verify_trials


class Evidence(unittest.TestCase):
    def setUp(self):
        self.spec = load(ROOT / 'docs/qa/pipeline/requirements.json')
        self.receipts = load(ROOT / 'docs/qa/pipeline/evidence.json')
        self.review = {}
        self.events = []

    def report(self):
        return audit(self.spec, self.receipts, self.review, self.events)

    def test_intact(self):
        report = self.report()
        self.assertFalse(report['issues'])
        self.assertEqual(report['trials'], 1410)
        self.assertEqual(report['items']['DS-01']['player'], 'open')
        self.assertEqual(report['items']['DS-01']['review'], 'unverified')

    def test_past_release_is_not_the_current_checkout(self):
        row = self.report()['items']['SS-01']
        self.assertEqual(row['integrity'], 'matched')
        self.assertIn('server-mods/code/zone/advanced_loot_inventory.cpp', row['release_drift'])

    def test_history_keeps_regressions(self):
        report = self.report()
        case = report['items']['DS-01']
        event = {'id':'DS-01','date':'2026-12-21','build':case['build'],
                 'subject':case['subject'],'tester':'QA'}
        for note,status in [('one','fail'),('two','fail'),('three','pass')]:
            observe(report,self.events,dict(event,note=note,outcome=status))
        row = self.report()['items']['DS-01']
        self.assertEqual((row['failures'],row['attempts'],row['player']), (2,3,'pass'))

    def test_invalid_ids_and_missing_evidence(self):
        self.spec['criteria'].append(self.spec['criteria'][0])
        with self.assertRaises(ValueError):
            self.report()
        self.spec['criteria'].pop()
        del self.receipts['DS-01']
        self.assertTrue(self.report()['issues'])

    def test_stale_input(self):
        for field in ('source', 'test', 'revision', 'client', 'cache', 'fixture'):
            with self.subTest(field=field):
                pin = self.receipts['DS-01']['pins']
                original = pin[field]
                pin[field] = 'a' * 64
                self.assertIn(field, str(self.report()['issues']))
                pin[field] = original

    def test_changed_spec(self):
        self.spec['criteria'][0]['expect'] = 'Different outcome'
        self.assertIn('contract', str(self.report()['issues']))

    def test_skip_is_not_pass(self):
        self.receipts['DS-01']['result'] = 'skipped'
        report = self.report()
        self.assertTrue(report['issues'])
        self.assertEqual(report['items']['DS-01']['automation'], 'skipped')

    def test_independent_current_target(self):
        items = self.report()['items']
        current = {k:{'build':r['build'], 'pins':dict(r['pins'])} for k,r in items.items()}
        self.assertFalse(audit(self.spec,self.receipts,{},[],current)['issues'])
        current['DS-01']['pins']['cache'] = 'wrong'
        current['DS-02']['pins']['client'] = 'wrong'
        current['CA-01']['build'] = 'wrong'
        drift = audit(self.spec,self.receipts,{},[],current)
        self.assertEqual(3, len(drift['issues']))
        self.assertEqual('stale',drift['items']['DS-01']['automation'])

    def test_review_brief_excludes_conclusions(self):
        result = brief(self.report()['items']['VP-01'])
        self.assertNotIn('summary', result['inputs'])
        self.assertNotIn('basis', result)
        self.assertNotIn('assessment', result)
        self.assertIn('trials',result['inputs'])
        self.assertTrue((ROOT/result['profile']).is_file())

    def test_old_subject_never_approves_new_case(self):
        self.events.append({'id':'DS-01','subject':'retired','outcome':'pass'})
        result = self.report()
        self.assertEqual(result['archived_observations'],1)
        self.assertEqual(result['items']['DS-01']['player'],'open')

    def test_different_review_subject(self):
        self.review['DS-01'] = {'role': 'inventory', 'result': 'pass', 'subject': 'a'*64,
                                'basis': 'other evidence', 'date': '2026-12-21'}
        with self.assertRaises(ValueError):
            self.report()

    def test_observation_replay_and_invalid_inputs(self):
        report = self.report()
        row = report['items']['DS-01']
        event = {'id':'DS-01', 'subject':row['subject'], 'build':row['build'],
                 'date':'2026-12-21', 'tester':'QA', 'outcome':'blocked', 'note':'No eligible drop.'}
        observe(report, self.events, event)
        self.assertEqual(self.report()['items']['DS-01']['player'], 'blocked')
        for patch in ({}, {'subject':'old'}, {'outcome':'approved'}, {'date':'2023-01-01'},
                      {'date':'2999-10-01'}, {'build':'other'}, {'tester':' '}, {'id':'MCP-01'}):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                observe(report, self.events, event | patch)

    def test_path_escape(self):
        self.spec['criteria'][0]['test'] = '../outside'
        with self.assertRaises(ValueError):
            self.report()

    def test_trial_mutations(self):
        q = ROOT / 'docs/qa/kunark'
        with tempfile.TemporaryDirectory() as tmp:
            rows = (q / 'step-trials.csv').read_text().splitlines()
            trial = Path(tmp) / 'sample.csv'
            for mutated in (rows[:-1], rows+[rows[1]], rows[:2]+rows[1:2]+rows[3:]):
                trial.write_text('\n'.join(mutated)+'\n')
                with self.assertRaises(ValueError):
                    verify_trials(q / 'step-plans.csv', trial)

    def test_atomic_private_import_and_replay(self):
        row = self.report()['items']['DS-01']
        event = {'id':'DS-01', 'subject':row['subject'], 'build':row['build'],
                 'date':'2026-12-21','tester':'synthetic','outcome':'blocked','note':'Training case.'}
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for name, data in [('requirements',self.spec),('evidence',self.receipts),
                               ('reviews',{}),('observations',[])]:
                (folder/(name+'.json')).write_text(json.dumps(data))
            events = folder/'observations.json'
            batch = folder/'batch.json'
            with patch('pipeline.DATA',folder), patch('sys.argv',['qa','import','--file',str(batch)]):
                batch.write_text(json.dumps([event, event | {'build':'stale'}]))
                with self.assertRaises(ValueError):
                    main()
                self.assertEqual(load(events),[])
                batch.write_text(json.dumps([event]))
                self.assertEqual(main(),0)
                with self.assertRaises(ValueError):
                    main()
                self.assertEqual(load(events),[event])

    def test_malformed_and_wrong_outcomes(self):
        for bad in ('approved','',None):
            self.receipts['DS-01']['result'] = bad
            with self.assertRaises(ValueError):
                self.report()
        self.receipts['DS-01']['result'] = 'pass'
        self.receipts['ORPHAN-01'] = self.receipts['DS-01']
        with self.assertRaises(ValueError):
            self.report()

if __name__ == '__main__':
    unittest.main()
