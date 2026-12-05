"""Adapters to reviewed LocalDev and production lifecycle helpers.

All potentially destructive methods are called only by release.py's explicit
locked/stopped lifecycle. Import and package validation perform no runtime IO.
"""
import contextlib
import gzip
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

from content import cache_check, read, sha
import preservation as keep
from isolated import Fixture, TABLES, SCHEMA_ONLY

OLD = Path('/opt/nightcap/releases/stock-worn-atk-20261113-v1/release.py')


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def space_gate(root_free, archive_free, root_need, archive_need, shared_volume):
    combined = root_need + archive_need if shared_volume else None
    if shared_volume:
        assert min(root_free, archive_free) >= combined, 'Insufficient combined shared-volume headroom'
    else:
        assert root_free >= root_need and archive_free >= archive_need, 'Insufficient measured database/archive headroom'
    return combined


class Runtime:
    def __init__(self, stage, manifest, save):
        self.stage, self.m, self.save = stage, manifest, save
        self.local = manifest['environment'] == 'local'
        self.archive = Path(manifest['archive'])
        self.root = Path('E:/EQ_Local_Dev/akk-stack') if self.local else Path('/opt/nightcap/deploy/production')
        self.service, self.db = ('eqemu-server', 'mariadb') if self.local else ('game', 'db')
        self.options = '/run/local-secrets/client.cnf' if self.local else '/run/secrets/db_backup_config'
        if self.local:
            assert os.name == 'nt'
            self.rt = module('local_runtime', stage / 'local_runtime.py')
            self.rt.initialize(stage, save)
        else:
            assert os.name == 'posix'
            assert str(OLD) in manifest['helpers']
            for path, pin in manifest['helpers'].items():
                assert sha(Path(path)) == pin, 'Retained helper drift: ' + path
            self.op = module('stock_operator', OLD)
            self.op.initialize()
            self.r = self.op.r
        keep.sql, keep.save = self.sql, save

    def sql(self, query, db='peq'):
        assert db == 'peq'
        result = subprocess.run(['docker', 'compose', 'exec', '-T', self.db, 'mariadb',
             '--defaults-extra-file=' + self.options, '--quick', '--batch', '--raw', '-N', db],
             cwd=self.root, input=query.encode(), stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=900)
        if result.returncode:
            raise RuntimeError('Database check failed; SQL and private connection data suppressed')
        return result.stdout.decode().strip()

    def state(self):
        return self.rt.state() if self.local else self.r.state('game')

    def compose(self, *args):
        if self.local:
            return self.rt.compose(*args)
        return self.r.compose(*args)

    def snapshot(self):
        current = self.state()
        assert current['Image'] == self.m['baseline']['image']
        assert current['State']['Health']['Status'] == 'healthy'
        assert not current['State']['OOMKilled']
        if self.local:
            value = self.rt.snapshot()
            publication = self.local_publication()
            services = self.rt.services()
        else:
            native = self.r.running(current['Image'], self.m['baseline']['binaries'], current['RestartCount'])
            assert native['restart_count'] == current['RestartCount'] and not any(native['errors'].values())
            assert sum(row[0] == 'zone' for row in native['processes']) == 12
            code = (self.stage / 'snapshot.py').read_text()
            assert any(mount['Destination'] == '/srv/nightcap' for mount in current['Mounts'])
            value = json.loads(self.r.out('docker', 'exec', current['Id'], 'python3', '-c', code))
            assert value['cache'] == self.op.h.caches() and value['runtime'] == self.r.runtime()
            assert value['config_sha256'] == sha(self.root / 'private/eqemu_config.json')
            patterns = read(self.stage / 'runtime-patterns.json')['patterns']
            logs = subprocess.run(['docker', 'logs', '--since', current['State']['StartedAt'], current['Id']],
                                  cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=True, timeout=120).stdout
            errors = {kind: len(re.findall(pattern.encode(), logs, re.I)) for kind, pattern in patterns.items()}
            assert not any(errors.values()), errors
            publication = self.op.h.publication()
            services = {name: self.r.compact(name) for name in ('db', 'web', 'tunnel')}
            self.op.base.health()
            self.r.closed_ports()
        value.update(image=current['Image'], started=current['State']['StartedAt'],
                     services=services, publication=publication, rules=self.rules(), restarts=current['RestartCount'])
        return value

    def local_publication(self):
        # Existing LocalDev client content is a read-only preservation boundary.
        roots = [self.root / 'private/localdev-parity.json', self.root / 'docker-compose.override.yml',
                 self.root / 'docker-compose.localdev-parity.yml']
        result = {str(path): sha(path) for path in roots if path.is_file()}
        public = self.root / 'data/public'
        if public.exists():
            result.update({str(path): sha(path) for path in public.rglob('*') if path.is_file()})
        return result

    def rules(self):
        return hashlib.sha256(self.sql('SELECT ruleset_id,rule_name,rule_value FROM rule_values ORDER BY ruleset_id,rule_name').encode()).hexdigest()

    def compare(self, actual, expected):
        for key in ('image', 'binaries', 'cache', 'runtime', 'publication', 'services', 'rules'):
            assert actual[key] == expected[key], 'Preservation drift: ' + key
        # Initial v1 production capture required zero explicitly; newer captures
        # carry a documented historical counter. Never forgive a new increment.
        assert actual.get('restarts', 0) == expected.get('restarts', 0), 'Unexpected runtime restart'

    def assert_config(self, baseline):
        assert self.snapshot()['config_sha256'] == baseline['config_sha256']

    def assert_generation(self, baseline):
        current = self.snapshot()
        self.compare(current, baseline)
        assert current['started'] == baseline['started'] and current['workers'] == baseline['workers'], 'Runtime changed during admission drain'
        assert current['config_sha256'] == baseline['config_sha256']

    def check_config(self, baseline, closed):
        expected = baseline['config_sha256']
        if self.local and closed:
            receipt = self.stage / 'locked-boot.json'
            if not receipt.exists():
                receipt = self.stage / 'recovery-locked-boot.json'
            expected = read(receipt)['locked']
        assert self.snapshot()['config_sha256'] == expected, 'Runtime configuration drift'

    def stable(self):
        before = self.snapshot()
        time.sleep(15)
        after = self.snapshot()
        assert before['workers'] == after['workers'] and len(after['workers']) == 12
        assert all(row[2] == self.m['baseline']['binaries']['zone'] for row in after['workers'])
        assert before['started'] == after['started']
        assert before['restarts'] == after['restarts']
        return after

    def check_locks(self):
        assert not (self.root / 'private/gm-maintenance.json').exists()
        assert self.sql("SELECT IS_FREE_LOCK('nightcap_gm_writes')") == '1'
        if not self.local:
            self.op.p.startup.startup_guards()

    @contextlib.contextmanager
    def locks(self):
        if self.local:
            with self.rt.locks():
                yield
        else:
            import fcntl
            with (self.root / '.deployment.lock').open('a') as deploy, Path('/var/lock/nightcap-gm.lock').open('a') as gm:
                for handle in (deploy, gm):
                    fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                self.check_locks()
                yield

    def players(self):
        return self.rt.world('GetPlayerCount') if self.local else self.op.a.prior.players()

    def assert_open(self):
        if self.local:
            assert not self.rt.world('IsLocked')
        else:
            assert self.r.compact('gateway')['running']

    def assert_open_zero(self):
        self.assert_open()
        assert self.players() == 0, 'Wait for zero players before maintenance'

    def assert_closed(self):
        if self.local:
            assert self.rt.world('IsLocked')
        else:
            assert not self.r.compact('gateway')['running']
        assert self.players() == 0

    def close_admission(self):
        if self.local:
            assert self.rt.world('Lock')['status'] == 'complete'
        else:
            self.compose('stop', 'gateway')
            # Gateway connection drain, preserving the established 125-second gate.
            for seconds in (45, 40, 40):
                time.sleep(seconds)
            assert not self.r.compact('gateway')['running']
        self.assert_closed()

    def open_admission(self):
        self.assert_closed()
        if self.local:
            assert self.rt.world('Unlock')['status'] == 'complete'
        else:
            self.compose('up', '-d', '--no-deps', '--wait', '--wait-timeout', '60', 'gateway')

    def stop(self):
        self.assert_closed()
        start = time.monotonic()
        self.compose('stop', '-t', '90', self.service)
        state = self.state()['State']
        assert not state['Running'] and not state['OOMKilled'] and state['ExitCode'] == 0
        assert time.monotonic() - start < 70, 'Whole runtime did not stop cleanly'

    def assert_stopped(self):
        state = self.state()
        assert state['Image'] == self.m['baseline']['image'] and not state['State']['Running']
        assert not state['State']['Restarting'] and not state['State']['OOMKilled']
        if not self.local:
            assert not self.r.compact('gateway')['running']

    def start(self):
        self.assert_stopped()
        self.compose('up', '-d', '--no-deps', '--wait', '--wait-timeout', '300', self.service)

    def hold(self, stop_if_empty):
        if self.local:
            self.rt.hold(stop_if_empty)
        else:
            self.compose('stop', 'gateway')
            assert not self.r.compact('gateway')['running']
            if stop_if_empty:
                self.op.h.hold(self.stage)

    def lock_boot(self, baseline):
        if self.local:
            return self.rt.lock_boot(baseline['config_sha256'])
        self.assert_stopped()
        assert sha(self.root / 'private/eqemu_config.json') == baseline['config_sha256']
        return {'gateway_closed': True}

    def ensure_locked_boot(self, receipt):
        if self.local:
            self.rt.ensure_locked_boot(receipt)
        else:
            assert receipt == {'gateway_closed': True}
            self.assert_stopped()

    def restore_boot(self, receipt):
        if self.local:
            self.rt.restore_boot(receipt)
        else:
            self.assert_closed()

    def recovery_lock(self, receipt, baseline):
        self.assert_stopped()
        if not self.local:
            return self.lock_boot(baseline)
        # restore_boot can succeed before its acknowledgement/receipt fails.
        # Inspect exact bytes and backup existence rather than infer from logs.
        code = """import hashlib,json
from pathlib import Path
p=Path('/srv/nightcap/eqemu_config.json')
assert p.is_file() and not p.is_symlink()
print(json.dumps({'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
 'backup_exists':p.with_name('.item-stat-rounding-original-config').exists()}))
"""
        current = json.loads(self.rt.volume_command(code))
        if receipt and current['sha256'] == receipt['locked'] and current['backup_exists']:
            self.ensure_locked_boot(receipt)
            return receipt
        assert current == {'sha256': baseline['config_sha256'], 'backup_exists': False}, 'Unreconciled boot configuration'
        return self.lock_boot(baseline)

    def saved(self):
        # Hash-only checks include all current character/nightcap tables. Never
        # return or persist raw AA ownership or inventory owner identifiers.
        return keep.saved_state()

    def boot_state(self, before, prefix=''):
        previous = keep.save
        keep.save = lambda name, data: self.save(prefix + name, data)
        try:
            return keep.boot_state(before)
        finally:
            keep.save = previous

    def market(self):
        return keep.market()

    def verify_market(self, before, started):
        return keep.verify_market(before, started)

    def contract(self):
        checks = read(self.stage / 'runtime-contract.json')
        assert set(checks) == {'schema', 'content'} and all(checks.values())
        for family, entries in checks.items():
            query = ('SET SESSION group_concat_max_len=1048576; SET SESSION max_session_mem_used=134217728; '
                     'START TRANSACTION READ ONLY;\n' + ';\n'.join(row['sql'] for row in entries) + ';\nROLLBACK;')
            assert self.sql(query).splitlines() == [row['expected'] for row in entries], family
        if not self.local:
            self.op.p.a.prior.check_content(enabled=1)
            # Current full-wallet release's catalog/storage invariant; only a
            # count of invalid ownership is read, never owner IDs.
            values = self.sql("SELECT COUNT(*) FROM aa_ability WHERE id=30202 OR first_rank_id IN (49998,50001);"
                "SELECT COUNT(*) FROM aa_ranks WHERE id IN (49998,50001) OR next_id IN (49998,50001);"
                "SELECT COUNT(*) FROM aa_ranks WHERE title_sid=50001 OR desc_sid=50001 OR upper_hotkey_sid=50001 OR lower_hotkey_sid=50001;"
                "SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME IN ('inventory','character_data') AND ENGINE='InnoDB';"
                "SELECT COUNT(*) FROM information_schema.TRIGGERS WHERE TRIGGER_SCHEMA=DATABASE() AND EVENT_OBJECT_TABLE IN ('inventory','character_data');"
                "SELECT COUNT(*) FROM character_alternate_abilities WHERE aa_id=50001;")
            assert values.splitlines() == ['0', '0', '0', '2', '0', '0']

    def storage(self):
        assert self.archive.is_absolute() and self.archive.exists() and not self.archive.is_symlink()
        if not self.local:
            mount = Path('/mnt/archive')
            assert mount.is_mount() and mount.stat().st_dev != self.root.stat().st_dev
            assert self.archive.resolve().is_relative_to(mount.resolve())
            assert self.stage.resolve().is_relative_to(mount.resolve()), 'Stage large SQL and caches on archive'
        else:
            assert self.archive.resolve().is_relative_to(Path('E:/EQ_Local_Dev').resolve())
        tables = ','.join("'" + name + "'" for name in TABLES + SCHEMA_ONLY)
        clone = int(self.sql("SELECT COALESCE(SUM(data_length+index_length),0) FROM information_schema.tables WHERE table_schema='peq' AND table_name IN (" + tables + ')'))
        database = int(self.sql("SELECT COALESCE(SUM(data_length+index_length),0) FROM information_schema.tables WHERE table_schema='peq'"))
        # Production root includes active DB undo/binlog headroom. Archive covers
        # isolated data/index/undo, public dump, backup, cache pair and reserves.
        root_need = max(1200 * 1024**2, 2 * clone + 1024**3)
        archive_need = 4 * clone + database + 3 * self.m['cache_bytes'] + 1024**3
        root_free, archive_free = (shutil.disk_usage(path).free for path in (self.root, self.archive))
        shared = self.local and self.root.stat().st_dev == self.archive.stat().st_dev
        combined = space_gate(root_free, archive_free, root_need, archive_need, shared)
        return dict(root_free=root_free, archive_free=archive_free, root_required=root_need,
                    archive_required=archive_need, shared_volume_required=combined,
                    public_database_bytes=clone, database_bytes=database)

    def backup(self):
        self.assert_stopped()
        self.storage()
        path = self.archive / (time.strftime('%Y%m%dT%H%M%SZ', time.gmtime()) + '-peq.sql.gz')
        command = ['docker', 'compose', 'exec', '-T', self.db, 'mariadb-dump', '--defaults-extra-file=' + self.options,
                   '--single-transaction', '--quick', '--routines', '--events', '--triggers', '--hex-blob', 'peq']
        with path.open('xb') as raw, gzip.GzipFile(fileobj=raw, mode='wb', compresslevel=2) as compressed:
            with subprocess.Popen(command, cwd=self.root, stdout=subprocess.PIPE) as process:
                shutil.copyfileobj(process.stdout, compressed, 1024 * 1024)
                assert process.wait() == 0, 'Stopped backup failed'
        found = False
        with gzip.open(path, 'rb') as stream:
            for line in stream:
                found |= b'CREATE TABLE `character_data`' in line
        assert found
        return dict(path=str(path), sha256=sha(path), gzip_integrity=True)

    def sql_file(self, action, command):
        assert action in ('forward', 'rollback')
        start = time.monotonic()
        # Stream decompressed SQL to one native connection; do not put hundreds
        # of MB on argv or materialize it on the runtime root filesystem.
        log = self.archive / (str(time.time_ns()) + '-' + action + '.log')
        with gzip.open(self.stage / (action + '.sql.gz'), 'rb') as stream, log.open('xb') as errors:
            with subprocess.Popen(command, cwd=self.root, stdin=subprocess.PIPE, stdout=errors, stderr=subprocess.STDOUT) as process:
                shutil.copyfileobj(stream, process.stdin, 1024 * 1024)
                process.stdin.close()
                assert process.wait(timeout=3600) == 0, 'Guarded SQL failed; inspect retained log'
        return time.monotonic() - start

    def sql_timeout(self, container):
        # Verify the timeout utility inside the actual DB container. Bounding
        # only docker's host process could leave a live DB session behind.
        result = subprocess.run(['docker', 'exec', container, 'sh', '-c', 'command -v timeout'],
                                cwd=self.root, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
        path = result.stdout.decode().strip()
        assert path in ('/usr/bin/timeout', '/bin/timeout'), 'Reviewed in-container timeout unavailable'
        result = subprocess.run(['docker', 'exec', container, path, '--version'], cwd=self.root,
                                check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
        assert b'GNU coreutils' in result.stdout, 'GNU timeout semantics required'
        return [path, '--signal=TERM', '--kill-after=10s', '3600s']

    def database_id(self):
        if not self.local:
            return self.r.state('db')['Id']
        ident = self.rt.compose('ps', '-aq', self.db).decode().strip()
        assert ident and '\n' not in ident
        return ident

    def apply(self, action):
        self.assert_stopped()
        timeout = self.sql_timeout(self.database_id())
        return self.sql_file(action, ['docker', 'compose', 'exec', '-T', self.db, *timeout, 'mariadb',
             '--defaults-extra-file=' + self.options, '--binary-mode', '--batch', '--raw', '-N', 'peq'])

    def rehearsal(self, policy):
        self.storage()
        work = self.archive / ('rehearsal-' + self.stage.name)
        assert not work.exists(), 'Use a fresh stage; never replay a rehearsal'
        db_image = (json.loads(self.rt.run('docker', 'inspect', self.rt.compose('ps', '-aq', self.db).decode().strip()))[0]['Image']
                    if self.local else self.r.state('db')['Image'])
        fixture = Fixture(work, db_image, sha(self.stage / 'manifest.json'), self.root)
        # Fixture is a labeled, unpublished, internal-network MariaDB container.
        # Existing databases receive SELECT/dump calls only during rehearsal.
        fixture.live_service, fixture.live_options = self.db, self.options
        try:
            fixture.start()
            timeout = self.sql_timeout(fixture.container_id)
            self.sql_timeout(self.database_id())
            fixture.copy_public()
            before = policy.verify(fixture.query, 'before')
            timings = []
            for action, side in (('forward', 'after'), ('forward', 'after'), ('rollback', 'before'), ('forward', 'after')):
                elapsed = self.sql_file(action, ['docker', 'exec', '-i', fixture.container_id, *timeout, 'mariadb',
                                       '-uroot', '--binary-mode', '--batch', '--raw', '-N', 'peq'])
                assert policy.verify(fixture.query, side) == before
                timings.append(dict(action=action, seconds=elapsed))
            if self.local:
                conf = json.loads(self.rt.compose('exec', '-T', self.service, 'cat', '/srv/nightcap/eqemu_config.json'))
                old = work / 'old-items'
                self.rt.run('docker', 'cp', self.state()['Id'] + ':/srv/nightcap/shared/items', old)
            else:
                conf = read(self.root / 'private/eqemu_config.json')
                old = self.root / 'data/server/shared/items'
            assert sha(old) == self.m['baseline']['cache']['items']
            fixture.loader(conf, self.m['baseline']['image'])
            result = cache_check(old, work / 'shared/items', self.m['layout'], policy)
            cache_check(work / 'shared/items', old, self.m['layout'], policy, reverse=True)
            result.update(timings=timings, public_tables=TABLES, schema_only=SCHEMA_ONLY, work=str(work), db_image=db_image)
            self.save('rehearsal.json', result)
            return result
        finally:
            fixture.close()
