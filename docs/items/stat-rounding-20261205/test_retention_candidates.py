"""Retention refusal boundaries; no Docker, remote calls or production writes."""
import errno
import io
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import retention_candidates_remote as retain


class RetentionTests(unittest.TestCase):
    def test_exact_six_reviewed_names(self):
        self.assertEqual(len(retain.NAMES),6)
        self.assertTrue(all('/' not in name and '..' not in name for name in retain.NAMES))
        self.assertNotIn('last-lantern-20261107-v2',retain.NAMES)
        self.assertNotIn('classic-raid-augments-20261112-v2',retain.NAMES)

    def test_docker_parent_child_and_exact_mounts_refuse(self):
        target=retain.RELEASES/retain.NAMES[0]
        for source in (target,target/'shared',target.parent):
            with self.subTest(source=source),self.assertRaises(AssertionError):
                retain.check_mounts([{'Mounts':[{'Source':str(source)}]}])
        retain.check_mounts([{'Mounts':[{'Source':'/opt/nightcap/data/server'}]}])

    def test_process_paths_and_commands_include_archive_and_retired(self):
        for target in retain.watched():
            with self.subTest(target=target):
                with self.assertRaises(AssertionError):retain.check_link(str(target/'zone')+' (deleted)')
                with self.assertRaises(AssertionError):retain.check_command(b'python\x00'+str(target/'run.py').encode())
        retain.check_link('/opt/nightcap/data/server/bin/zone')
        retain.check_link(str(retain.RELEASES/(retain.NAMES[0]+'-different')/'zone'))

    def test_nested_reference_keys_and_values_refuse(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'manifest.json'
            for value in ({'helpers':{str(retain.RELEASES/retain.NAMES[0]/'ops.py'):'hash'}},
                          {'nested':[{'file':str(retain.ARCHIVE/retain.NAMES[1]/'zone')}]}):
                path.write_text(json.dumps(value))
                with patch.object(retain,'REFERENCES',(path,)),self.assertRaises(AssertionError):retain.inspect_references()
            path.write_text('{"helpers":{"/opt/nightcap/current/operator.py":"hash"}}')
            with patch.object(retain,'REFERENCES',(path,)):
                self.assertEqual(retain.inspect_references(),{str(path):retain.sha(path)})

    def test_permission_errors_fail_closed_but_exited_process_is_ok(self):
        retain.disappeared(OSError(errno.ENOENT,'gone'))
        with self.assertRaises(PermissionError):retain.disappeared(PermissionError(errno.EACCES,'denied'))

    def test_inspection_never_calls_mutation_helpers(self):
        value={'references':{},'trees':{}}
        with patch.object(retain,'plan',return_value=(value,123)),patch.object(retain.shutil,'disk_usage',return_value=SimpleNamespace(free=999)),patch.object(retain,'save') as save,patch.object(retain.shutil,'copytree') as copy,patch.object(retain,'switch_one') as switch,patch('sys.stdout',new_callable=io.StringIO) as out:
            retain.main('inspect')
            self.assertEqual(json.loads(out.getvalue())['plan_sha256'],retain.digest(value))
            save.assert_not_called();copy.assert_not_called();switch.assert_not_called()

    def test_changed_source_pin_aborts_before_copy(self):
        with patch.object(retain,'plan',return_value=({'trees':{}},123)),patch.object(retain.shutil,'disk_usage',return_value=SimpleNamespace(free=999)),patch.object(retain.shutil,'copytree') as copy,patch.object(retain,'save') as save:
            with self.assertRaisesRegex(AssertionError,'drift'):retain.main('copy','0'*64)
            copy.assert_not_called();save.assert_not_called()


if __name__=='__main__': unittest.main()
