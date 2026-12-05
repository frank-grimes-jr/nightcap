"""Offline release failure paths and exact native-byte fixtures; no Docker/DB IO."""
import copy
import gzip
import hashlib
import json
import subprocess
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / 'tools'))
import item_stat_rounding as rounding
import content
import release
import package


def item(ident=1, **values):
    row = dict(id=ident, Name='Test', itemclass=0, slots=1, augtype=0,
               **{field: 0 for field in rounding.FIELDS})
    row.update(values)
    row.update(before_hash='a'*64, after_hash='b'*64)
    return row


def policy(path, row):
    value = {'columns': sorted(set(row)-{'before_hash', 'after_hash'}), 'items': [row]}
    path.write_bytes(gzip.compress(json.dumps(value).encode()))
    return content.Policy(path)


def layout():
    fields = {}
    offset = 4
    for name in sorted(rounding.FIELDS):
        fmt = 'b' if name in rounding.PRIMARY else 'i'
        fields[name] = dict(offset=offset, format=fmt)
        offset += struct.calcsize('<'+fmt)
    return dict(size=offset+8, ID=0, fields=fields)


def cache(path, typed, rows):
    slots, capacity = 8, len(rows)+1
    size = typed['size']
    raw = bytearray(20 + slots*4 + size*capacity)
    struct.pack_into('<IIII', raw, 0, len(raw)-8, slots, capacity, len(rows))
    for ident in range(slots):
        struct.pack_into('<I', raw, 16+ident*4, 0xffffffff)
    for index, row in enumerate(rows):
        struct.pack_into('<I', raw, 16+row['id']*4, index)
        start = 16+slots*4+size*index
        struct.pack_into('<I', raw, start, row['id'])
        for field, entry in typed['fields'].items():
            value = row[field]
            if entry['format'] == 'b':
                value = ((value+128) % 256)-128
            struct.pack_into('<'+entry['format'], raw, start+entry['offset'], value)
        raw[start+size-1] = 123  # protected sentinel outside every allowed field
    path.write_bytes(raw)


class ContentTests(unittest.TestCase):
    def test_all_24_typed_fields_and_inverse(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            row = item(**{name: 1 for name in rounding.FIELDS})
            p = policy(root/'p.gz', row)
            typed = layout()
            cache(root/'a', typed, [row, item(2)])
            cache(root/'b', typed, [rounding.apply(row), item(2)])
            self.assertEqual(content.cache_check(root/'a', root/'b', typed, p)['changed'], 1)
            self.assertEqual(content.cache_check(root/'b', root/'a', typed, p, reverse=True)['unchanged'], 1)

    def test_legacy_overflow_boundaries_and_negative_preserved(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            row = item(hp=1, astr=200, asta=126, aagi=127, adex=-3, mana=-1)
            p = policy(root/'p.gz', row)
            typed = layout()
            self.assertEqual(set(p.deltas[1]), {'hp'})
            cache(root/'a', typed, [row]); cache(root/'b', typed, [rounding.apply(row)])
            content.cache_check(root/'a', root/'b', typed, p)

    def test_adjacent_byte_and_unrelated_record_drift_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); row = item(astr=1); p = policy(root/'p.gz', row); typed = layout()
            cache(root/'a', typed, [row, item(2)])
            for rows in ([rounding.apply(row), item(2, hp=1)], [dict(rounding.apply(row), asta=1), item(2)]):
                cache(root/'b', typed, rows)
                with self.assertRaises(AssertionError):content.cache_check(root/'a', root/'b', typed, p)

    def test_missing_cache_and_bad_size_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); row = item(hp=1); p = policy(root/'p.gz', row); typed = layout()
            cache(root/'a', typed, [row]); cache(root/'b', typed, [item(2)])
            with self.assertRaises(AssertionError):content.cache_check(root/'a', root/'b', typed, p)
            wrong = copy.deepcopy(typed); wrong['size'] += 8
            with self.assertRaises(AssertionError):content.cache_check(root/'a', root/'a', wrong, p)

    def test_wrong_primary_width_overlap_and_out_of_bounds_rejected(self):
        for change in ('width', 'overlap', 'bounds'):
            typed = layout()
            if change == 'width':typed['fields']['astr']['format'] = 'i'
            elif change == 'overlap':typed['fields']['astr']['offset'] = typed['fields']['asta']['offset']
            else:typed['fields']['astr']['offset'] = typed['size']
            with self.assertRaises(AssertionError):content.validate_layout(typed)

    def test_full_hash_scan_tracks_outside_and_rejects_drift(self):
        with tempfile.TemporaryDirectory() as temp:
            p = policy(Path(temp)/'p.gz', item(hp=1))
            output = ['1\t'+'a'*64, '2\t'+'c'*64]
            def sql(query, db):
                return '\n'.join(p.columns) if query.startswith('SHOW') else '\n'.join(output)
            before = p.verify(sql, 'before')
            output[0] = '1\t'+'b'*64
            self.assertEqual(p.verify(sql, 'after'), before)
            output[1] = '2\t'+'d'*64
            self.assertNotEqual(p.verify(sql, 'after'), before)
            output[0] = '1\t'+'e'*64
            with self.assertRaises(AssertionError):p.verify(sql, 'either')
            output[:] = ['2\t'+'c'*64]
            with self.assertRaises(AssertionError):p.verify(sql, 'before')


