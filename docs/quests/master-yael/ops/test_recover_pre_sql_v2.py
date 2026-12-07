"""No-runtime tests for the exact baseline-only recovery sequencing."""
import json
from pathlib import Path
import tempfile
import types
import unittest
import recover_pre_sql_v2 as recovery

class Fake:
    def __init__(self,p,fail=None):
        self.stage=p;self.calls=[];self.fail=fail;self.running=False
        self.m={'environment':'local','source':'source','aa_catalog':{}}
        pointer=p/'pointer';pointer.write_text('baseline')
        self.rt=types.SimpleNamespace(ops=types.SimpleNamespace(PTR=pointer))
        backup=p/'backup.gz';backup.write_bytes(b'fixture')
        for name,value in [('held.json',dict(stop_attempted=True,opening_attempted=False)),
            ('locked-boot.json',{'locked':'lock'}),('backup.json',dict(path=str(backup),sha256=recovery.sha(backup),gzip_integrity=True)),
            ('capture.json',dict(predecessor_manifest='prior',predecessor_verified_sha256='verified'))]:
            self.save(name,value)
    def save(self,n,v):
        with (self.stage/n).open('x') as f:json.dump(v,f)
    def event(self,n):
        self.calls.append(n)
        if n==self.fail:raise RuntimeError(n)
    def sql(self,*a):raise AssertionError('Recovery must not apply SQL')
    def __getattr__(self,n):
        def f(*args,**kwargs):
            self.event(n)
            if n=='assert_closed':assert self.running,'No world RPC while stopped'
            if n=='start':self.running=True
            if n=='select':assert args==('baseline',)
            if n=='stopped_guard':assert kwargs=={'recovery':False}
            if n in ('saved','market','boot_state'):return 'same'
            if n=='state':return {'Config':{'Image':'baseline-ref'}}
            if n=='players':return 0
            if n=='verify_market':return 'rotation'
        return f

class Binary:
    @staticmethod
    def verify(rt,policy,p,candidate=False,closed=False):
        assert not candidate;assert rt.running
        rt.event('verify')
        if closed:rt.assert_closed()
        return dict(image='baseline',started='new-start',workers=[0]*12,publication={})

class Projection:
    def verify(self,sql,state,outside):assert state=='before'

class RecoveryTests(unittest.TestCase):
    def fixture(self,fail=None):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup)
        rt=Fake(Path(t.name),fail)
        p=dict(baseline=dict(image='baseline',started='old-start'),spawn_outside={},items={})
        policy=types.SimpleNamespace(verify=lambda sql,state:{})
        return rt,policy,p
    def invoke(self,values):
        recovery.recover(*values,Projection(),Binary,'reviewed-operator')
    def test_only_baseline_starts_locked_before_restore_and_open(self):
        rt,policy,p=self.fixture();self.invoke((rt,policy,p))
        for a,b in [('stopped_guard','start'),('ensure_locked_boot','start'),('start','verify'),
                    ('verify','restore_boot'),('restore_boot','open_admission')]:
            self.assertLess(rt.calls.index(a),rt.calls.index(b))
        self.assertEqual(rt.calls.count('start'),1)
        receipt=recovery.read(rt.stage/'recovery-complete.json')
        self.assertFalse(receipt['gameplay_sql_applied']);self.assertFalse(receipt['database_restored'])
        with self.assertRaisesRegex(AssertionError,'Never replay'):self.invoke((rt,policy,p))
    def test_poststart_failure_holds_and_never_restarts(self):
        for failure in ['start','verify','restore_boot','open_admission']:
            with self.subTest(failure=failure):
                rt,policy,p=self.fixture(failure)
                with self.assertRaises(RuntimeError):self.invoke((rt,policy,p))
                self.assertIn('hold',rt.calls);self.assertLessEqual(rt.calls.count('start'),1)
                self.assertTrue((rt.stage/'recovery-held.json').exists())
                self.assertFalse((rt.stage/'recovery-complete.json').exists())
    def test_uncertain_sql_or_selection_and_preflight_refused(self):
        for name in ['spawn-sql-started.json','image-selected.json']:
            rt,policy,p=self.fixture();rt.save(name,{})
            with self.assertRaises(AssertionError):self.invoke((rt,policy,p))
            self.assertNotIn('start',rt.calls)
        rt,policy,p=self.fixture('stopped_guard')
        with self.assertRaises(RuntimeError):self.invoke((rt,policy,p))
        self.assertNotIn('start',rt.calls)

if __name__=='__main__':unittest.main()
