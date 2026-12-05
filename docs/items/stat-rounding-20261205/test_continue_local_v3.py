"""Offline continuation tests; no Docker, network, or existing DB access."""
import ast
import contextlib
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
import types
import unittest
from unittest import mock

import continue_local_v3 as subject
import verify_local_v3_continued as continued_verify


OLD = 'sha256:'+'a'*64
NEW = 'sha256:'+'b'*64


def compose(eol=b'\n'):
    return eol.join((b'name: test', b'services:', b'  mariadb:', b'    image: mariadb:stable',
        b'  eqemu-server:', b'    image: '+OLD.encode(), b'    environment:', b'      KEEP: value',
        b'  ftp-quests:', b'    image: ftp:stable', b'volumes:', b'  keep:', b''))


class PointerTests(unittest.TestCase):
    def test_three_services_preserve_all_other_bytes_and_line_endings(self):
        for eol in (b'\n', b'\r\n'):
            with self.subTest(eol=eol):
                before = compose(eol)
                after = subject.game_pointer(before, OLD, NEW)
                self.assertEqual(after, before.replace(OLD.encode(), NEW.encode()))

    def test_reject_duplicate_or_missing_service_image_and_wrong_preimage(self):
        wrong = (
            compose().replace(b'  eqemu-server:', b'  different:'),
            compose()+b'  eqemu-server:\n    image: '+OLD.encode()+b'\n',
            compose().replace(b'    environment:', b'    image: duplicate\n    environment:'),
            compose().replace(OLD.encode(), b'wrong'),
            compose().replace(b'    image: mariadb:stable', b'    image: '+OLD.encode()),
        )
        for raw in wrong:
            with self.subTest(raw=raw), self.assertRaises(AssertionError):
                subject.game_pointer(raw, OLD, NEW)

    def test_actual_retained_atomic_pointer_matches_expected(self):
        # Execute only the retained pure filesystem function, without importing
        # any operator module or triggering its top-level environment routing.
        path = subject.ROOT/'docs/releases/classic-qa-20261127/ops/release.py'
        tree = ast.parse(path.read_text(encoding='utf8'))
        node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'atomic_pointer')
        with tempfile.TemporaryDirectory(dir=subject.ROOT/'artifacts', prefix='continuation-pointer-test-') as folder:
            pointer = Path(folder)/'compose.yml'
            for eol in (b'\n', b'\r\n'):
                pointer.write_bytes(compose(eol))
                namespace = dict(PTR=pointer, LOCAL=True, re=re, os=os, tempfile=tempfile, Path=Path)
                exec(compile(ast.Module(body=[node], type_ignores=[]), str(path), 'exec'), namespace)
                namespace['atomic_pointer'](OLD, NEW)
                self.assertEqual(pointer.read_bytes(), subject.game_pointer(compose(eol), OLD, NEW))

    def test_selector_uses_atomic_directly_not_broken_adapter(self):
        with tempfile.TemporaryDirectory() as folder:
            pointer = Path(folder)/'compose.yml';pointer.write_bytes(compose())
            events=[]
            def atomic(old, new):
                events.append('atomic');pointer.write_bytes(pointer.read_bytes().replace(old.encode(), new.encode()))
            ops=types.SimpleNamespace(PTR=pointer, atomic_pointer=atomic)
            rt=types.SimpleNamespace(assert_stopped=lambda:events.append('stopped'), rt=types.SimpleNamespace(ops=ops),
                m={'image_selector':{'publication_key':str(pointer),'before_sha256':subject.sha(pointer)},'baseline_image_ref':OLD},
                save=lambda name,data:events.append((name,data)))
            subject.select_game(rt, {'image':NEW})
            self.assertEqual(rt.selected_image, NEW)
            self.assertEqual(events[:2], ['stopped','atomic'])
            self.assertEqual(events[2][0], 'image-selected.json')


