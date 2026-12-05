"""Offline rejection of AA-baseline, paired operator, and provenance drift."""
import ast
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import aa_baseline as pins
import paired_binding_v7 as binding
import activate_production_v7 as op

HERE=Path(__file__).resolve().parent


def fixture():
    files={name:hashlib.sha256(name.encode()).hexdigest() for name in binding.SHARED+
        ('release.py','release_core.py','aa_catalog.py','aa_baseline.py','aa_catalog_check.py','aa_preserving_runtime.py','native_world_probe.py',
         'runtime-contract-before.json','runtime-contract-after.json','cache-validator','lantern-after.json',
         'baseline-capture.json','preimages.json.gz')}
    files['zone']=binding.ZONE
    baseline=dict(image=pins.IMAGE,restarts=0,binaries=dict(pins.BINARIES),cache=dict(pins.CACHE),
                  runtime=dict(pins.RUNTIME),publication={'channels':{'channel.json':pins.CHANNEL}})
    capture='c'*40;packaging='d'*40
    m=dict(kind='item-zone-pair',environment='production',source=pins.DELTA_SOURCE,baseline=baseline,
        files=files,binaries={'zone':binding.ZONE},source_semantics=binding.SEMANTICS,
        source_provenance=dict(pins.provenance(packaging),capture_source=capture))
    build=dict(status='PASS',target='production-aa',baseline=dict(pins.BINARIES),binaries={'zone':binding.ZONE},
        shared_memory_sha256=pins.BINARIES['shared_memory'],
        runtime_contract_sha256=files['runtime-contract-after.json'],
        before_runtime_contract_sha256=files['runtime-contract-before.json'],
        cache_validator_sha256=files['cache-validator'],last_lantern_catalog_sha256=files['lantern-after.json'],
        headers={'dungeon_contract.h':'a'*64,'last_lantern_catalog.h':'b'*64})
    aa=dict(baseline_sha256=files['baseline-capture.json'],preimages_sha256=files['preimages.json.gz'],
        provenance=pins.provenance(capture),tables={k:{} for k in ('aa_ability','aa_ranks','aa_rank_effects','aa_rank_prereqs')})
    lm=dict(kind='item-zone-pair',environment='local',source=pins.DELTA_SOURCE,files=dict(files))
    lm['files']['release.py']=files['release_core.py'];lm['files']['zone']='e'*64
    local=dict(result='PASS',workers=12,admission_open=True,errors={'native':0,'quest':0,'database':0},
        source=pins.DELTA_SOURCE,manifest_sha256='f'*64,policy_sha256=files['item_stat_rounding.py'],
        contract_sha256=files['runtime-contract-after.json'],zone_sha256=lm['files']['zone'],headers=build['headers'])
    local.update(native_user_probe_sha256=files['native_world_probe.py'],
        native_user_probe_source='docs/items/stat-rounding-20261205/native_world_probe.py',
        continuation_v2_manifest_sha256='a'*64,continuation_v2_terminal_sha256='b'*64,continuation_v2_helper_sha256='c'*64)
    return m,build,aa,lm,local


class ProductionBindingTests(unittest.TestCase):
    def test_exact_aa_baseline(self):
        m,b,a,_,_=fixture();binding.production_binding(m,b,a)
    def test_reject_wrong_image_world_zone_loader_cache_or_channel(self):
        for field in ('image','world','zone','shared_memory','items','spells','channel'):
            with self.subTest(field=field):
                m,b,a,_,_=fixture()
                if field=='image':m['baseline']['image']='wrong'
                elif field in pins.BINARIES:m['baseline']['binaries'][field]='wrong'
                elif field in pins.CACHE:m['baseline']['cache'][field]='wrong'
                else:m['baseline']['publication']['channels']['channel.json']='wrong'
                with self.assertRaises(AssertionError):binding.production_binding(m,b,a)
    def test_reject_wrong_candidate_or_preserved_native_base(self):
        for field in ('binaries','baseline','shared_memory_sha256','target'):
            with self.subTest(field=field):
                m,b,a,_,_=fixture();b[field]='wrong'
                with self.assertRaises(AssertionError):binding.production_binding(m,b,a)
    def test_reject_delta_or_provenance_drift(self):
        for field in ('source','source_semantics','rounding_delta_source','baseline_source','baseline_evidence_source','capture_source'):
            with self.subTest(field=field):
                m,b,a,_,_=fixture()
                if field in ('source','source_semantics'):m[field]='wrong'
                else:m['source_provenance'][field]='wrong'
                with self.assertRaises(AssertionError):binding.production_binding(m,b,a)
    def test_reject_aa_capture_binding_or_missing_table(self):
        for field in ('baseline_sha256','preimages_sha256','provenance','tables'):
            with self.subTest(field=field):
                m,b,a,_,_=fixture();a[field]={} if field in ('provenance','tables') else 'wrong'
                with self.assertRaises(AssertionError):binding.production_binding(m,b,a)


