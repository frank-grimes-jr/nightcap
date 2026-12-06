"""Failure-path tests; no runtime or network access."""
import json
import importlib.util
from pathlib import Path
import tempfile
import unittest
import shutil
import subprocess
import sys
from unittest.mock import patch
import binary_release as release
import package


class Policy:
    def verify(self, sql, state):
        assert state == 'after'
        return {'items': 'same'}


class Fake:
    def __init__(self, stage, fail=None):
        self.stage, self.fail, self.calls = stage, fail, []
        self.m = dict(source='a'*40, environment='local')
        self.candidate = 'sha256:'+'b'*64
        self.prepared = dict(manifest=release.sha(stage/'manifest.json'), image=self.candidate,
            items={'items': 'same'}, baseline={'started': 'before', 'workers': ['worker'], 'config_sha256': 'config'})
        self.new = False
    def save(self, name, value):
        with (self.stage/name).open('x') as f:
            json.dump(value, f)
    def __getattr__(self, name):
        if name in ('apply', 'sql_file', 'rehearsal'):
            raise AssertionError('Forbidden mutation method accessed')
        def call(*args):
            self.calls.append((name, args))
            if name == self.fail:
                raise RuntimeError(name)
            if name == 'start':
                self.new = True
            if name in ('saved', 'market', 'boot_state'):
                return 'unchanged'
            if name == 'backup':
                p = self.stage/'backup.gz'
                p.write_bytes(b'backup')
                return dict(path=str(p), sha256=release.sha(p), gzip_integrity=True)
            if name == 'lock_boot':
                return {'locked': True}
            if name == 'verify_market':
                return {'rotation': 1}
        return call


def check(rt, policy, prepared, candidate=False, closed=False):
    if candidate and rt.fail == 'verify':
        raise RuntimeError('verification failed')
    return {'started': 'after' if rt.new else 'before', 'workers': ['worker']}


