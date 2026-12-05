"""Mocked LocalDev lifecycle faults: no Docker, SQL or player actions."""
import importlib.util,json,sys,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
HERE=Path(__file__).parent
sys.path.insert(0,str(HERE));sys.path.insert(0,str(HERE.parent/'release'))
spec=importlib.util.spec_from_file_location('local_balance_release',HERE/'release.py');release=importlib.util.module_from_spec(spec);spec.loader.exec_module(release)
class Lifecycle(unittest.TestCase):
    def setUp(self):
        self.folder=Path(self.enterContext(tempfile.TemporaryDirectory()));self.events=[];self.running=True;self.locked=False;self.players=0;self.side='before';self.selected='base';self.open_fault=False;self.stop_fault=False
        (self.folder/'forward.sql').write_text('FORWARD');(self.folder/'rollback.sql').write_text('ROLLBACK')
        (self.folder/'manifest.json').write_text('{}');(self.folder/'backup.gz').write_bytes(b'backup')
        self.pre={'manifest':'pin','image':'target','snapshot':{'config_sha256':'config'}}
        (self.folder/'prepared.json').write_text(json.dumps(self.pre));self.m={'source':'source','base_tag':'base'}
        self.mock=SimpleNamespace(sha=lambda p:'pin',world=self.world,check_locks=lambda: self.events.append('locks'),
            stop=self.stop,state=lambda:{'State':{'Running':self.running}},saved=lambda:'saved',market=lambda:'market',backup=self.backup,
            boot_state=self.boot_state,lock_boot=lambda expected:self.record('lock boot',{'before':'config','locked':'lock'}),
            policy=lambda:SimpleNamespace(verify=self.policy),sql=self.sql,outside=lambda:'outside',
            select=lambda old,new:self.record('select'),start=self.start,verify_market=lambda before,start:'one rotation',
            restore_boot=lambda receipt:self.record('restore config'),hold=self.hold,ensure_locked_boot=lambda receipt:self.record('ensure config'),select_current=lambda old,new:self.record('restore selector'))
        self.pre['outside']='outside';(self.folder/'prepared.json').write_text(json.dumps(self.pre))
        self.enterContext(patch.multiple(release,STAGE=self.folder,rt=self.mock,verify=self.verify))
    def boot_state(self,before,prefix=''):
        release.save(prefix+'native-expiry.json',{'fixture':True})
        release.save(prefix+'expected-boot-state.json',{'fixture':True})
        return 'saved'
    def record(self,event,value=None):self.events.append(event);return value
    def world(self,method):
        self.events.append(method)
        if method=='IsLocked':return self.locked
        if method=='GetPlayerCount':return self.players
        if method=='Lock':self.locked=True;return {'status':'complete'}
        if method=='Unlock':
            self.locked=False
            if self.open_fault:raise RuntimeError('unlock acknowledgement lost')
            return {'status':'complete'}
    def stop(self):
        self.assertTrue(self.locked);self.assertEqual(self.players,0);self.running=False;self.events.append('stop')
        if self.stop_fault:raise RuntimeError('stop uncertain')
    def start(self):self.running=True;self.locked=True;self.events.append('start locked')
    def backup(self):
        self.assertFalse(self.running);self.events.append('backup')
        return {'path':str(self.folder/'backup.gz'),'sha256':'pin','gzip_integrity':True}
    def policy(self,sql,state):
        if state!='either':self.assertEqual(state,self.side)
    def sql(self,query):
        self.assertFalse(self.running);self.assertTrue((self.folder/'backup.json').exists())
        self.side='after' if query=='FORWARD' else 'before';self.events.append(query)
    def hold(self,may_stop):
        self.events.append('hold');self.locked=True
        if may_stop and not self.players:self.running=False
    def verify(self,m,candidate,pre,closed=True):
        if closed:self.assertTrue(self.locked)
        self.assertEqual(self.side,'after' if candidate else 'before');self.events.append('verify candidate' if candidate else 'verify base')
        return {'started':'boot'}
    def test_order_locked_boot_content_backup_before_open(self):
        release.activate(self.m)
        order=['Lock','stop','backup','lock boot','FORWARD','select','start locked','verify candidate','restore config','Unlock']
        self.assertEqual([self.events.index(x) for x in order],sorted(self.events.index(x) for x in order))
        self.assertTrue((self.folder/'deployed.json').exists())
    def test_existing_attempt_cannot_replay(self):
        release.activate(self.m);events=list(self.events)
        with self.assertRaises(AssertionError):release.activate(self.m)
        self.assertEqual(events,self.events)
    def test_online_player_does_not_close_or_stop(self):
        self.players=1
        with self.assertRaises(AssertionError):release.activate(self.m)
        self.assertNotIn('Lock',self.events);self.assertTrue(self.running)
    def test_lock_ack_failure_never_stops(self):
        original=self.world
        def fail(method):
            if method=='Lock':self.locked=True;raise RuntimeError('lock ack')
            return original(method)
        self.mock.world=fail
        with self.assertRaises(RuntimeError):release.activate(self.m)
        self.assertTrue(self.running);self.assertTrue(self.locked);self.assertNotIn('backup',self.events)
    def test_uncertain_stop_no_backup(self):
        self.stop_fault=True
        with self.assertRaises(RuntimeError):release.activate(self.m)
        self.assertNotIn('backup',self.events);self.assertTrue(self.locked)
    def test_content_rejection_holds_closed(self):
        self.mock.sql=lambda q:(_ for _ in ()).throw(RuntimeError('row drift'))
        with self.assertRaises(RuntimeError):release.activate(self.m)
        self.assertTrue(self.locked);self.assertNotIn('Unlock',self.events)
    def test_preservation_mismatch_blocks_open(self):
        self.mock.verify_market=lambda before,start:(_ for _ in ()).throw(RuntimeError('market mismatch'))
        with self.assertRaises(RuntimeError):release.activate(self.m)
        self.assertTrue(self.locked);self.assertFalse(self.running);self.assertNotIn('Unlock',self.events)
    def test_uncertain_unlock_never_stops_possibly_occupied_world(self):
        self.open_fault=True
        with self.assertRaises(RuntimeError):release.activate(self.m)
        self.assertTrue(self.locked);self.assertTrue(self.running)
        self.assertTrue((self.folder/'opening.json').exists())
    def test_recovery_refuses_any_opening_attempt(self):
        self.open_fault=True
        with self.assertRaises(RuntimeError):release.activate(self.m)
        self.running=False
        with self.assertRaises(AssertionError):release.recover(self.m)
        self.assertFalse((self.folder/'recovery-started.json').exists())
    def test_fresh_backup_recovery_restores_items_but_stays_locked(self):
        self.mock.verify_market=lambda before,start:(_ for _ in ()).throw(RuntimeError('market mismatch'))
        with self.assertRaises(RuntimeError):release.activate(self.m)
        self.mock.verify_market=lambda before,start:'one rotation'
        release.recover(self.m)
        self.assertEqual(self.events.count('backup'),2);self.assertEqual(self.side,'before');self.assertTrue(self.locked)
        self.assertTrue((self.folder/'recovery-verified-closed.json').exists())
    def test_recovery_before_locked_boot_receipt(self):
        original=self.mock.lock_boot
        self.mock.lock_boot=lambda expected:(_ for _ in ()).throw(RuntimeError('before config'))
        with self.assertRaises(RuntimeError):release.activate(self.m)
        self.assertFalse((self.folder/'locked-boot.json').exists())
        self.mock.lock_boot=original
        release.recover(self.m)
        self.assertTrue((self.folder/'recovery-native-expiry.json').exists())
        self.assertTrue((self.folder/'recovery-locked-boot.json').exists())
        self.assertTrue(self.locked)
    def test_startup_cache_mismatch_blocks_open(self):
        original=self.verify
        def fail(m,candidate,pre,closed=True):
            if candidate:raise AssertionError('cache mismatch')
            return original(m,candidate,pre,closed)
        with patch.object(release,'verify',fail):
            with self.assertRaises(AssertionError):release.activate(self.m)
        self.assertTrue(self.locked);self.assertNotIn('Unlock',self.events)

if __name__=='__main__':unittest.main()
