"""Production gates and held-state tests; no runtime or network access."""
import copy
import json
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import patch

import production_gate as gate
import production_operator as operator
from test_yael_release import Fake, Policy, Projection, check

ROOT=Path(__file__).resolve().parents[4]
LOCAL=ROOT/'artifacts/master-yael/ops/release-local-v3'
PROOF=ROOT/'artifacts/master-yael/native/v2/production/build.json'


class ProductionLifecycle(unittest.TestCase):
    def test_receipt_fsyncs_file_then_parent_directory_and_remains_exclusive(self):
        with tempfile.TemporaryDirectory() as temporary:
            stage=Path(temporary);events=[]
            def opened(path,flags):
                self.assertEqual(path,stage);self.assertEqual(flags,operator.os.O_RDONLY)
                events.append('directory-open');return 31337
            with patch.object(operator.os,'open',side_effect=opened), \
                 patch.object(operator.os,'fsync',side_effect=lambda fd:events.append('directory-sync' if fd==31337 else 'file-sync')), \
                 patch.object(operator.os,'close',side_effect=lambda fd:events.append(('closed',fd))):
                operator.save_receipt(stage,'spawn-sql-started.json',{'pin':'expected'})
                self.assertEqual(events,['file-sync','directory-open','directory-sync',('closed',31337)])
                self.assertEqual(json.loads((stage/'spawn-sql-started.json').read_bytes()),{'pin':'expected'})
                with self.assertRaises(FileExistsError):operator.save_receipt(stage,'spawn-sql-started.json',{})

    def fixture(self,fail=None):
        temporary=tempfile.TemporaryDirectory();self.addCleanup(temporary.cleanup)
        rt=Fake(Path(temporary.name),fail);rt.m['environment']='production'
        for n in ('local-validation.json','native-candidate.json'):(rt.stage/n).write_text('{}')
        rt.m['files']['local-validation.json']=gate.sha(rt.stage/'local-validation.json')
        auth=dict(status='PASS',environment='production',source=rt.m['source'],main='c'*40,test='d'*40,
                  captured_unix=time.time(),local_validation_sha256=rt.m['files']['local-validation.json'])
        return rt,auth

    def run_activation(self,rt,auth):
        with patch.object(gate,'validate_pair',return_value={'status':'PASS'}):
            gate.activate_production(rt,Policy(),rt.prepared,auth,Projection(),None,check)

    def test_success_preserves_backup_sql_start_order_and_refuses_replay(self):
        rt,auth=self.fixture();self.run_activation(rt,auth)
        for before,after in [('close_admission','stop'),('stop','backup'),('backup','sql'),
                              ('ensure_locked_boot','sql'),('sql','select'),('select','start'),('candidate_check','open_admission')]:
            self.assertLess(rt.calls.index(before),rt.calls.index(after))
        self.assertTrue((rt.stage/'deployed.json').exists())
        with self.assertRaisesRegex(AssertionError,'Never replay'):self.run_activation(rt,auth)

    def test_failures_hold_without_repeated_sql_or_start(self):
        for failure in ('close_admission','stop','backup','ensure_locked_boot','stopped_guard','sql',
                        'projection_after','select','start','candidate_check','open_admission'):
            with self.subTest(failure=failure):
                rt,auth=self.fixture(failure)
                with self.assertRaises(RuntimeError):self.run_activation(rt,auth)
                self.assertIn('hold',rt.calls)
                self.assertTrue((rt.stage/'held.json').exists())
                self.assertFalse((rt.stage/'deployed.json').exists())
                self.assertLessEqual(rt.calls.count('sql'),1)
                self.assertLessEqual(rt.calls.count('start'),1)

    def test_missing_main_local_pin_or_stale_evidence_reject_before_admission(self):
        for change in ('main','pin','stale'):
            rt,auth=self.fixture()
            if change=='main':del auth['main']
            if change=='pin':auth['local_validation_sha256']='0'*64
            if change=='stale':auth['captured_unix']-=901
            with self.assertRaises((AssertionError,KeyError)):self.run_activation(rt,auth)
            self.assertFalse(rt.calls)

    def test_local_validation_failure_and_player_refusal_do_not_close(self):
        rt,auth=self.fixture()
        with patch.object(gate,'validate_pair',side_effect=AssertionError('unverified local release')):
            with self.assertRaises(AssertionError):
                gate.activate_production(rt,Policy(),rt.prepared,auth,Projection(),None,check)
        self.assertFalse(rt.calls)
        rt,auth=self.fixture('assert_open_zero')
        with self.assertRaises(RuntimeError):self.run_activation(rt,auth)
        self.assertNotIn('close_admission',rt.calls)


@unittest.skipUnless((LOCAL/'independent-verified.json').exists() and PROOF.exists(),
                     'Retained actual LocalDev/native receipts required for chain integration')
class ActualReceiptChain(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=gate.local_validation(LOCAL)
        cls.local=gate.validate_local(cls.bundle)
        cls.proof=json.loads(PROOF.read_bytes())
        cls.production=copy.deepcopy(cls.local)
        cls.production.update(environment='production',source='f'*40,binaries={'zone':cls.proof['zone']})
        cls.production['baseline']['binaries']['zone']=cls.proof['baseline']

    def test_actual_local_v3_and_distinct_production_source_pair(self):
        result=gate.validate_pair(self.bundle,self.production,self.proof)
        self.assertEqual(result['status'],'PASS')
        self.assertEqual(result['local_source'],'55e32b36b95bbf76cd544f75ebda51a61e34b926')
        self.assertNotEqual(result['local_source'],result['production_source'])

    def test_raw_receipt_tampering_rejected(self):
        for name in ('prepared.json','deployed.json','spawn-sql-verified.json','yael-forward.sql','native-candidate.json'):
            bundle=copy.deepcopy(self.bundle)
            if name.endswith('.sql'):bundle['receipts'][name]+='\n-- changed\n'
            else:
                data=json.loads(bundle['receipts'][name])
                if name=='spawn-sql-verified.json':data['counts']['spawn2']=0
                elif name=='native-candidate.json':data['zone']='0'*64
                else:data['status']='FAIL'
                bundle['receipts'][name]=json.dumps(data)
            with self.subTest(name=name),self.assertRaises(AssertionError):gate.validate_local(bundle)

    def test_gameplay_sql_or_patch_change_rejected(self):
        for case in ('binding','sql','patch'):
            m=copy.deepcopy(self.production);proof=copy.deepcopy(self.proof)
            if case=='binding':m['native_binding'][gate.BINDINGS[0]]='0'*64
            if case=='sql':m['files']['yael-forward.sql']='0'*64
            if case=='patch':proof['patch_sha256']='0'*64
            with self.subTest(case=case),self.assertRaises(AssertionError):gate.validate_pair(self.bundle,m,proof)

    def test_local_boot_lock_binds_original_config_and_hash_shape(self):
        for field,value in (('before','0'*64),('locked','invalid')):
            bundle=copy.deepcopy(self.bundle)
            lock=json.loads(bundle['receipts']['locked-boot.json']);lock[field]=value
            bundle['receipts']['locked-boot.json']=json.dumps(lock)
            with self.subTest(field=field),self.assertRaises(AssertionError):gate.validate_local(bundle)


if __name__=='__main__':unittest.main()
