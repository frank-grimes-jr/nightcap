"""Pure retry proof binding tests; synthetic bytes and pins, no runtime access."""
import hashlib,importlib.util,json,unittest
from pathlib import Path
from unittest.mock import patch
spec=importlib.util.spec_from_file_location('proof',Path(__file__).with_name('verify_prepare_retry_v7.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def raw(v):return json.dumps(v).encode()
def sha(v):return hashlib.sha256(v).hexdigest()

class ProofTests(unittest.TestCase):
    def fixture(self):
        files=dict(manifest=b'manifest',image_built=raw(dict(image=m.IMAGE)),original_request=b'original',helper=b'helper',failed_log=b'AssertionError: Insufficient measured database/archive headroom\n')
        pins=dict(PIN=sha(files['manifest']),BUILT=sha(files['image_built']),REQUEST=sha(files['original_request']),HELPER=sha(files['helper']))
        files['request']=raw(dict(unit=m.UNIT,manifest_sha256=pins['PIN'],helper_sha256=pins['HELPER'],failed_log_sha256=sha(files['failed_log']),reviewed_source='a'*40))
        files['started']=raw(dict(manifest=pins['PIN'],image_built=pins['BUILT'],original_request=pins['REQUEST'],request_sha256=sha(files['request']),helper_sha256=pins['HELPER']))
        files['prepared']=raw(dict(manifest=pins['PIN'],image=m.IMAGE,rehearsal=dict(timings=[{}]*4)))
        files['terminal']=raw(dict(status='PASS',prepared_sha256=sha(files['prepared']),manifest=pins['PIN'],image=m.IMAGE))
        return files,pins

    def test_complete_authenticated_resolution(self):
        files,pins=self.fixture()
        with patch.multiple(m,**pins):
            result=m.verify(files)
            self.assertEqual(result['status'],'PASS');self.assertEqual(result['prepared_sha256'],sha(files['prepared']))

    def test_each_file_drift_refused(self):
        for name in self.fixture()[0]:
            files,pins=self.fixture()
            if name in ('started','terminal'):
                value=json.loads(files[name]);value['manifest']='wrong';files[name]=raw(value)
            else:files[name]+=b' '
            with self.subTest(name=name),patch.multiple(m,**pins),self.assertRaises(AssertionError):m.verify(files)

    def test_failure_or_missing_terminal_refused(self):
        files,pins=self.fixture();files.pop('terminal')
        with patch.multiple(m,**pins),self.assertRaises(AssertionError):m.verify(files)
        files,pins=self.fixture();terminal=json.loads(files['terminal']);terminal['status']='FAIL';files['terminal']=raw(terminal)
        with patch.multiple(m,**pins),self.assertRaises(AssertionError):m.verify(files)

if __name__=='__main__':unittest.main()
