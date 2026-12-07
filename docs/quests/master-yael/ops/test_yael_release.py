"""Lifecycle fault tests use no real SQL, Docker, network or runtime."""
import json
from pathlib import Path
import tempfile
import time
import unittest

import yael_release as release
import release_operator as operator


class Policy:
    def verify(self, sql, state):
        assert state == 'after'
        return {'same': True}


class Projection:
    def verify(self, sql, state, outside):
        rt = sql.__self__
        rt.event('projection_'+state)
        assert rt.spawn_state == state
        assert outside == {'unchanged': True}


class Fake:
    def __init__(self, stage, fail=None):
        self.stage, self.fail, self.calls = stage, fail, []
        (stage/'manifest.json').write_text('{}')
        (stage/'yael-forward.sql').write_text('reviewed scoped migration')
        self.m = dict(environment='local', source='a'*40,
            files={'yael-forward.sql': release.sha(stage/'yael-forward.sql')})
        self.candidate = 'sha256:'+'b'*64
        self.prepared = dict(manifest=release.sha(stage/'manifest.json'), image=self.candidate,
            baseline=dict(started='before', workers=['worker'], config_sha256='config'),
            items={'same': True}, spawn_outside={'unchanged': True},
            spawn_rehearsal={'status': 'PASS', 'forward_sha256': self.m['files']['yael-forward.sql']})
        self.spawn_state, self.new, self.running = 'before', False, True

    def event(self, name):
        self.calls.append(name)
        if name == self.fail:
            raise RuntimeError(name)

    def sql(self, statement):
        assert statement == 'reviewed scoped migration'
        self.event('sql')
        self.spawn_state = 'after'

    def save(self, name, value):
        with (self.stage/name).open('x') as stream:
            json.dump(value, stream)

    def __getattr__(self, name):
        def call(*args):
            self.event(name)
            if name == 'stop': self.running = False
            if name == 'start': self.new, self.running = True, True
            if name == 'assert_closed' and not self.running:
                raise RuntimeError('IsLocked RPC unavailable while world is stopped')
            if name in ('assert_stopped', 'ensure_locked_boot'):
                assert not self.running, 'Stopped-runtime operation requires stopped world'
            if name in ('saved', 'market', 'boot_state'): return 'preserved'
            if name == 'backup':
                p = self.stage/'backup.gz'; p.write_bytes(b'fixture')
                return dict(path=str(p), sha256=release.sha(p), gzip_integrity=True)
            if name == 'lock_boot': return {'locked': True}
            if name == 'verify_market': return {'rotation': 1}
        return call


def check(rt, policy, prepared, projection, binary, candidate=False, closed=False):
    rt.event('candidate_check' if candidate else 'baseline_check')
    projection.verify(rt.sql, 'after' if candidate else 'before', prepared['spawn_outside'])
    return dict(started='after' if rt.new else 'before', workers=['worker'])