class FakeRuntime:
    def __init__(self, stage):
        self.stage=stage;self.events=[];self.fail=None;self.opened=False;self.running=False
        self.saved_value={'player_hashes':'current'};self.market_value=['exact','current']
        self.after_items={'records':3,'changed':2,'outside_sha256':'original-outside'}
    def event(self, name):
        self.events.append(name)
        if self.fail==name:raise RuntimeError(name)
    def save(self,name,data):
        self.event('save:'+name)
        with (self.stage/name).open('x',encoding='utf8') as f:json.dump(data,f)
    def check_locks(self):self.event('locks')
    def storage(self):self.event('storage')
    def sql(self,query):raise AssertionError('Unexpected raw query')
    def contract(self,state):self.event('contract:'+state)
    def saved(self):self.event('saved');return copy.deepcopy(self.saved_value)
    def market(self):self.event('market');return copy.deepcopy(self.market_value)
    def backup(self):
        self.event('backup');p=self.stage/'fresh-backup.gz';p.write_bytes(b'fresh current-state backup')
        return dict(path=str(p),sha256=subject.sha(p),gzip_integrity=True)
    def boot_state(self, saved, prefix=''):
        self.event('expiry:'+prefix);self.save(prefix+'expected-boot-state.json',saved);return saved
    def start(self):self.event('start');self.running=True
    def verify_market(self,market,started):
        self.event('verify_market');assert market==self.market_value and started=='fresh';return {'one_epoch':True}
    def restore_boot(self,lock):self.event('restore_boot')
    def assert_closed(self):self.event('closed');assert not self.opened
    def assert_config(self,baseline):self.event('config')
    def open_admission(self):self.event('open');self.opened=True
    def assert_open(self):self.event('open_check');assert self.opened
    def hold(self,stop):self.events.append(('hold',stop));self.opened=False
    def apply(self,*args):raise AssertionError('SQL must never replay')


