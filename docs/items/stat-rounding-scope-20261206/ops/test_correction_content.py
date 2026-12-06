import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
sys.path.insert(0,str(ROOT/'tools'));sys.path.insert(0,str(HERE.parent))
spec=importlib.util.spec_from_file_location('baseline_content',ROOT/'docs/items/stat-rounding-20261205/ops/content.py')
baseline=importlib.util.module_from_spec(spec);sys.modules['baseline_content']=baseline;spec.loader.exec_module(baseline)
import correction_content as content
import prepare_local
import package_local


class PreparationGuards(unittest.TestCase):
    def test_failed_or_incomplete_native_proof_refuses(self):
        proof=dict(status='PASS',target='local',exact_baseline_reproduced=True,
                   retained_inputs_unchanged=True,retained_inputs=143)
        typed=dict(status='PASS',candidate_zone_sha256='b'*64)
        package_local.native_status(proof,typed,'b'*64)
        for change in ({'status':'FAIL'},{'target':'production'},{'exact_baseline_reproduced':False},
                       {'retained_inputs_unchanged':False},{'retained_inputs':142}):
            with self.assertRaises(AssertionError):
                package_local.native_status(dict(proof,**change),typed,'b'*64)
        with self.assertRaises(AssertionError):
            package_local.native_status(proof,dict(typed,status='FAIL'),'b'*64)
        with self.assertRaises(AssertionError):package_local.native_status(proof,typed,'c'*64)

    def test_payload_cannot_drift_after_source_review(self):
        mapping={'content.py':HERE/'correction_content.py','prepare_local.py':HERE/'prepare_local.py',
                 'correction_sql.py':HERE.parent/'correction_sql.py',
                 'aa_catalog.py':ROOT/'docs/items/stat-rounding-20261205/aa_catalog.py'}
        binding={p.relative_to(ROOT).as_posix():dict(raw_sha256=hashlib.sha256(p.read_bytes()).hexdigest())
                 for p in [*mapping.values(),HERE/'package_local.py']}
        files={name:path.read_bytes() for name,path in mapping.items()}
        package_local.bind_payload_sources(files,binding)
        files['content.py']+=b'\n# changed after review'
        with self.assertRaisesRegex(AssertionError,'Payload source changed'):
            package_local.bind_payload_sources(files,binding)

    def test_reviewed_source_rejects_uncommitted_helper(self):
        path=HERE/'prepare_local.py'
        with patch.object(package_local.subprocess,'check_output',return_value=b'different source'):
            with self.assertRaisesRegex(AssertionError,'Uncommitted package source'):
                package_local.reviewed_sources('a'*40,[path])

    def test_reviewed_source_records_raw_and_commit_pins(self):
        path=HERE/'prepare_local.py';raw=path.read_bytes();committed=raw.replace(b'\r\n',b'\n')
        with patch.object(package_local.subprocess,'check_output',return_value=committed):
            proof=package_local.reviewed_sources('a'*40,[path])
        entry=proof[path.relative_to(ROOT).as_posix()]
        self.assertEqual(entry['raw_sha256'],hashlib.sha256(raw).hexdigest())
        self.assertEqual(entry['git_blob_sha256'],hashlib.sha256(committed).hexdigest())

    def contract(self):
        return dict(schema=[dict(label=str(i),sql='SELECT 1',expected='1') for i in range(51)],
                    content=[dict(label='items/0',sql='SELECT COUNT(*) FROM `items` WHERE (`id` <=> 7 AND `ac` <=> 10 AND `hp` <=> 15)',expected='1')]
                    +[dict(label='protected/'+str(i),sql='SELECT 1',expected='1') for i in range(670)])

    def policy(self):
        return SimpleNamespace(rows={7:dict(id=7)},deltas={7:dict(ac=(10,8),hp=(15,12))})

    def test_exact_restoration_contract_and_protected_checks(self):
        before=self.contract();after=copy.deepcopy(before)
        after['content'][0]['sql']=after['content'][0]['sql'].replace('`ac` <=> 10','`ac` <=> 8').replace('`hp` <=> 15','`hp` <=> 12')
        self.assertEqual(content.contracts(before,after,self.policy())['changed_item_checks'],1)
        after['content'][1]['sql']='SELECT 2'
        with self.assertRaisesRegex(AssertionError,'outside exact correction'):
            content.contracts(before,after,self.policy())

    def test_contract_wrong_preimage_rejected(self):
        before=self.contract();before['content'][0]['sql']=before['content'][0]['sql'].replace('`ac` <=> 10','`ac` <=> 11')
        with self.assertRaises(AssertionError):content.contracts(before,before,self.policy())

    def test_lantern_only_exact_delta_allowed(self):
        before=dict(items=[dict(id=i,ac=10,hp=15,focuseffect=55) for i in range(964000,964128)],tasks=[dict(id=9500)])
        after=copy.deepcopy(before);after['items'][0]['ac']=8
        policy=SimpleNamespace(deltas={964000:dict(ac=(10,8))})
        content.lantern_pair(before,after,policy)
        after['items'][0]['focuseffect']=56
        with self.assertRaisesRegex(AssertionError,'outside exact correction'):
            content.lantern_pair(before,after,policy)

    def test_authentication_rejects_wrong_manifest_before_import(self):
        with tempfile.TemporaryDirectory() as folder:
            stage=Path(folder);(stage/'manifest.json').write_text('{}')
            with self.assertRaises(AssertionError):prepare_local.authenticate(stage,'0'*64)

    def test_missing_payload_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            stage=Path(folder)
            raw=json.dumps(dict(kind='local-item-scope-preparation',environment='local',files={})).encode()
            (stage/'manifest.json').write_bytes(raw)
            with self.assertRaises(AssertionError):prepare_local.authenticate(stage,hashlib.sha256(raw).hexdigest())


if __name__=='__main__':unittest.main()