class BinaryReleaseTests(unittest.TestCase):
    def exercise(self, fail=None):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        stage = Path(tmp.name)
        (stage/'manifest.json').write_text('{}')
        rt = Fake(stage, fail)
        auth = dict(status='PASS', source='a'*40, test='c'*40, environment='local', captured_unix=release.time.time())
        return rt, auth

    def test_success_has_no_sql_or_cache_actions(self):
        rt, auth = self.exercise()
        release.activate(rt, Policy(), rt.prepared, auth, check)
        self.assertTrue((rt.stage/'deployed.json').exists())
        names = [name for name, args in rt.calls]
        self.assertLess(names.index('backup'), names.index('select'))
        self.assertLess(names.index('verify_market'), names.index('open_admission'))
        self.assertNotIn('apply', names)
        with self.assertRaisesRegex(AssertionError, 'Never replay'):
            release.activate(rt, Policy(), rt.prepared, auth, check)

    def test_failures_hold_without_rollback_or_restart(self):
        for method, stop in [('close_admission', False), ('stop', True), ('backup', True),
                             ('select', True), ('start', True), ('verify', True), ('open_admission', False)]:
            with self.subTest(method=method):
                rt, auth = self.exercise(method)
                with self.assertRaises(RuntimeError):
                    release.activate(rt, Policy(), rt.prepared, auth, check)
                self.assertTrue((rt.stage/'held.json').exists())
                self.assertIn(('hold', (stop,)), rt.calls)
                self.assertLessEqual(sum(name == 'start' for name, args in rt.calls), 1)
                self.assertFalse((rt.stage/'deployed.json').exists())

    def test_preflight_failure_does_not_close_admission(self):
        rt, auth = self.exercise('assert_open_zero')
        with self.assertRaises(RuntimeError):
            release.activate(rt, Policy(), rt.prepared, auth, check)
        self.assertFalse((rt.stage/'activation-started.json').exists())
        self.assertNotIn('close_admission', [name for name, args in rt.calls])

    def test_production_requires_main_and_local_validation(self):
        rt, auth = self.exercise()
        rt.m['environment'] = 'production'
        auth['environment'] = 'production'
        with self.assertRaises(KeyError):
            release.activate(rt, Policy(), rt.prepared, auth, check)
        self.assertFalse(rt.calls)

    def test_storage_minima_and_shared_disk_are_additive(self):
        value = release.space_requirements(1000, 100, 10**12, 10**12)
        self.assertGreater(value['root_required'], 1200*release.MIB)
        for root, archive in ((value['root_required']-1, 10**12), (10**12, value['archive_required']-1)):
            with self.assertRaises(AssertionError):
                release.space_requirements(1000, 100, root, archive)
        need = value['root_required']+value['archive_required']
        with self.assertRaises(AssertionError):
            release.space_requirements(1000, 100, need-1, need-1, True)
        release.space_requirements(1000, 100, need, need, True)

    def test_migration_methods_rejected(self):
        Runtime = release.runtime_class(object)
        rt = Runtime()
        for name in ('apply', 'sql_file', 'rehearsal'):
            with self.assertRaises(AssertionError):
                getattr(rt, name)()

    def test_local_ancestry_requires_test_not_main(self):
        with patch.object(release.subprocess, 'check_output', side_effect=[('c'*40+'\trefs/heads/test\n').encode(), ('c'*40).encode()]), patch.object(release.subprocess, 'run') as run:
            result = release.ancestry('.', 'a'*40, 'local')
        self.assertEqual(result['test'], 'c'*40)
        self.assertNotIn('main', result)
        self.assertEqual(run.call_count, 1)

    def test_stale_remote_tracking_ref_is_rejected(self):
        with patch.object(release.subprocess, 'check_output', side_effect=[('c'*40+'\trefs/heads/test\n').encode(), ('d'*40).encode()]), patch.object(release.subprocess, 'run') as run:
            with self.assertRaisesRegex(AssertionError, 'Fetch current'):
                release.ancestry('.', 'a'*40, 'local')
        run.assert_not_called()

    def receipt_chain(self):
        raw = {}
        def save(name, value):
            raw[name] = json.dumps(value, indent=2)+'\r\n'
        def digest(name):
            return release.hashlib.sha256(raw[name].encode()).hexdigest()
        m = dict(kind='direct-heal-binary-only-v1', environment='local', source='a'*40,
                 baseline={'image': 'old-image', 'binaries': {'zone': 'old', 'world': 'world'}},
                 binaries={'zone': 'new'}, aa_catalog={}, native_binding={'attack.cpp': 'pin'})
        save('manifest.json', m)
        save('image-built.json', {'image': 'candidate', 'binaries': {'zone': 'new', 'world': 'world'}})
        save('prepared.json', dict(status='PASS', manifest=digest('manifest.json'), baseline=m['baseline'],
             aa_catalog={}, image='candidate', image_built_sha256=digest('image-built.json')))
        save('activation-started.json', {'manifest': digest('manifest.json')})
        save('verified-closed.json', {'started': 'now'})
        save('opening.json', {'image': 'candidate'})
        save('deployed.json', dict(status='PASS', manifest=digest('manifest.json'), image='candidate', source=m['source']))
        save('independent-verified.json', dict(status='PASS', manifest=digest('manifest.json'), image='candidate',
             source=m['source'], native_binding=m['native_binding'], prepared_sha256=digest('prepared.json'),
             deployed_sha256=digest('deployed.json'), started='now', workers=[[n, n, 'new'] for n in range(12)]))
        return dict(receipts=raw, independent_sha256=digest('independent-verified.json'))

    def test_actual_local_chain_retains_windows_bytes(self):
        value = self.receipt_chain()
        self.assertEqual(release.validate_local(value)['image'], 'candidate')
        for name in ('prepared.json', 'deployed.json', 'image-built.json', 'independent-verified.json'):
            with self.subTest(name=name):
                tampered = json.loads(json.dumps(value))
                tampered['receipts'][name] += ' '
                with self.assertRaises(AssertionError):
                    release.validate_local(tampered)

    def test_summary_is_not_a_local_validation_chain(self):
        with self.assertRaises(KeyError):
            release.validate_local({'status': 'PASS', 'source': 'a'*40, 'independent_sha256': 'b'*64})

    def test_local_helpers_use_authenticated_install_envelope(self):
        manifest = {'files': {'content.py': 'content-pin'}}
        envelope = {'manifest_sha256': 'manifest-pin', 'files': {'native_world_probe.py': 'native-pin', 'install_local.py': 'core-pin'}}
        self.assertEqual(package.helper_pin('native_world_probe.py', manifest, envelope), 'native-pin')
        self.assertEqual(package.helper_pin('install_core.py', manifest, envelope), 'core-pin')
        self.assertEqual(package.helper_pin('content.py', manifest, envelope), 'content-pin')
        with self.assertRaisesRegex(AssertionError, 'Unauthenticated'):
            package.helper_pin('native_world_probe.py', manifest)

    def test_prepared_auth_rejects_status_baseline_catalog_and_image_chain_drift(self):
        spec = importlib.util.spec_from_file_location('binary_operator_test', Path(__file__).with_name('release_operator.py'))
        op = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(op)
        for change in (None, 'status', 'baseline', 'aa_catalog', 'image', 'image_built_sha256'):
            with self.subTest(change=change), tempfile.TemporaryDirectory() as folder:
                stage = Path(folder)
                chain = self.receipt_chain()['receipts']
                for name, raw in chain.items():
                    (stage/name).write_bytes(raw.encode())
                m = json.loads(chain['manifest.json'])
                if change:
                    p = json.loads(chain['prepared.json'])
                    p[change] = 'tampered'
                    (stage/'prepared.json').write_text(json.dumps(p))
                args = (stage, release.sha(stage/'manifest.json'), release.sha(stage/'prepared.json'), m, release.sha)
                if change:
                    with self.assertRaises(AssertionError):
                        op.authenticate_prepared(*args)
                else:
                    self.assertEqual(op.authenticate_prepared(*args)['status'], 'PASS')

    def test_native_measurement_requires_exact_target_candidate_cache_and_results(self):
        with tempfile.TemporaryDirectory() as folder:
            stage = Path(folder)
            native = stage/'candidate.json'
            proof = dict(target='local', baseline='old', zone='new', source_after='source', patch_sha256='patch')
            native.write_text(json.dumps(proof))
            (stage/'measurement').mkdir()
            for name in ('baseline', 'candidate'):
                (stage/'measurement'/(name+'.json')).write_text('{}')
            baseline = {'cache': {'spells': 'spell', 'items': 'item'}}
            value = dict(proof, status='PASS', candidate_receipt_sha256=release.sha(native), no_equipment=True,
                         attempts_per_mode=100, class_spell_pairs=1, spell_cache_sha256='spell', item_cache_sha256='item',
                         raw_results={n: release.sha(stage/'measurement'/(n+'.json')) for n in ('baseline','candidate')})
            with self.assertRaises(FileNotFoundError):
                package.verify_measurement(native, proof, baseline)
            for field in (None, 'status', 'target', 'zone', 'source_after', 'patch_sha256', 'candidate_receipt_sha256',
                          'no_equipment', 'attempts_per_mode', 'class_spell_pairs', 'spell_cache_sha256', 'item_cache_sha256'):
                with self.subTest(field=field):
                    candidate = dict(value)
                    if field:
                        candidate[field] = ''
                    (stage/'measurement.json').write_text(json.dumps(candidate))
                    if field:
                        with self.assertRaises(AssertionError):
                            package.verify_measurement(native, proof, baseline)
                    else:
                        package.verify_measurement(native, proof, baseline)
            (stage/'measurement.json').write_text(json.dumps(value))
            (stage/'measurement/candidate.json').write_text('{"tampered":true}')
            with self.assertRaises(AssertionError):
                package.verify_measurement(native, proof, baseline)

    def test_actual_sealed_helper_sets_construct_corrected_policy_without_runtime_io(self):
        retained = Path('E:/EQ_Local_Dev/_worktrees/item-stat-rounding-scope-20261206/artifacts/item-stat-rounding-scope-20261206')
        for name in ('install-local-v1', 'release-production-v2'):
            with self.subTest(environment=name), tempfile.TemporaryDirectory() as folder:
                source, stage = retained/name, Path(folder)
                m = json.loads((source/'manifest.json').read_bytes())
                e = json.loads((source/'install-envelope.json').read_bytes()) if name == 'install-local-v1' else None
                for helper in package.HELPERS:
                    self.assertEqual(release.sha(source/helper), package.helper_pin(helper, m, e))
                    shutil.copyfile(source/helper, stage/helper)
                code = "from pathlib import Path; import content; p=content.Policy(Path('correction.json.gz')); assert p.ids and p.rows and p.columns; print(len(p.ids))"
                passed = subprocess.run([sys.executable, '-B', '-c', code], cwd=stage, capture_output=True, text=True)
                self.assertEqual(passed.returncode, 0, passed.stderr)
                self.assertGreater(int(passed.stdout), 0)
                # Demonstrate that omitting this authenticated dependency fails.
                (stage/'projection.json').unlink()
                missing = subprocess.run([sys.executable, '-B', '-c', code], cwd=stage, capture_output=True, text=True)
                self.assertNotEqual(missing.returncode, 0)
                self.assertIn('projection.json', missing.stderr)


if __name__ == '__main__':
    unittest.main()