class LifecycleTests(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory();self.addCleanup(folder.cleanup)
        self.stage=Path(folder.name);(self.stage/'locked-boot.json').write_text('{}')
        (self.stage/'held.json').write_text('original held bytes')
        (self.stage/'expected-boot-state.json').write_text('old expiry must remain')
        self.rt=FakeRuntime(self.stage)
        self.prepared={'items':copy.deepcopy(self.rt.after_items),'image':NEW,'baseline':{'config_sha256':'original'}}
        def verify(sql,state):self.rt.event('fullhash:'+state);return self.rt.after_items
        self.policy=types.SimpleNamespace(verify=verify,ids=[1,2])
        def native(rt,policy,state,prepared,closed=False):
            self.rt.event('verify_closed' if closed else 'verify_open');return {'started':'fresh'}
        self.release=types.SimpleNamespace(verify=native)
    def run_continue(self):
        subject.continue_release(self.rt,self.policy,self.release,self.prepared,{'source':'pinned'},
            stopped=lambda *args:self.rt.event('stopped'),
            selector=lambda *args:self.rt.event('select'))
    def test_success_refreshes_state_and_preserves_old_receipts(self):
        # stopped evidence normally is a dict; use a deterministic fake here.
        with mock.patch.object(self.rt,'event',wraps=self.rt.event) as event:
            subject.continue_release(self.rt,self.policy,self.release,self.prepared,{'source':'pinned'},
                stopped=lambda *args:{'container':'original'},selector=lambda *args:self.rt.event('select'))
        e=self.rt.events
        for left,right in (('fullhash:after','backup'),('backup','expiry:continuation-'),
                           ('expiry:continuation-','select'),('select','start'),
                           ('verify_closed','verify_market'),('verify_market','restore_boot'),
                           ('restore_boot','open'),('open','verify_open')):
            self.assertLess(e.index(left),e.index(right))
        self.assertEqual((self.stage/'held.json').read_text(),'original held bytes')
        self.assertEqual((self.stage/'expected-boot-state.json').read_text(),'old expiry must remain')
        self.assertEqual(subject.read(self.stage/'continuation-terminal.json')['status'],'PASS')
    def test_fullhash_outside_drift_aborts_before_intent_or_mutations(self):
        self.rt.after_items['outside_sha256']='drift'
        with self.assertRaises(AssertionError):self.run_continue()
        self.assertNotIn('backup',self.rt.events)
        self.assertFalse((self.stage/'continuation-started.json').exists())
    def test_post_intent_failures_hold_before_opening_and_never_apply(self):
        for failure in ('backup','select','start','verify_closed','verify_market','restore_boot','config'):
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as folder:
                stage=Path(folder);(stage/'locked-boot.json').write_text('{}')
                rt=FakeRuntime(stage);rt.fail=failure
                policy=types.SimpleNamespace(verify=lambda *args:rt.after_items,ids=[1,2])
                release=types.SimpleNamespace(verify=lambda *args,**kw:(rt.event('verify_closed'),{'started':'fresh'})[1])
                with self.assertRaises(RuntimeError):
                    subject.continue_release(rt,policy,release,self.prepared,{'source':'pinned'},
                        stopped=lambda *args:{},selector=lambda *args:rt.event('select'))
                self.assertNotIn('open',rt.events)
                self.assertIn(('hold',True),rt.events)
                self.assertEqual(subject.read(stage/'continuation-terminal.json')['status'],'FAILED')
    def test_after_open_failure_does_not_stop_or_restore_players(self):
        self.rt.fail='verify_open'
        with self.assertRaises(RuntimeError):
            subject.continue_release(self.rt,self.policy,self.release,self.prepared,{'source':'pinned'},
                stopped=lambda *args:{},selector=lambda *args:None)
        self.assertIn(('hold',False),self.rt.events)
        self.assertTrue(subject.read(self.stage/'continuation-terminal.json')['opening_attempted'])
    def test_exclusive_intent_rejects_replay(self):
        (self.stage/'continuation-started.json').write_text('{}')
        with self.assertRaises(FileExistsError):self.run_continue()
        self.assertNotIn('backup',self.rt.events)


class PackageTests(unittest.TestCase):
    def test_authenticates_all_imports_and_forbids_prior_boot(self):
        tree=ast.parse(Path(subject.__file__).read_text(encoding='utf8'))
        calls=[n for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='apply']
        self.assertFalse(calls)
        self.assertIn('image-selected.json',subject.ABSENT)
        self.assertIn('opening.json',subject.ABSENT)
        self.assertIn('recovery-started.json',subject.ABSENT)
    def test_real_pinned_package_offline_if_present(self):
        if not subject.STAGE.exists():self.skipTest('Retained local evidence unavailable')
        # At/after execution only historical pins can be checked offline; never
        # make a completed continuation look eligible to replay.
        if any((subject.STAGE/n).exists() for n in subject.ABSENT):self.skipTest('Attempt advanced')
        m,p=subject.package_gate(subject.STAGE)
        self.assertEqual(m['environment'],'local');self.assertEqual(p['image'],subject.CANDIDATE)


class ResolutionTests(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory();self.addCleanup(folder.cleanup);self.stage=Path(folder.name)
        self.m={'source':'exact'};self.prepared={'image':subject.CANDIDATE}
        self.authenticate=lambda stage:(self.m,self.prepared)
        for name in ('verified-closed.json','boot-config-restored.json','image-selected.json',
                     'startup-ready.json','market-world-start.json','continuation-backup.json',
                     'continuation-stopped.json','continuation-native-expiry.json','continuation-expected-boot-state.json'):
            (self.stage/name).write_text('{}')
        self.put('deployed.json',dict(image=subject.CANDIDATE,source='exact'))
        self.put('opening.json',dict(image=subject.CANDIDATE))
        self.intent=dict(manifest=subject.PINS['manifest.json'],prepared=subject.PINS['prepared.json'],
            held=subject.PINS['held.json'],image=subject.CANDIDATE,helper_sha256=subject.sha(Path(subject.__file__)),mode='post-sql-only')
        self.put('continuation-started.json',self.intent)
        self.terminal=dict(status='PASS',resolves_held_sha256=subject.PINS['held.json'],
            deployed_sha256=subject.sha(self.stage/'deployed.json'),opening_attempted=True,
            intent_sha256=subject.sha(self.stage/'continuation-started.json'))
        self.put('continuation-terminal.json',self.terminal)
    def put(self,name,value):(self.stage/name).write_text(json.dumps(value))
    def verify(self):return continued_verify.resolution_gate(self.stage,self.authenticate)
    def test_exact_success(self):self.assertEqual(self.verify()['status'],'RESOLVED')
    def test_missing_terminal_is_not_resolved_by_deployed(self):
        (self.stage/'continuation-terminal.json').unlink()
        with self.assertRaises(AssertionError):self.verify()
    def test_failed_or_stale_terminal_rejected(self):
        for key in ('status','resolves_held_sha256','deployed_sha256','intent_sha256'):
            with self.subTest(key=key):
                self.put('continuation-terminal.json',dict(self.terminal,**{key:'wrong'}))
                with self.assertRaises(AssertionError):self.verify()
    def test_changed_intent_or_recovery_rejected(self):
        self.put('continuation-started.json',dict(self.intent,mode='SQL replay'))
        with self.assertRaises(AssertionError):self.verify()
        self.put('continuation-started.json',self.intent)
        self.put('recovery-started.json',{})
        with self.assertRaises(AssertionError):self.verify()


if __name__=='__main__':unittest.main()