class LocalBindingTests(unittest.TestCase):
    def test_reject_probe_drift_or_missing_hold_resolution(self):
        for field in ('native_user_probe_sha256','native_user_probe_source','continuation_v2_manifest_sha256','continuation_v2_terminal_sha256','continuation_v2_helper_sha256'):
            with self.subTest(field=field):
                m,b,_,lm,local=fixture();local[field]='wrong'
                with self.assertRaises(AssertionError):binding.local_binding(local,lm,m,b,'f'*64)
    def test_exact_core_and_shared_runtime(self):
        m,b,_,lm,local=fixture();binding.local_binding(local,lm,m,b,'f'*64)
    def test_reject_core_or_each_shared_runtime_drift(self):
        for name in binding.SHARED+('release_core.py',):
            with self.subTest(name=name):
                m,b,_,lm,local=fixture();m['files'][name]='9'*64
                with self.assertRaises(AssertionError):binding.local_binding(local,lm,m,b,'f'*64)
    def test_reject_wrong_local_source_manifest_contract_zone_or_headers(self):
        for field in ('source','manifest_sha256','policy_sha256','contract_sha256','zone_sha256','headers'):
            with self.subTest(field=field):
                m,b,_,lm,local=fixture();local[field]={} if field=='headers' else '9'*64
                with self.assertRaises(AssertionError):binding.local_binding(local,lm,m,b,'f'*64)
    def test_reject_failed_local_runtime(self):
        for field,value in (('result','FAILED'),('workers',11),('admission_open',False),('errors',{'native':1,'quest':0,'database':0})):
            with self.subTest(field=field):
                m,b,_,lm,local=fixture();local[field]=value
                with self.assertRaises(AssertionError):binding.local_binding(local,lm,m,b,'f'*64)


class SourcesTests(unittest.TestCase):
    def test_candidate_checks_ancestry_and_exact_packaging_without_main_promotion(self):
        m,*_=fixture();raw=b'reviewed\n';m['packaging_wrapper_sha256']=hashlib.sha256(raw).hexdigest()
        for name in ('aa_baseline.py','aa_catalog.py','aa_catalog_check.py','aa_preserving_runtime.py','release.py','native_world_probe.py'):
            m['files'][name]=hashlib.sha256(raw).hexdigest()
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);p=root/'docs/items/stat-rounding-20261205';p.mkdir(parents=True)
            for name in ('package_production_aa.py','capture_production_aa.py','capture_aa.py','aa_baseline.py','aa_catalog.py','aa_catalog_check.py','aa_preserving_runtime.py','release_aa.py','native_world_probe.py'):
                (p/name).write_bytes(raw)
            def output(command,**kwargs):return 'e'*40 if command[1]=='rev-parse' else raw
            with patch.object(binding.subprocess,'check_output',side_effect=output),patch.object(binding.subprocess,'run') as run:
                self.assertEqual(binding.candidate_sources(m,root),'e'*40)
                self.assertEqual([c.args[0][-2:] for c in run.call_args_list],[[pins.DELTA_SOURCE,'d'*40],['c'*40,'d'*40]])
                (p/'aa_catalog.py').write_bytes(b'drift')
                with self.assertRaises(AssertionError):binding.candidate_sources(m,root)

    def test_both_delta_and_packaging_must_be_main_ancestors(self):
        m,*_=fixture();main='e'*40
        with patch.object(binding.subprocess,'check_output',return_value=main),patch.object(binding.subprocess,'run') as run:
            self.assertEqual(binding.sources(m,Path('.')),main)
            self.assertEqual([c.args[0][-2:] for c in run.call_args_list],
                [[pins.DELTA_SOURCE,main],['d'*40,main],['c'*40,'d'*40]])
            self.assertTrue(all(c.kwargs['check'] for c in run.call_args_list))
    def test_packaging_not_on_main_stops_before_transport(self):
        m,*_=fixture()
        with patch.object(binding.subprocess,'check_output',return_value='e'*40),patch.object(binding.subprocess,'run',
                side_effect=[None,subprocess.CalledProcessError(1,['git'])]):
            with self.assertRaises(subprocess.CalledProcessError):binding.sources(m,Path('.'))


