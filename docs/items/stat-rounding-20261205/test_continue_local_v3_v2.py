"""Offline second-continuation lifecycle and exact native market-anchor guards."""
import copy
import json
from pathlib import Path
import tempfile
import types
import unittest

import continue_local_v3_v2 as subject
import verify_local_v3_continued_v2 as verifier
from test_continue_local_v3 import FakeRuntime


class LifecycleTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup);self.stage=Path(temp.name)
        (self.stage/'locked-boot.json').write_text('{}')
        (self.stage/'startup-ready.json').write_text('old boot')
        (self.stage/'continuation-terminal.json').write_text('old failure')
        self.rt=FakeRuntime(self.stage);self.rt.market_value=list(subject.MARKET)
        self.prepared={'image':'candidate','items':dict(self.rt.after_items),'baseline':{'config_sha256':'original'}}
        self.policy=types.SimpleNamespace(verify=lambda sql,state:self.rt.after_items,ids=[1,2])
        self.release=types.SimpleNamespace(verify=lambda *a,**kw:(self.rt.event('verify_closed' if kw.get('closed') else 'verify_open'),{'started':'fresh'})[1])
    def execute(self):
        return subject.continue_release(self.rt,self.policy,self.release,self.prepared,{'source':'exact'},stopped=lambda *a:{'identity':'stopped'})
    def test_success_current_state_no_select_or_sql_and_old_receipts_preserved(self):
        self.execute()
        self.assertEqual(self.rt.selected_image,'candidate')
        self.assertEqual((self.stage/'startup-ready.json').read_text(),'old boot')
        self.assertEqual((self.stage/'continuation-terminal.json').read_text(),'old failure')
        self.assertEqual(subject.read(self.stage/'continuation-v2-terminal.json')['status'],'PASS')
        events=self.rt.events
        for left,right in (('backup','expiry:continuation-v2-'),('expiry:continuation-v2-','start'),
                           ('verify_closed','verify_market'),('verify_market','restore_boot'),('restore_boot','open')):
            self.assertLess(events.index(left),events.index(right))
        self.assertFalse(any(e in events for e in ('apply','select','restore_players')))
    def test_after_items_or_exact_held_market_drift_prevents_intent(self):
        for kind in ('items','market'):
            with self.subTest(kind=kind):
                before_items=dict(self.rt.after_items);before_market=list(self.rt.market_value)
                if kind=='items':self.rt.after_items['outside_sha256']='drift'
                else:self.rt.market_value[2]='61'
                with self.assertRaises(AssertionError):self.execute()
                self.assertFalse((self.stage/'continuation-v2-manifest.json').exists())
                self.assertNotIn('backup',self.rt.events)
                self.rt.after_items=before_items;self.rt.market_value=before_market
    def test_pre_open_failure_holds_without_replay(self):
        self.rt.fail='verify_market'
        with self.assertRaises(RuntimeError):self.execute()
        self.assertNotIn('open',self.rt.events);self.assertIn(('hold',True),self.rt.events)
        terminal=subject.read(self.stage/'continuation-v2-terminal.json')
        self.assertEqual(terminal['status'],'FAILED');self.assertFalse(terminal['replay_permitted'])
    def test_post_open_failure_never_stops_current_players(self):
        self.rt.fail='verify_open'
        with self.assertRaises(RuntimeError):self.execute()
        self.assertIn(('hold',False),self.rt.events)
        self.assertTrue(subject.read(self.stage/'continuation-v2-terminal.json')['opening_attempted'])
    def test_exclusive_manifest_prevents_second_execution(self):
        (self.stage/'continuation-v2-manifest.json').write_text('{}')
        with self.assertRaises(FileExistsError):self.execute()
        self.assertNotIn('backup',self.rt.events)
    def test_resolution_requires_both_old_failures_and_exact_new_terminal(self):
        self.execute()
        for name in ('continuation-v2-startup-ready.json','continuation-v2-market-world-start.json',
                     'continuation-v2-native-expiry.json'):(self.stage/name).write_text('{}')
        auth=lambda stage:({'source':'exact'},self.prepared)
        resolved=verifier.resolution_gate(self.stage,auth)
        self.assertEqual(resolved['native_user_probe_sha256'],subject.sha(Path(subject.native_world_probe.__file__)))
        terminal=subject.read(self.stage/'continuation-v2-terminal.json')
        for key in ('status','manifest_sha256','resolves_held_sha256','resolves_failed_continuation_sha256'):
            (self.stage/'continuation-v2-terminal.json').write_text(json.dumps(dict(terminal,**{key:'wrong'})))
            with self.subTest(key=key),self.assertRaises(AssertionError):verifier.resolution_gate(self.stage,auth)
    def test_real_pinned_package_offline(self):
        if not subject.STAGE.exists():self.skipTest('Retained package unavailable')
        if any((subject.STAGE/name).exists() for name in subject.ABSENT):self.skipTest('Attempt advanced')
        m,p=subject.package_gate(subject.STAGE)
        self.assertEqual(p['image'],subject.first.CANDIDATE)


class MarketTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup);self.stage=Path(temp.name)
        (self.stage/'continuation-v2-startup-ready.json').write_text(json.dumps({'container':'same','image':'candidate','started':'new-start'}))
        (self.stage/'startup-ready.json').write_text(json.dumps({'container':'old','image':'candidate','started':'old-start'}))
        self.calls=[]
        anchor=lambda start,evidence,pin:dict(world_started='exact-native-start',pid=evidence['pid'])
        self.Runtime=subject.runtime_class(object,types.SimpleNamespace(anchor=anchor),
            lambda before,start:self.calls.append((before,start)) or {'unchanged_market_guards':True})
        self.rt=self.Runtime();self.rt.stage=self.stage;self.rt.selected_image='candidate'
        self.rt.m={'baseline':{'binaries':{'world':'pinned-world'}}}
        self.state=dict(Id='same',Image='candidate',Config={'Image':'candidate'},RestartCount=0,
            State=dict(StartedAt='new-start',Running=True,ExitCode=0,Restarting=False,OOMKilled=False,Health={'Status':'healthy'}))
        self.rt.state=lambda:copy.deepcopy(self.state)
        self.rt.world_start_evidence=lambda container:{'pid':42}
        self.receipts={};self.rt.save=lambda name,data:self.receipts.setdefault(name,data)
    def test_current_receipt_exact_anchor_and_original_market_called(self):
        result=self.rt.verify_market(subject.MARKET,'new-start')
        self.assertEqual(self.calls,[(subject.MARKET,'exact-native-start')])
        self.assertIn('continuation-v2-market-world-start.json',self.receipts)
        self.assertTrue(result['unchanged_market_guards'])
    def test_old_boot_or_world_generation_change_rejected(self):
        with self.assertRaises(AssertionError):self.rt.verify_market(subject.MARKET,'old-start')
        proof=iter([{'pid':42},{'pid':43}]);self.rt.world_start_evidence=lambda container:next(proof)
        with self.assertRaises(AssertionError):self.rt.verify_market(subject.MARKET,'new-start')


if __name__=='__main__':unittest.main()
