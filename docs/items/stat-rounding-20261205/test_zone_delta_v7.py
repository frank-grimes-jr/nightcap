"""Archive receiver fault tests; temporary files and mocked container only."""
import hashlib,importlib.util,io,json,os,sys,tarfile,tempfile,types,unittest
from pathlib import Path
from unittest.mock import patch
spec=importlib.util.spec_from_file_location('delta',Path(__file__).with_name('apply_zone_delta_v7.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class DeltaTests(unittest.TestCase):
    def exercise(self,fault=None):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);stage=root/'item-stat-rounding-20261205/release-production-v7';stage.mkdir(parents=True)
            manifest=b'{}';(stage/'manifest.json').write_bytes(manifest)
            data={'zone.delta':b'delta','xdelta3':b'utility'}
            candidate=b'verified reconstructed zone'
            if fault=='exists':(stage/'zone').write_bytes(b'original')
            buf=io.BytesIO()
            with tarfile.open(fileobj=buf,mode='w') as tar:
                for name,value in data.items():
                    if fault=='payload' and name=='zone.delta':value=b'wrong'
                    info=tarfile.TarInfo(name);info.size=len(value);tar.addfile(info,io.BytesIO(value))
            fake_in=types.SimpleNamespace(buffer=io.BytesIO(buf.getvalue()))
            def run(cmd,**kwargs):
                self.assertEqual(cmd[:2],['docker','run'])
                self.assertIn('--read-only',cmd);self.assertIn('none',cmd)
                (root/'item-stat-rounding-20261205/transport-zone-v7/reconstructed-zone').write_bytes(candidate if fault!='candidate' else b'wrong')
                return types.SimpleNamespace(returncode=0,stdout=json.dumps(dict(baseline=m.BASE,zone=m.ZONE)),stderr='')
            with patch.object(m,'PIN',hashlib.sha256(manifest).hexdigest()),patch.object(m,'ZONE',hashlib.sha256(candidate).hexdigest()),patch.object(m,'FILES',{k:hashlib.sha256(v).hexdigest() for k,v in data.items()}):
                code=m.remote_code().replace("Path('/mnt/archive')",'Path('+repr(str(root))+')')
            # Receiver executes locally in an isolated Linux builder for POSIX fsync/link semantics.
            with patch('pathlib.Path.is_mount',return_value=True),patch('subprocess.check_output',return_value='loaded' if fault=='unit' else 'not-found'),patch('subprocess.run',side_effect=run),patch.object(sys,'stdin',fake_in),patch.object(sys,'stdout',io.StringIO()):
                if fault:
                    with self.assertRaises(AssertionError):exec(code,{})
                else:exec(code,{})
            if fault=='exists':self.assertEqual((stage/'zone').read_bytes(),b'original')
            elif fault:self.assertFalse((stage/'zone').exists())
            else:self.assertEqual((stage/'zone').read_bytes(),candidate)
            self.assertFalse((stage/'prepare-request.json').exists())

    def test_verified_candidate_exclusively_published(self):self.exercise()
    def test_bad_payload_refused(self):self.exercise('payload')
    def test_bad_reconstruction_refused(self):self.exercise('candidate')
    def test_existing_zone_preserved(self):self.exercise('exists')
    def test_existing_prepare_unit_refused(self):self.exercise('unit')

if __name__=='__main__':unittest.main()