class WrapperTests(unittest.TestCase):
    def test_activation_uses_core_api_and_aa_runtime_but_launches_wrapper(self):
        m,b,a,lm,local=fixture()
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);here=root/'evidence';here.mkdir();art=root/'artifacts/stat-rounding-20261205'
            lp=art/'release-local-v3';pp=art/'release-production-v7';lp.mkdir(parents=True);pp.mkdir()
            (lp/'manifest.json').write_text(json.dumps(lm));(pp/'manifest.json').write_text(json.dumps(m))
            local['manifest_sha256']=binding.sha(lp/'manifest.json');(here/'local-verified.json').write_text(json.dumps(local))
            with patch.object(op,'ROOT',root),patch.object(op,'HERE',here),patch.object(binding,'package',return_value=(m,b,a)),\
                 patch.object(binding,'manifest_files',return_value=lm),patch.object(binding,'sources',return_value='e'*40),\
                 patch.object(op,'local_retry',return_value=({'status':'PASS'},b'# pure verifier')) ,\
                 patch.object(op,'remote',side_effect=RuntimeError('transport sentinel')) as remote:
                with self.assertRaisesRegex(RuntimeError,'transport sentinel'):op.start()
                code=remote.call_args.args[0];compile(code,'remote-start','exec')
                self.assertIn('import release_core as release',code)
                self.assertIn('from aa_preserving_runtime import Runtime',code)
                self.assertNotIn('import paired_binding_v7',code)
                self.assertIn("str(p/'release.py'),'activate'",code)
                self.assertIn('rt.assert_open_zero();rt.check_locks();rt.storage()',code)
                self.assertIn('rt.snapshot()',code)
                self.assertIn(binding.sha(pp/'manifest.json'),code)
                self.assertLess(code.index('retry_resolution=retry_ns'),code.index("release.save('activation-request.json'"))
                self.assertLess(code.index('retry_resolution=retry_ns'),code.index('systemd-run'))
                self.assertIn('retry_resolution=retry_resolution',code)
    def test_stage_and_status_remote_programs_compile_without_checkout_imports(self):
        m,*_=fixture()
        for name in ('stage_production_v7.py','prepare_status_v7.py'):
            with self.subTest(name=name):
                tree=ast.parse((HERE/name).read_text(encoding='utf8'))
                code=next(n.value for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='code' for t in n.targets))
                value=eval(compile(ast.Expression(code),name,'eval'),dict(m=m,manifest=m,pin='a'*64,expected='a'*64,main='e'*40))
                compile(value,'remote-'+name,'exec')
                self.assertNotIn('import paired_binding_v7',value)
                self.assertIn('release-production-v7',value)
                self.assertNotIn('release-production-v5',value)
    def test_collect_only_records_aa_proof_after_wrapper_verify_pass(self):
        m,b,a,_,_=fixture()
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);here=root/'evidence';here.mkdir();package=root/'artifacts/stat-rounding-20261205/release-production-v7';package.mkdir(parents=True)
            (package/'manifest.json').write_text(json.dumps(m))
            with patch.object(op,'ROOT',root),patch.object(op,'HERE',here),patch.object(binding,'package',return_value=(m,b,a)),\
                 patch.object(binding,'sources',return_value='e'*40),patch.object(op,'local_retry',return_value=({'status':'PASS'},b'# pure verifier')),\
                 patch.object(op,'remote',side_effect=RuntimeError('transport sentinel')) as remote:
                with self.assertRaisesRegex(RuntimeError,'transport sentinel'):op.collect()
                code=remote.call_args.args[0];compile(code,'remote-collect','exec')
                self.assertNotIn('import paired_binding_v7',code)
                self.assertLess(code.index("str(p/'release.py'),'verify'"),code.index('aa=check('))
                self.assertLess(code.index('if r.returncode:'),code.index('aa=check('))
                self.assertIn('source_provenance=',code);self.assertIn('source_semantics=',code)
                self.assertIn('aa_catalog_preservation=aa',code)
                self.assertIn('current-AA balance evidence is recorded separately',code)
                self.assertLess(code.index('retry_resolution=retry_ns'),code.index("str(p/'release.py'),'verify'"))
                self.assertIn("activation_request['retry_resolution']==retry_resolution",code)
                self.assertIn('retry_resolution=retry_resolution',code)


