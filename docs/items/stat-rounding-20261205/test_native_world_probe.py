"""Offline transport/provenance checks plus retained real UID red/green proof."""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import types
import unittest
from unittest.mock import patch

import native_world_probe as probe


class ProbeTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup);self.stage=Path(temp.name)
        source=b'pinned original capture';(self.stage/'world_start.py').write_bytes(source)
        self.state=dict(Id='container',Image='candidate',Config={'Image':'candidate','User':'1000:1000'},
            RestartCount=0,State=dict(Running=True,Restarting=False,OOMKilled=False,ExitCode=0,
                                     Health={'Status':'healthy'},StartedAt='current'))
        self.rt=types.SimpleNamespace(stage=self.stage,root=self.stage,
            m={'files':{'world_start.py':hashlib.sha256(source).hexdigest()},'baseline':{'binaries':{'world':'world-hash'}}},
            state=lambda:copy.deepcopy(self.state))
        self.value=dict(pid=42,executable='/opt/nightcap/bin/world',sha256='world-hash',start_ticks=100,boot_epoch=1,clock_ticks_per_second=100)
    def execute(self,result=None):
        result=result or subprocess.CompletedProcess([],0,json.dumps(self.value).encode(),b'')
        with patch.object(probe.subprocess,'run',return_value=result) as run:
            value=probe.capture(self.rt,'container')
            return value,run.call_args
    def test_exact_runtime_uid_unchanged_probe_and_bounded_transport(self):
        value,call=self.execute();self.assertEqual(value,self.value)
        self.assertEqual(call.args[0][:5],['docker','exec','--user','1000:1000','container'])
        self.assertEqual(call.args[0][-1],'pinned original capture')
        self.assertEqual(call.kwargs['timeout'],60)
    def test_bad_uid_id_or_probe_rejected_before_transport(self):
        for kind in ('uid','id','probe'):
            with self.subTest(kind=kind):
                original=copy.deepcopy(self.state);pin=self.rt.m['files']['world_start.py']
                if kind=='uid':self.state['Config']['User']='0'
                elif kind=='id':self.state['Id']='other'
                else:self.rt.m['files']['world_start.py']='wrong'
                with patch.object(probe.subprocess,'run') as run,self.assertRaises(AssertionError):probe.capture(self.rt,'container')
                run.assert_not_called();self.state=original;self.rt.m['files']['world_start.py']=pin
    def test_image_user_or_generation_change_rejected_after_transport(self):
        for kind in ('image','user','start','restart'):
            with self.subTest(kind=kind):
                altered=copy.deepcopy(self.state)
                if kind=='image':altered['Image']='other'
                elif kind=='user':altered['Config']['User']='0'
                elif kind=='start':altered['State']['StartedAt']='later'
                else:altered['RestartCount']=1
                samples=iter([copy.deepcopy(self.state),altered]);self.rt.state=lambda:next(samples)
                with self.assertRaises(AssertionError):self.execute()
    def test_exit_oom_or_health_failure_rejected(self):
        for change in ({'Running':False},{'OOMKilled':True},{'Restarting':True},{'ExitCode':1},{'Health':{'Status':'unhealthy'}}):
            original=copy.deepcopy(self.state)
            with self.subTest(change=change):
                self.state['State'].update(change)
                with self.assertRaises(AssertionError):self.execute()
            self.state=original
    def test_bounded_stderr_surfaces_actual_failure(self):
        result=subprocess.CompletedProcess([],1,b'',b'x'*6000+b'PermissionError /proc/1/exe')
        with self.assertRaisesRegex(RuntimeError,'PermissionError /proc/1/exe') as error:self.execute(result)
        self.assertLess(len(str(error.exception)),3100)
    def test_wrong_native_binary_or_path_rejected(self):
        for key in ('sha256','executable'):
            original=dict(self.value);self.value[key]='wrong'
            with self.subTest(key=key),self.assertRaises(AssertionError):self.execute()
            self.value=original
    def test_retained_actual_image_permission_regression(self):
        path=Path(__file__).with_name('world-probe-permission-proof.json')
        if not path.exists():self.skipTest('Separate real Docker diagnostic not available')
        value=json.loads(path.read_bytes())
        self.assertTrue(value['isolated'] and value['disposable_removed'])
        self.assertEqual(value['status'],'ROOT_RED_RUNTIME_UID_GREEN')
        self.assertEqual(value['0']['returncode'],1)
        self.assertIn("Permission denied: '/proc/1/exe'",value['0']['stderr'])
        self.assertEqual(value['1000:1000']['returncode'],0)


if __name__=='__main__':unittest.main()
