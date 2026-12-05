import hashlib
import json
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import patch
import aa_baseline as pins
import aa_catalog_check as gate


class GateTests(unittest.TestCase):
    def stage(self, root):
        provenance = pins.provenance('a'*40)
        proof = dict(provenance=pins.provenance('b'*40), tables={'sentinel':'public-only'},
                     baseline_sha256=hashlib.sha256(b'baseline').hexdigest(),
                     preimages_sha256=hashlib.sha256(b'preimages').hexdigest())
        files = {'baseline-capture.json':b'baseline','preimages.json.gz':b'preimages',
                 'aa-catalog.json':json.dumps(proof).encode()}
        for name, raw in files.items(): (root/name).write_bytes(raw)
        manifest = dict(environment='production',source_provenance=dict(provenance,capture_source='b'*40),
                        files={n:hashlib.sha256(raw).hexdigest() for n,raw in files.items()})
        return self.write_manifest(root,manifest),manifest

    def write_manifest(self,root,value):
        raw=json.dumps(value).encode();(root/'manifest.json').write_bytes(raw)
        return hashlib.sha256(raw).hexdigest()

    def test_exact_package_proof_before_query(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);pin,_=self.stage(root)
            fake=types.SimpleNamespace(Runtime=lambda *args:types.SimpleNamespace(sql='readonly'))
            with patch.dict(sys.modules,{'paired_runtime':fake}),patch.object(gate.aa_catalog,'verify',return_value={'ok':True}) as verify:
                self.assertEqual(gate.check(root,pin)['status'],'PASS')
                verify.assert_called_once_with('readonly',{'sentinel':'public-only'})

    def test_wrong_manifest_or_file_blocks_before_runtime_import(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);pin,_=self.stage(root)
            with self.assertRaises(AssertionError):gate.check(root,'0'*64)
            (root/'preimages.json.gz').write_bytes(b'drift')
            with self.assertRaises(AssertionError):gate.check(root,pin)

    def test_other_capture_binding_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);_,m=self.stage(root)
            raw=json.loads((root/'aa-catalog.json').read_bytes());raw['baseline_sha256']='0'*64
            data=json.dumps(raw).encode();(root/'aa-catalog.json').write_bytes(data)
            m['files']['aa-catalog.json']=hashlib.sha256(data).hexdigest()
            with self.assertRaises(AssertionError):gate.check(root,self.write_manifest(root,m))

    def test_catalog_failure_propagates(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);pin,_=self.stage(root)
            fake=types.SimpleNamespace(Runtime=lambda *args:types.SimpleNamespace(sql='readonly'))
            with patch.dict(sys.modules,{'paired_runtime':fake}),patch.object(gate.aa_catalog,'verify',side_effect=AssertionError('drift')):
                with self.assertRaisesRegex(AssertionError,'drift'):gate.check(root,pin)


if __name__=='__main__':unittest.main()