class YaelReleaseTests(unittest.TestCase):
    def fixture(self, fail=None):
        temporary = tempfile.TemporaryDirectory(); self.addCleanup(temporary.cleanup)
        rt = Fake(Path(temporary.name), fail)
        auth = dict(status='PASS', environment='local', source='a'*40, test='c'*40, captured_unix=time.time())
        return rt, auth

    def activate(self, rt, auth):
        release.activate_local(rt, Policy(), rt.prepared, auth, Projection(), None, check)

    def test_sql_after_backup_before_start_and_never_replay(self):
        rt, auth = self.fixture(); self.activate(rt, auth)
        for before, after in [('stop', 'backup'), ('backup', 'sql'), ('stopped_guard', 'sql'),
                              ('sql', 'select'), ('select', 'start'), ('candidate_check', 'open_admission')]:
            self.assertLess(rt.calls.index(before), rt.calls.index(after))
        self.assertEqual(rt.calls.count('sql'), 1)
        self.assertTrue((rt.stage/'deployed.json').exists())
        with self.assertRaisesRegex(AssertionError, 'Never replay'):
            self.activate(rt, auth)

    def test_faults_hold_without_inverse_or_restart(self):
        for fault in ('close_admission', 'stop', 'backup', 'lock_boot', 'stopped_guard',
                      'sql', 'projection_after', 'select', 'start', 'candidate_check', 'open_admission'):
            with self.subTest(fault=fault):
                rt, auth = self.fixture(fault)
                with self.assertRaises(RuntimeError): self.activate(rt, auth)
                self.assertIn('hold', rt.calls)
                self.assertTrue((rt.stage/'held.json').exists())
                self.assertFalse((rt.stage/'deployed.json').exists())
                self.assertLessEqual(rt.calls.count('sql'), 1)
                self.assertLessEqual(rt.calls.count('start'), 1)

    def test_preflight_or_production_refusal_no_runtime_change(self):
        rt, auth = self.fixture('assert_open_zero')
        with self.assertRaises(RuntimeError): self.activate(rt, auth)
        self.assertNotIn('close_admission', rt.calls)
        rt, auth = self.fixture(); rt.m['environment'] = 'production'
        with self.assertRaisesRegex(AssertionError, 'Production'): self.activate(rt, auth)
        self.assertFalse(rt.calls)

    def test_sql_tamper_and_missing_rehearsal_fail_closed(self):
        rt, auth = self.fixture()
        rt.prepared['spawn_rehearsal']['status'] = 'FAIL'
        with self.assertRaises(AssertionError): self.activate(rt, auth)
        self.assertFalse(rt.calls)
        rt, auth = self.fixture()
        (rt.stage/'yael-forward.sql').write_text('unexpected SQL')
        with self.assertRaises(AssertionError): self.activate(rt, auth)
        self.assertNotIn('sql', rt.calls)
        self.assertIn('hold', rt.calls)

    def test_source_ancestry_expires(self):
        rt, auth = self.fixture(); auth['captured_unix'] -= 901
        with self.assertRaises(AssertionError): self.activate(rt, auth)
        self.assertFalse(rt.calls)

    def test_stopped_sql_boundary_uses_locked_boot_not_world_rpc(self):
        rt, _ = self.fixture(); rt.running = False
        lock={'locked': True};rt.save('locked-boot.json',lock)
        release.apply_forward(rt,Projection(),rt.prepared['spawn_outside'],lock)
        self.assertNotIn('assert_closed',rt.calls)
        self.assertLess(rt.calls.index('assert_stopped'),rt.calls.index('sql'))
        self.assertLess(rt.calls.index('ensure_locked_boot'),rt.calls.index('sql'))

    def test_missing_mismatched_or_unverified_boot_lock_forbids_sql(self):
        rt, _ = self.fixture();rt.running=False
        with self.assertRaises(FileNotFoundError):
            release.apply_forward(rt,Projection(),rt.prepared['spawn_outside'],{'locked':True})
        self.assertNotIn('sql',rt.calls)
        rt.save('locked-boot.json',{'locked':False})
        with self.assertRaises(AssertionError):
            release.apply_forward(rt,Projection(),rt.prepared['spawn_outside'],{'locked':True})
        self.assertNotIn('sql',rt.calls)
        rt, _ = self.fixture('ensure_locked_boot');rt.running=False
        lock={'locked':True};rt.save('locked-boot.json',lock)
        with self.assertRaises(RuntimeError):
            release.apply_forward(rt,Projection(),rt.prepared['spawn_outside'],lock)
        self.assertNotIn('sql',rt.calls)
        self.assertFalse((rt.stage/'spawn-sql-started.json').exists())

    def test_package_authentication_rejects_file_drift_and_production(self):
        temporary=tempfile.TemporaryDirectory(); self.addCleanup(temporary.cleanup)
        stage=Path(temporary.name)
        names={'yael-before.json','yael-after.json','yael-forward.sql','yael-rollback.sql',
               'yael-rehearsal.json','yael_release.py','binary_release.py','projection.json','zone'}
        for name in names:(stage/name).write_bytes(b'fixture')
        (stage/'release_operator.py').write_bytes(Path(operator.__file__).read_bytes())
        m=dict(kind='master-yael-spawn-v1',environment='local',helpers={},
               binaries={'zone':release.sha(stage/'zone')},
               files={p.name:release.sha(p) for p in stage.iterdir()})
        (stage/'manifest.json').write_text(json.dumps(m))
        pin=release.sha(stage/'manifest.json')
        self.assertEqual(operator.authenticate(stage,pin),m)
        (stage/'yael-forward.sql').write_bytes(b'tampered')
        with self.assertRaises(AssertionError):operator.authenticate(stage,pin)
        (stage/'yael-forward.sql').write_bytes(b'fixture')
        m['environment']='production';(stage/'manifest.json').write_text(json.dumps(m))
        with self.assertRaisesRegex(AssertionError,'LocalDev'):
            operator.authenticate(stage,release.sha(stage/'manifest.json'))

    def test_outside_hash_detects_unrelated_row_or_schema_drift(self):
        p=object.__new__(release.SpawnProjection)
        columns=[['id','int(11)','NO','PRI','NULL','']]
        p.before={'schemas':{t:{'columns':columns} for t in release.SCOPES}}
        def sql(q):
            return '\t'.join(columns[0]) if q.startswith('SHOW ') else 'a'*64+'\n'+'b'*64
        baseline=p.outside(sql)
        self.assertTrue(all(v['rows']==2 for v in baseline.values()))
        def changed(q):return sql(q).replace('b'*64,'c'*64)
        self.assertNotEqual(baseline,p.outside(changed))
        def schema(q):return sql(q).replace('int(11)','bigint(20)')
        with self.assertRaisesRegex(AssertionError,'schema drift'):p.outside(schema)


    def test_retained_sql_strips_only_final_empty_extra(self):
        rows=[['id','int(11)','NO','PRI','NULL','auto_increment'],
              ['wp_spawns','tinyint(1) unsigned','NO','','0','']]
        raw='\n'.join('\t'.join(row) for row in rows)+'\n'
        self.assertEqual(release.parse_columns(raw),rows)
        self.assertEqual(release.parse_columns(raw.strip()),rows)
        for field,value in ((1,'int(11)'),(2,'YES'),(3,'MUL'),(4,'1'),(5,'STORED GENERATED')):
            changed=[r.copy() for r in rows];changed[-1][field]=value
            output='\n'.join('\t'.join(r) for r in changed).strip()
            self.assertNotEqual(release.parse_columns(output),rows)
        with self.assertRaisesRegex(AssertionError,'Malformed'):
            release.parse_columns('id\tint(11)\tNO\tPRI\tNULL\n'+'\t'.join(rows[-1]))
        with self.assertRaisesRegex(AssertionError,'Malformed'):
            release.parse_columns('wp_spawns\ttinyint(1) unsigned\tNO\t')


if __name__ == '__main__':
    unittest.main()
