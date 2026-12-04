"""Fixture clone allowlist and native loader failure evidence, without Docker."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE=Path(__file__).resolve().parent
search_path=sys.path[:]
sys.path[:0]=[str(HERE),str(HERE.parent/'release')]
spec=importlib.util.spec_from_file_location('local_loader_runtime',HERE/'runtime.py')
runtime=importlib.util.module_from_spec(spec);spec.loader.exec_module(runtime)
sys.path[:]=search_path


class LoaderFixture(unittest.TestCase):
    def test_snapshot_checks_original_stderr_native_errors(self):
        with tempfile.TemporaryDirectory() as folder:
            stage=Path(folder)
            (stage/'runtime-patterns.json').write_text(json.dumps({'patterns':{'native':'Segmentation fault','quest':'Lua runtime error','database':'MySQL Error'}}))
            (stage/'snapshot.py').write_text('fixture')
            def output(command,**kwargs):
                self.assertEqual(command[:2],['docker','logs'])
                self.assertIs(kwargs['stderr'],subprocess.STDOUT)
                return b'normal stdout\nSegmentation fault on original stderr\n'
            with patch.object(runtime,'STAGE',stage,create=True),patch.object(runtime,'compose',return_value=b'{}'),patch.object(runtime,'state',return_value={'State':{'StartedAt':'generation'},'Id':'fixture'}),patch.object(runtime.subprocess,'check_output',output):
                with self.assertRaises(AssertionError):runtime.snapshot()

    def test_pre_native_failure_hold_without_rpc(self):
        with tempfile.TemporaryDirectory() as folder:
            stage=Path(folder)
            for name in ('stopped.json','admission-drained.json','locked-boot.json'):(stage/name).write_text('{}')
            (stage/'prepared.json').write_text(json.dumps({'image':'candidate'}))
            failed={'Id':'fixture','Image':'candidate','State':{'Running':True,'Restarting':True,'Pid':0,'ExitCode':1,'OOMKilled':False,'StartedAt':'generation'}}
            stopped={'State':{'Running':False,'Restarting':False,'Pid':0}}
            events=[]
            with patch.object(runtime,'STAGE',stage,create=True),patch.object(runtime,'SAVE',lambda *args:events.append('saved'),create=True),patch.object(runtime,'state',side_effect=[failed,failed,stopped]),patch.object(runtime,'run',return_value=b'start.py validate PermissionError eqemu_config.json'),patch.object(runtime,'compose',lambda *args:events.append(args)),patch.object(runtime,'world',side_effect=AssertionError('No RPC allowed')):
                runtime.hold(True)
            self.assertEqual(events,[('stop','-t','15',runtime.SERVICE),'saved'])

    def test_possible_admission_or_live_native_pid_refuses_special_hold(self):
        for opening,pid in ((True,0),(False,41)):
            with self.subTest(opening=opening,pid=pid),tempfile.TemporaryDirectory() as folder:
                stage=Path(folder)
                for name in ('stopped.json','admission-drained.json','locked-boot.json'):(stage/name).write_text('{}')
                (stage/'prepared.json').write_text(json.dumps({'image':'candidate'}))
                if opening:(stage/'opening.json').write_text('{}')
                failed={'Id':'fixture','Image':'candidate','State':{'Running':True,'Restarting':True,'Pid':pid,'ExitCode':1,'OOMKilled':False,'StartedAt':'generation'}}
                with patch.object(runtime,'STAGE',stage,create=True),patch.object(runtime,'state',return_value=failed),patch.object(runtime,'compose',side_effect=AssertionError('Must not stop')):
                    self.assertFalse(runtime.hold_pre_native_failure())

    def test_public_data_allowlist_excludes_schema_only_and_player_rows(self):
        queries=[]
        def sql(query):
            queries.append(query)
            return '0\n0' if query.startswith('SELECT COUNT') else ''
        with patch.object(runtime,'sql',sql):runtime.clone_tables('nightcap_balance_012345abcdef')
        self.assertEqual(set(runtime.PUBLIC_TABLES),{'items','rule_sets','rule_values','variables','logsys_categories','content_flags','zone'})
        self.assertEqual(set(runtime.SCHEMA_ONLY),{'instance_list','discord_webhooks'})
        inserts=[q for q in queries if 'INSERT INTO' in q]
        self.assertEqual(len(inserts),1)
        self.assertNotIn('discord_webhooks',inserts[0]);self.assertNotIn('instance_list',inserts[0])
        self.assertNotIn('character_',inserts[0]);self.assertNotIn('account',inserts[0])
        for table in runtime.SCHEMA_ONLY:
            self.assertTrue(any(q.startswith('CREATE TABLE ') and q.endswith('LIKE peq.'+table) for q in queries))

    def test_schema_only_rows_rejected(self):
        with patch.object(runtime,'sql',lambda q:'0\n1' if q.startswith('SELECT COUNT') else ''):
            with self.assertRaises(AssertionError):runtime.clone_tables('nightcap_balance_012345abcdef')

    def test_loader_rejects_native_errors_even_on_zero_exit_and_retains_log(self):
        for raw in (b'MySQL Error (1142) CREATE command denied to user',b"Table 'peq.discord_webhooks' doesn't exist",b'Segmentation fault',b'terminate called after throwing'):
            with self.subTest(raw=raw),tempfile.TemporaryDirectory() as folder:
                log=Path(folder)/'loader.log'
                def run(*args,**kwargs):
                    self.assertIs(kwargs['stderr'],subprocess.STDOUT)
                    kwargs['stdout'].write(raw)
                with patch.object(runtime.subprocess,'run',run):
                    with self.assertRaises(AssertionError):runtime.load_items(['inert'],log)
                self.assertEqual(log.read_bytes(),raw)

    def test_loader_nonzero_exit_retains_raw_failure(self):
        with tempfile.TemporaryDirectory() as folder:
            log=Path(folder)/'loader.log'
            def run(*args,**kwargs):
                kwargs['stdout'].write(b'loader failed')
                raise subprocess.CalledProcessError(1,['inert'])
            with patch.object(runtime.subprocess,'run',run):
                with self.assertRaises(subprocess.CalledProcessError):runtime.load_items(['inert'],log)
            self.assertEqual(log.read_bytes(),b'loader failed')

    def test_clean_loader_passes(self):
        with tempfile.TemporaryDirectory() as folder:
            log=Path(folder)/'loader.log'
            with patch.object(runtime.subprocess,'run',lambda *a,**k:k['stdout'].write(b'Loaded items successfully')):
                runtime.load_items(['inert'],log)


if __name__=='__main__':unittest.main()
