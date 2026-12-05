"""Offline exact-image reuse checks; no Docker or preparation execution."""
import contextlib,importlib.util,json,tempfile,types,unittest
from pathlib import Path
from unittest.mock import patch
spec=importlib.util.spec_from_file_location('retry',Path(__file__).with_name('prepare_retry_v7_remote.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class ReuseTests(unittest.TestCase):
    def test_prepare_holds_lock_and_releases_on_success_or_failure(self):
        for failure in (False,True):
            held=[];events=[]
            @contextlib.contextmanager
            def locks():
                held.append(True);events.append('lock')
                try:yield
                finally:held.pop();events.append('unlock')
            def state(request):
                self.assertTrue(held);events.append('authenticate');return {'manifest':True}
            def prepare(*args):
                self.assertTrue(held);events.append('prepare')
                if failure:raise RuntimeError('rehearsal failed')
                return 'prepared'
            with patch.object(m,'retry_state',side_effect=state):
                args=(types.SimpleNamespace(locks=locks),object(),{'manifest':True},types.SimpleNamespace(prepare=prepare),{})
                if failure:
                    with self.assertRaises(RuntimeError):m.prepare_locked(*args)
                else:self.assertEqual(m.prepare_locked(*args),'prepared')
            self.assertFalse(held);self.assertEqual(events,['lock','authenticate','prepare','unlock'])

    def test_manifest_authentication_rejects_modified_executable_before_import(self):
        with tempfile.TemporaryDirectory() as tmp:
            stage=Path(tmp);source=stage/'release_core.py';source.write_bytes(b'approved')
            raw=json.dumps(dict(files={'release_core.py':m.sha(source)})).encode();(stage/'manifest.json').write_bytes(raw)
            with patch.object(m,'STAGE',stage),patch.object(m,'PIN',m.sha(stage/'manifest.json')):
                m.authenticated_manifest()
                source.write_bytes(b'drift')
                with self.assertRaises(AssertionError):m.authenticated_manifest()

    def exercise(self,fault=None):
        with tempfile.TemporaryDirectory() as tmp:
            stage=Path(tmp);expected=dict(world='a'*64,zone='b'*64,shared_memory='c'*64)
            (stage/'image-built.json').write_text(json.dumps(dict(image=m.CANDIDATE,binaries=expected)))
            calls=[];gates=[]
            def storage():
                gates.append(True)
                if fault=='storage':raise AssertionError('headroom')
            rt=types.SimpleNamespace(candidate=None,m=dict(baseline=dict(image='baseline',binaries=dict(expected,zone='old')),binaries=dict(zone=expected['zone'])),state=lambda:dict(Image='baseline'),storage=storage)
            def command(*args):
                calls.append(args)
                if args[1:3]==('image','inspect'):
                    image=args[-1];layers=['base'] if image=='baseline' else ['base','delta']
                    if fault=='layers' and image==m.CANDIDATE:layers=['wrong','delta']
                    return json.dumps([dict(Id=image,RootFS=dict(Layers=layers))]).encode()
                if 'sha256sum' in args:
                    name=args[-1].split('/')[-1];return (('0'*64 if fault=='binary' and name=='world' else expected[name])+'  file').encode()
                if 'ldd' in args:return b'not found' if fault=='library' else b'libc => /lib/libc'
                self.assertIn('python3',args);return b''
            with patch.object(m,'STAGE',stage):
                if fault:
                    with self.assertRaises(AssertionError):m.authenticate_image(rt,command)
                    self.assertIsNone(rt.candidate)
                else:
                    self.assertEqual(m.authenticate_image(rt,command),m.CANDIDATE)
                    self.assertEqual(len(gates),2)
                    self.assertEqual(sum('sha256sum' in c for c in calls),3)
            self.assertFalse(any('build' in c or 'tag' in c for c in calls))

    def test_exact_existing_image(self):self.exercise()
    def test_wrong_untouched_binary_refused(self):self.exercise('binary')
    def test_wrong_ancestry_refused(self):self.exercise('layers')
    def test_missing_library_refused(self):self.exercise('library')
    def test_storage_gate_not_waived(self):self.exercise('storage')

if __name__=='__main__':unittest.main()
