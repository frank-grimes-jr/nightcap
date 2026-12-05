"""Exercise added snapshot gate through the unchanged release lifecycle."""
import importlib.util
import hashlib
import json
from pathlib import Path
import sys
import types
import tempfile
import unittest
from unittest.mock import patch
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'ops'))
import test_paired_ops as existing
import release_aa


def runtime_class():
    spec=importlib.util.spec_from_file_location('test_aa_runtime',HERE/'aa_preserving_runtime.py')
    module=importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules,{'paired_runtime':types.SimpleNamespace(Runtime=existing.FakeRuntime)}):
        spec.loader.exec_module(module)
    return module


class SnapshotTests(existing.PairLifecycleTests):
    # Only these scoped tests are loaded below; inherited fixture supplies the
    # real original release module and its established lifecycle fake.
    def test_aa_gate_preserves_snapshot(self):
        module=runtime_class()
        self.rt.__class__=module.Runtime
        self.rt.aa_expected={'proof':'expected'}
        with patch.object(module.aa_catalog,'verify',return_value={}) as verify:
            result=self.rt.snapshot()
            self.assertEqual(result['image'],'unchanged')
            verify.assert_called_once_with(self.rt.sql,self.rt.aa_expected)

    def test_native_probe_override_delegates_without_changing_evidence(self):
        module=runtime_class();self.rt.__class__=module.Runtime
        evidence={'pid':123,'unchanged':'native evidence'}
        with patch.object(module.native_world_probe,'capture',return_value=evidence) as capture:
            self.assertIs(self.rt.world_start_evidence('container'),evidence)
            capture.assert_called_once_with(self.rt,'container')
        with patch.object(module.native_world_probe,'capture',side_effect=AssertionError('generation drift')):
            with self.assertRaisesRegex(AssertionError,'generation drift'):
                self.rt.world_start_evidence('container')

    def test_closed_aa_drift_holds_before_open(self):
        module=runtime_class()
        self.rt.__class__=module.Runtime
        self.rt.aa_expected={'proof':'expected'}
        def check(*args):
            if self.rt.current_image=='candidate':raise AssertionError('AA drift')
        with patch.object(module.aa_catalog,'verify',side_effect=check):
            existing.release.prepare(self.rt,self.p,self.m)
            with self.assertRaisesRegex(AssertionError,'AA drift'):
                existing.release.activate(self.rt,self.p,self.m)
        self.assertFalse(self.rt.admitted)
        self.assertFalse((self.stage/'opening.json').exists())
        self.assertFalse((self.stage/'deployed.json').exists())
        self.assertTrue((self.stage/'held.json').exists())

    def test_wrapper_executes_unchanged_core_with_runtime_injection(self):
        with tempfile.TemporaryDirectory() as temp:
            stage=Path(temp)
            raw=(HERE/'ops/paired_release.py').read_bytes()
            (stage/'release_core.py').write_bytes(raw)
            manifest={'environment':'production','files':{'release_core.py':hashlib.sha256(raw).hexdigest()}}
            (stage/'manifest.json').write_text(json.dumps(manifest))
            original=object(); replacement=object()
            paired=types.SimpleNamespace(Runtime=original)
            def execute(path,run_name):
                self.assertEqual(Path(path).read_bytes(),raw)
                self.assertIs(paired.Runtime,replacement)
                self.assertEqual(run_name,'__main__')
            with patch.object(release_aa,'__file__',str(stage/'release.py')),patch.dict(sys.modules,
                 {'paired_runtime':paired,'aa_preserving_runtime':types.SimpleNamespace(Runtime=replacement)}),patch.object(release_aa.runpy,'run_path',side_effect=execute):
                release_aa.main()
            self.assertIs(paired.Runtime,original)
            self.assertEqual((stage/'release_core.py').read_bytes(),raw)


def load_tests(loader,tests,pattern):
    return unittest.TestSuite(SnapshotTests(name) for name in (
        'test_aa_gate_preserves_snapshot','test_native_probe_override_delegates_without_changing_evidence','test_closed_aa_drift_holds_before_open',
        'test_wrapper_executes_unchanged_core_with_runtime_injection'))


if __name__=='__main__':unittest.main()
