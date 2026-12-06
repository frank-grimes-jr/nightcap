"""Isolated installer tests: no Docker, DB, network or lifecycle execution."""
import copy
import os
import py_compile
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import install_local as install

OLD='sha256:'+'1'*64
NEW='sha256:'+'2'*64
POINTER=('services:\r\n  eqemu-server:\r\n    image: '+OLD+'\r\n    restart: unless-stopped\r\n  mariadb:\r\n    image: mariadb:10\r\n  web:\r\n    image: web:1\r\n').encode()

class Policy:
    ids=[101]
    def __init__(self):self.state='before'
    def verify(self,sql,state):
        assert state=='either' or state==self.state
        return {'records':2}

class Runtime:
    def __init__(self,stage,policy):
        self.stage=stage;self.policy=policy;self.events=[];self.saved_value={'owner':'current'}
        self.m={'files':{'forward.sql.gz':'f'*64},'baseline':{'image':OLD}}
        self.save=lambda name,value:install.save(stage,name,value)
        self.sql=lambda *_:None
        self.zero=True
    def __getattr__(self,name):
        def event(*args,**kwargs):self.events.append((name,args,kwargs))
        return event
    def assert_open_zero(self):
        self.events.append(('zero',(),{}));assert self.zero
    def saved(self):return self.saved_value.copy()
    def market(self):return ['current-market']
    def backup(self):
        self.events.append(('backup',(),{}));p=self.stage/('backup-'+str(len(self.events)))
        p.write_bytes(b'fixture-backup');return dict(path=str(p),gzip_integrity=True,sha256=install.sha(p))
    def lock_boot(self,baseline):return {'locked':'fixture'}
    def recovery_lock(self,*args):return {'locked':'fixture'}
    def apply(self,direction):
        self.events.append(('apply',(direction,),{}));self.policy.state='after' if direction=='forward' else 'before';return 1
    def boot_state(self,before,prefix=''):return dict(before,expiry='permitted')
    def start(self):
        self.events.append(('start',(),{}));self.saved_value.update(expiry='permitted')
    def verify_market(self,*args):return {'one_epoch':True}


def prepared():
    return dict(baseline={'image':OLD,'started':'old-start','workers':['worker'],'config_sha256':'config'},
                image=NEW,items={'records':2},rehearsal={'items_sha256':'cache'})


def check(rt,policy,state,p,closed=False):
    rt.events.append(('verify',(state,closed),{}));policy.verify(None,state)
    return dict(started='old-start' if state=='before' and not closed else 'new-start',workers=['worker'],image=NEW)