class FakePolicy:
    ids = [1]
    def __init__(self, rt):self.rt = rt
    def verify(self, sql, state):
        assert state == 'either' or state == self.rt.side
        return {'outside': self.rt.outside}


class FakeRuntime:
    def __init__(self, stage):
        self.stage = stage
        self.events = []
        self.side, self.outside, self.admitted, self.running = 'before', 'fixed', True, True
        self.player_count = 0
        self.fail = None
        self.saved_value = {'players': 'hash', 'zone': 'hash'}
        self.boot = 0
        self.restarts = 0
        self.config = 'original'
        self.backup_path = stage/'backup.gz'; self.backup_path.write_bytes(b'fixture backup')

    def event(self, name):
        self.events.append(name)
        if self.fail == name:raise RuntimeError(name)
    def snapshot(self):
        self.event('snapshot')
        return dict(image='unchanged', binaries={'zone':'same'}, cache={'items':'new' if self.side=='after' else 'old', 'spells':'same'},
                    runtime='same', publication='same', services='same', rules='same', config_sha256=self.config,
                    started=str(self.boot), workers=[['worker',self.boot,'same']]*12, restarts=self.restarts)
    def compare(self, a, b):
        for key in ('image','binaries','cache','runtime','publication','services','rules'):assert a[key]==b[key]
        assert a.get('restarts',0)==b.get('restarts',0)
    def stable(self):self.event('stable');return self.snapshot()
    def check_config(self, expected, closed):assert self.config==('locked' if closed else 'original')
    def assert_config(self, expected):assert self.config=='original'
    def sql(self, *args):raise AssertionError('Fake does not execute SQL')
    def check_locks(self):self.event('locks')
    def storage(self):self.event('storage');return {'enough':True}
    def assert_open_zero(self):assert self.admitted and self.player_count==0
    def assert_closed(self):assert not self.admitted and self.player_count==0
    def assert_open(self):assert self.admitted
    def assert_generation(self, expected):
        actual=self.snapshot();self.compare(actual,expected)
        assert actual['started']==expected['started'] and actual['workers']==expected['workers']
    def close_admission(self):self.event('close');self.admitted=False
    def stop(self):self.assert_closed();self.event('stop');self.running=False
    def assert_stopped(self):assert not self.running and not self.admitted
    def saved(self):return copy.deepcopy(self.saved_value)
    def market(self):return self.boot
    def backup(self):
        self.assert_stopped();self.event('backup')
        return dict(path=str(self.backup_path),sha256=content.sha(self.backup_path),gzip_integrity=True)
    def lock_boot(self, baseline):self.event('lock_boot');self.config='locked';return {'locked':'locked'}
    def ensure_locked_boot(self, receipt):assert self.config=='locked'
    def restore_boot(self, lock):self.event('restore_config');self.config='original'
    def recovery_lock(self, receipt, baseline):
        self.assert_stopped()
        if self.config=='locked':return receipt
        assert self.config=='original'
        return self.lock_boot(baseline)
    def apply(self, direction):
        self.assert_stopped();self.event('apply_'+direction)
        self.side='after' if direction=='forward' else 'before'
        return 300
    def boot_state(self, saved, prefix=''):self.event('expiry');return saved
    def start(self):self.event('start');self.running=True;self.boot+=1;self.restarts=0
    def contract(self):self.event('contract')
    def verify_market(self, before, started):assert self.boot==before+1;self.event('market');return {'one_rotation':True}
    def open_admission(self):self.event('open');self.admitted=True
    def hold(self, stop):
        self.events.append(('hold',stop));self.admitted=False
        if stop:self.running=False
    def rehearsal(self, policy):self.event('rehearsal');return {'items_sha256':'new','timings':[300]}


class LifecycleTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.stage=Path(self.temp.name);self.previous=release.STAGE;release.STAGE=self.stage
        self.addCleanup(setattr,release,'STAGE',self.previous)
        (self.stage/'manifest.json').write_text('{}')
        self.rt=FakeRuntime(self.stage);self.p=FakePolicy(self.rt)
        self.m=dict(source='a'*40,baseline=self.rt.snapshot(),files={'forward.sql.gz':'pinned'})
        release.prepare(self.rt,self.p,self.m)

    def test_success_same_image_backup_before_sql_and_expiry_after_sql(self):
        release.activate(self.rt,self.p,self.m)
        e=self.rt.events
        self.assertLess(e.index('backup'),e.index('apply_forward'))
        self.assertLess(e.index('apply_forward'),e.index('expiry'))
        self.assertLess(e.index('restore_config'),e.index('open'))
        self.assertTrue(self.rt.admitted)
        self.assertEqual(content.read(self.stage/'deployed.json')['image'],'unchanged')
        self.assertFalse(any('select' in str(x) or 'image_build' in str(x) for x in e))

    def test_players_abort_before_admission_change(self):
        self.rt.player_count=1
        with self.assertRaises(AssertionError):release.activate(self.rt,self.p,self.m)
        self.assertNotIn('close',self.rt.events)
        self.assertTrue(self.rt.admitted)

    def test_failure_gates_hold_before_and_after_open(self):
        for failure, stop in (('backup',True),('apply_forward',True),('start',True),('market',True),('open',False)):
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as temp:
                old=release.STAGE;release.STAGE=Path(temp)
                try:
                    (release.STAGE/'manifest.json').write_text('{}')
                    rt=FakeRuntime(release.STAGE);p=FakePolicy(rt)
                    m=dict(self.m,baseline=rt.snapshot())
                    release.prepare(rt,p,m);rt.fail=failure
                    with self.assertRaises(RuntimeError):release.activate(rt,p,m)
                    self.assertIn(('hold',stop),rt.events)
                    self.assertFalse(rt.admitted)
                    self.assertFalse((release.STAGE/'deployed.json').exists())
                finally:release.STAGE=old

    def test_activation_and_prepare_never_replay(self):
        with self.assertRaises(AssertionError):release.prepare(self.rt,self.p,self.m)
        release.activate(self.rt,self.p,self.m)
        with self.assertRaises(AssertionError):release.activate(self.rt,self.p,self.m)

    def test_outside_drift_prevents_stop(self):
        self.rt.outside='changed'
        with self.assertRaises(AssertionError):release.activate(self.rt,self.p,self.m)
        self.assertNotIn('stop',self.rt.events)

    def test_recovery_uses_fresh_backup_stays_closed_and_does_not_restore_players(self):
        self.rt.fail='start'
        with self.assertRaises(RuntimeError):release.activate(self.rt,self.p,self.m)
        self.rt.fail=None
        release.recover(self.rt,self.p,self.m)
        self.assertEqual(self.rt.side,'before');self.assertFalse(self.rt.admitted)
        self.assertEqual(self.rt.events.count('backup'),2)
        self.assertTrue((self.stage/'recovery-verified-closed.json').exists())
        with self.assertRaises(AssertionError):release.recover(self.rt,self.p,self.m)

    def test_recovery_after_open_forbidden(self):
        release.activate(self.rt,self.p,self.m)
        with self.assertRaises(AssertionError):release.recover(self.rt,self.p,self.m)

    def test_recovery_after_config_restored_but_before_opening(self):
        original=self.rt.restore_boot
        def restore_then_fail(receipt):
            original(receipt)
            raise RuntimeError('lost acknowledgement after config restore')
        self.rt.restore_boot=restore_then_fail
        with self.assertRaises(RuntimeError):release.activate(self.rt,self.p,self.m)
        self.assertEqual(self.rt.config,'original')
        self.assertFalse((self.stage/'opening.json').exists())
        release.recover(self.rt,self.p,self.m)
        self.assertEqual(self.rt.config,'locked')
        self.assertFalse(self.rt.admitted)

    def test_reviewed_historical_restart_preserved_until_controlled_boot(self):
        prepared=content.read(self.stage/'prepared.json')
        self.rt.restarts=1
        prepared['baseline']['restarts']=1
        (self.stage/'prepared.json').write_text(json.dumps(prepared))
        self.m['baseline']['restarts']=1
        release.activate(self.rt,self.p,self.m)
        self.assertEqual(self.rt.restarts,0)
        self.assertTrue(self.rt.admitted)

    def test_new_restart_increment_refused_before_admission(self):
        self.rt.restarts=1
        with self.assertRaises(AssertionError):release.activate(self.rt,self.p,self.m)
        self.assertNotIn('close',self.rt.events)

    def test_postboot_nonzero_restart_counter_holds_closed(self):
        original=self.rt.start
        def increment():original();self.rt.restarts=1
        self.rt.start=increment
        with self.assertRaises(AssertionError):release.activate(self.rt,self.p,self.m)
        self.assertFalse(self.rt.admitted)
        self.assertIn(('hold',True),self.rt.events)

    def test_restart_during_drain_prevents_controlled_stop_and_sql(self):
        original=self.rt.close_admission
        def drift():original();self.rt.boot+=1;self.rt.restarts+=1
        self.rt.close_admission=drift
        with self.assertRaises(AssertionError):release.activate(self.rt,self.p,self.m)
        self.assertNotIn('stop',self.rt.events)
        self.assertNotIn('apply_forward',self.rt.events)
        self.assertIn(('hold',False),self.rt.events)

    def test_new_worker_generation_since_prepare_refuses_admission_change(self):
        self.rt.boot+=1
        with self.assertRaises(AssertionError):release.activate(self.rt,self.p,self.m)
        self.assertNotIn('close',self.rt.events)