class RetryBindingTests(unittest.TestCase):
    def test_local_retry_requires_exact_files_status_and_main_binding(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);here=root/'evidence';here.mkdir()
            proofdir=root/'artifacts/stat-rounding-20261205/production-v7-prepare-retry-proof';proofdir.mkdir(parents=True)
            names=['manifest.json','image-built.json','prepare-request.json','prepare.log','prepare_retry_v7_remote.py','request.json','started.json','terminal.json','prepared.json']
            for name in names:(proofdir/name).write_bytes(name.encode())
            source=b'# reviewed verifier\n';(here/'verify_prepare_retry_v7.py').write_bytes(source)
            resolution=dict(status='PASS',manifest_sha256='a'*64,reviewed_source='69fcaa3667f4a22e9eba9a51f2900ed0c10dfdf8')
            status=dict(result='PASS',prepared=True,retry_verifier_sha256=hashlib.sha256(source).hexdigest(),retry_resolution=resolution,manifest_sha256='a'*64)
            path=here/'production-paired-v7-prepare-status.json';path.write_text(json.dumps(status))
            with patch.object(op,'ROOT',root),patch.object(op,'HERE',here),patch.object(op.retry_proof,'verify',return_value=resolution) as verify,patch.object(op.subprocess,'check_output',return_value=source),patch.object(op.subprocess,'run') as run:
                self.assertEqual(op.local_retry('b'*40),(resolution,source))
                self.assertEqual(len(verify.call_args.args[0]),9)
                self.assertEqual(run.call_args.args[0][-2:],[resolution['reviewed_source'],'b'*40])
                self.assertTrue(run.call_args.kwargs['check'])
                status['prepared']=False;path.write_text(json.dumps(status))
                with self.assertRaises(AssertionError):op.local_retry('b'*40)
                status['prepared']=True;path.write_text(json.dumps(status))
                with patch.object(op.subprocess,'check_output',return_value=b'drift'):
                    with self.assertRaises(AssertionError):op.local_retry('b'*40)
                with patch.object(op.subprocess,'run',side_effect=subprocess.CalledProcessError(1,['git'])):
                    with self.assertRaises(subprocess.CalledProcessError):op.local_retry('b'*40)
                with patch.object(op.retry_proof,'verify',side_effect=AssertionError('tampered prepared')):
                    with self.assertRaises(AssertionError):op.local_retry('b'*40)

    def test_remote_rejects_running_retry_or_changed_resolution(self):
        for running,drift in [(True,False),(False,True),(False,False)]:
            resolution={'status':'PASS'}
            source=b"UNIT='retry1'\ndef verify(files):return {'status':'PASS'}\n"
            if drift:source=source.replace(b"'PASS'",b"'FAIL'")
            class FakePath:
                parent=None
                def __truediv__(self,name):return self
                def read_bytes(self):return b'receipt'
            path=FakePath();path.parent=path
            env=dict(p=path,subprocess=subprocess)
            with patch.object(subprocess,'check_output',return_value='active' if running else 'inactive'):
                if running or drift:
                    with self.assertRaises(AssertionError):exec(op.retry_auth_code(resolution,source),env)
                else:
                    exec(op.retry_auth_code(resolution,source),env)
                    self.assertEqual(env['retry_resolution'],resolution)


if __name__=='__main__':unittest.main()
