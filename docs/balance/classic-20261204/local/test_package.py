"""Actual isolated-interpreter package dependency smoke; no external services."""
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('local_package_control',HERE/'control.py')
search_path=sys.path[:]
control=importlib.util.module_from_spec(spec);spec.loader.exec_module(control)
sys.path[:]=search_path


class PackageImports(unittest.TestCase):
    def stage(self):
        stage=Path(self.enterContext(tempfile.TemporaryDirectory()))
        for name in ('release.py','runtime.py','preservation.py','snapshot.py','boot_config.py'):
            shutil.copyfile(HERE/name,stage/name)
        shutil.copyfile(HERE.parent/'release/content.py',stage/'content.py')
        shutil.copyfile(control.PRIOR/'release.py',stage/'common.py')
        (stage/'runtime-patterns.json').write_bytes(control.runtime_patterns())
        return stage

    def test_packaged_initialization_without_capture_or_source_path(self):
        stage=self.stage()
        assert not (stage/'capture.py').exists() and not (stage/'runtime_errors.py').exists()
        control.offline_smoke(stage)

    def test_missing_runtime_dependency_fails_offline_smoke(self):
        stage=self.stage();(stage/'runtime-patterns.json').unlink()
        with self.assertRaises(subprocess.CalledProcessError):control.offline_smoke(stage)

    def test_patterns_preserve_reviewed_literal_and_source_fingerprint(self):
        receipt=json.loads(control.runtime_patterns())
        self.assertEqual(receipt['source_sha256'],control.sha(control.PRIOR/'runtime_errors.py'))
        self.assertEqual(receipt['patterns'],{
            'native':r'Segmentation fault|core dumped|a native process exited',
            'quest':r"Can't locate object method|Undefined subroutine|Perl runtime error|Lua runtime error|Lua syntax error",
            'database':r'Unknown column|SQL syntax'})


if __name__=='__main__':unittest.main()