class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.directory=tempfile.TemporaryDirectory();self.stage=Path(self.directory.name)
        (self.stage/'install-envelope.json').write_text('{}')
        self.policy=Policy();self.rt=Runtime(self.stage,self.policy);self.p=prepared();self.envelope={'source':'a'*40}
    def tearDown(self):self.directory.cleanup()
    def test_game_only_pointer_preserves_all_other_bytes(self):
        changed=install.game_pointer(POINTER,OLD,NEW)
        self.assertEqual(changed,POINTER.replace(OLD.encode(),NEW.encode()))
        self.assertEqual(install.game_pointer(changed,NEW,OLD),POINTER)
        with self.assertRaises(AssertionError):install.game_pointer(POINTER.replace(b'mariadb:10',OLD.encode()),OLD,NEW)
        with self.assertRaises(AssertionError):install.game_pointer(POINTER,NEW,OLD)
    def test_success_order_and_replay_refusal(self):
        install.activate(self.rt,self.policy,self.p,self.envelope,check)
        names=[e[0] for e in self.rt.events]
        for a,b in [('close_admission','stop'),('stop','backup'),('backup','apply'),('apply','start'),('start','restore_boot'),('restore_boot','open_admission')]:
            self.assertLess(names.index(a),names.index(b))
        self.assertEqual([e[1] for e in self.rt.events if e[0]=='apply'],[('forward',)])
        self.assertEqual(install.read(self.stage/'deployed.json')['status'],'PASS')
        self.assertFalse((self.stage/'held.json').exists())
        with self.assertRaises(AssertionError):install.activate(self.rt,self.policy,self.p,self.envelope,check)
    def test_nonzero_players_refuse_before_intent(self):
        self.rt.zero=False
        with self.assertRaises(AssertionError):install.activate(self.rt,self.policy,self.p,self.envelope,check)
        self.assertFalse((self.stage/'activation-started.json').exists())
        self.assertFalse(any(e[0]=='apply' for e in self.rt.events))
    def test_closed_failure_holds_and_never_opens_or_inverts(self):
        def fail(rt,policy,state,p,closed=False):
            if closed:raise RuntimeError('fixture contract drift')
            return check(rt,policy,state,p,closed)
        with self.assertRaises(RuntimeError):install.activate(self.rt,self.policy,self.p,self.envelope,fail)
        self.assertFalse((self.stage/'opening.json').exists())
        self.assertIn(('hold',(True,),{}),self.rt.events)
        self.assertEqual([e[1] for e in self.rt.events if e[0]=='apply'],[('forward',)])
    def test_after_open_failure_never_stops_or_inverts(self):
        def fail(rt,policy,state,p,closed=False):
            if state=='after' and not closed:raise RuntimeError('fixture post-open drift')
            return check(rt,policy,state,p,closed)
        with self.assertRaises(RuntimeError):install.activate(self.rt,self.policy,self.p,self.envelope,fail)
        self.assertTrue((self.stage/'opening.json').exists())
        self.assertIn(('hold',(False,),{}),self.rt.events)
        self.assertEqual([e[1] for e in self.rt.events if e[0]=='apply'],[('forward',)])
        with self.assertRaises(AssertionError):install.recover(self.rt,self.policy,self.p,self.envelope,check)
    def test_inverse_only_before_opening_leaves_closed(self):
        for name in ('stopped.json','held.json'):install.save(self.stage,name,{})
        install.save(self.stage,'activation-started.json',{'envelope':install.sha(self.stage/'install-envelope.json')})
        self.policy.state='after'
        install.recover(self.rt,self.policy,self.p,self.envelope,check)
        self.assertEqual([e[1] for e in self.rt.events if e[0]=='apply'],[('rollback',)])
        self.assertFalse(any(e[0]=='open_admission' for e in self.rt.events))
        self.assertTrue((self.stage/'recovery-verified-closed.json').exists())
        with self.assertRaises(AssertionError):install.recover(self.rt,self.policy,self.p,self.envelope,check)
    def test_backup_failure_prevents_sql(self):
        self.rt.backup=lambda:dict(path=str(self.stage/'install-envelope.json'),gzip_integrity=False,sha256='0'*64)
        with self.assertRaises(AssertionError):install.activate(self.rt,self.policy,self.p,self.envelope,check)
        self.assertFalse(any(e[0]=='apply' for e in self.rt.events))
        self.assertIn(('hold',(True,),{}),self.rt.events)
    def test_aa_drift_in_snapshot_aborts(self):
        class Base:
            def snapshot(self):return {'unchanged':True}
        class AA:
            @staticmethod
            def capture(sql):return {'catalog':'drift'}
        cls=install.runtime_class(Base,None,AA);rt=cls();rt.m={'aa_catalog':{'catalog':'original'}};rt.sql=lambda q:''
        with self.assertRaises(AssertionError):rt.snapshot()
    def test_native_probe_delegates_same_runtime_and_container(self):
        class Base:pass
        class Native:
            @staticmethod
            def capture(runtime,container):return {'container':container,'runtime':runtime}
        cls=install.runtime_class(Base,Native,None);rt=cls()
        self.assertEqual(rt.world_start_evidence('pinned'),{'container':'pinned','runtime':rt})
    def test_load_uses_exact_source_and_never_stale_bytecode(self):
        source=self.stage/'fixture_helper.py';source.write_text('VALUE="evil"\n')
        stamp=source.stat().st_mtime
        py_compile.compile(str(source),doraise=True)
        source.write_text('VALUE="safe"\n');os.utime(source,(stamp,stamp))
        self.assertEqual(install.load('pinned_fixture',source).VALUE,'safe')
    def test_deployed_plus_held_or_recovery_never_verifies(self):
        pin=install.sha(self.stage/'install-envelope.json')
        for name,value in [('opening.json',{}),('verified-closed.json',{}),('deployed.json',dict(status='PASS',envelope=pin,image=NEW,source=self.envelope['source']))]:install.save(self.stage,name,value)
        self.assertEqual(install.verified_markers(self.stage,pin,self.p,self.envelope)['status'],'PASS')
        for name in ('held.json','recovery-started.json','recovery-verified-closed.json'):
            install.save(self.stage,name,{})
            with self.assertRaises(AssertionError):install.verified_markers(self.stage,pin,self.p,self.envelope)
            (self.stage/name).unlink()
    def test_deployed_identity_mismatch_refuses_verification(self):
        pin=install.sha(self.stage/'install-envelope.json')
        for name in ('opening.json','verified-closed.json'):install.save(self.stage,name,{})
        for field,value in [('image',OLD),('source','b'*40)]:
            receipt=dict(status='PASS',envelope=pin,image=NEW,source=self.envelope['source']);receipt[field]=value
            (self.stage/'deployed.json').write_text(json.dumps(receipt))
            with self.assertRaises(AssertionError):install.verified_markers(self.stage,pin,self.p,self.envelope)
    def test_authentication_rejects_envelope_before_import(self):
        with patch.object(install,'load',side_effect=AssertionError('must not import')) as load:
            with self.assertRaises(AssertionError):install.authenticate(self.stage,'0'*64)
            load.assert_not_called()

if __name__=='__main__':unittest.main()