class PackagingTests(unittest.TestCase):
    def test_support_imports_without_external_transport_and_no_binary_payload(self):
        with tempfile.TemporaryDirectory() as temp:
            stage=Path(temp)/'stage'
            files=package.payloads()
            self.assertFalse({'zone','bin/zone','build.json','Dockerfile'} & files.keys())
            package.write_files(stage,files)
            package.smoke(stage)
            with self.assertRaises(AssertionError):package.write_files(stage,files)

    def test_sql_timeout_runs_inside_database_container_and_rejects_other_utility(self):
        with tempfile.TemporaryDirectory() as temp:
            stage=Path(temp)/'stage';package.write_files(stage,package.payloads())
            code="""import sys,types
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,sys.argv[1])
import runtime
r=object.__new__(runtime.Runtime)
r.root=Path(sys.argv[1]);r.db='db';r.options='/private/options'
calls=[]
def execute(command,**kwargs):
 calls.append(command)
 return types.SimpleNamespace(stdout=b'/usr/bin/timeout\\n' if command[-1]=='command -v timeout' else b'timeout (GNU coreutils) 9.1\\n')
runtime.subprocess.run=execute
r.assert_stopped=lambda:None
r.database_id=lambda:'pinned-database-container'
r.sql_file=lambda action,command:command
command=r.apply('forward')
assert command[5:10]==['/usr/bin/timeout','--signal=TERM','--kill-after=10s','3600s','mariadb']
assert all(c[0:3]==['docker','exec','pinned-database-container'] for c in calls)
runtime.subprocess.run=lambda *a,**k:types.SimpleNamespace(stdout=b'/unreviewed/timeout\\n')
try:r.sql_timeout('pinned-database-container')
except AssertionError:pass
else:raise AssertionError('Unreviewed timeout accepted')
print('PASS in-container SQL timeout command and utility guard')
assert runtime.space_gate(2,5,2,5,False) is None
assert runtime.space_gate(7,7,2,5,True)==7
try:runtime.space_gate(6,6,2,5,True)
except AssertionError:pass
else:raise AssertionError('Shared volume reserves were not summed')
print('PASS distinct and shared-volume storage gates')
"""
            subprocess.run([sys.executable,'-I','-c',code,str(stage)],check=True,cwd=stage)


if __name__ == '__main__':unittest.main(verbosity=2)
