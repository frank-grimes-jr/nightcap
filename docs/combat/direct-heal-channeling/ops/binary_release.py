"""Binary-only release adapter. No CLI activation; caller must authenticate package.

The retained current correction operators supply lifecycle primitives, never their
SQL migration activation/recovery entrypoints. All release receipts are exclusive.
"""
import copy
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import time

MIB = 1024**2
TERMINAL = ('activation-started.json', 'held.json', 'opening.json', 'deployed.json',
            'recovery-started.json', 'independent-verified.json')


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def ancestry(checkout, source, environment):
    """Run immediately before invocation; pin the observed remote main/test tips."""
    assert re.fullmatch('[0-9a-f]{40}', source)
    def git(*args):
        return subprocess.check_output(['git', *args], cwd=checkout).decode().strip()
    assert environment in ('local', 'production')
    refs = ['refs/heads/test'] if environment == 'local' else ['refs/heads/main', 'refs/heads/test']
    remote = dict(line.split()[::-1] for line in git('ls-remote', 'origin', *refs).splitlines())
    assert set(remote) == set(refs)
    for ref, tip in remote.items():
        assert re.fullmatch('[0-9a-f]{40}', tip)
        assert git('rev-parse', 'origin/'+ref.rsplit('/', 1)[-1]) == tip, 'Fetch current branch tips first'
        subprocess.run(['git', 'merge-base', '--is-ancestor', source, tip], cwd=checkout, check=True)
    return dict(status='PASS', source=source, environment=environment, captured_unix=time.time(),
                **{ref.rsplit('/', 1)[-1]: tip for ref, tip in remote.items()})


def space_requirements(database, zone, root_free, archive_free, shared=False):
    assert min(database, zone, root_free, archive_free) >= 0 and zone > 0
    # Preserve binary-only minima, adding measured image/context/backup needs.
    root_need = 1200*MIB + 3*zone + 128*MIB
    archive_need = database + 512*MIB + 2*zone
    if shared:
        assert min(root_free, archive_free) >= root_need+archive_need, 'Insufficient combined space'
    else:
        assert root_free >= root_need and archive_free >= archive_need, 'Insufficient binary release space'
    return dict(root_free=root_free, archive_free=archive_free, root_required=root_need,
                archive_required=archive_need, shared_volume_required=root_need+archive_need if shared else None,
                database_bytes=database, zone_bytes=zone)


def local_validation(stage):
    """Carry actual immutable local receipts to production, never a success summary."""
    assert not any((stage/n).exists() for n in ('held.json', 'recovery-started.json'))
    names = ('manifest.json', 'prepared.json', 'image-built.json', 'activation-started.json',
             'verified-closed.json', 'opening.json', 'deployed.json', 'independent-verified.json')
    bundle = {name: (stage/name).read_bytes().decode() for name in names}
    value = dict(receipts=bundle, independent_sha256=sha(stage/'independent-verified.json'))
    validate_local(value)
    return value


def validate_local(value):
    raw = value['receipts']
    def digest(name):
        return hashlib.sha256(raw[name].encode()).hexdigest()
    def read(name):
        return json.loads(raw[name])
    manifest, prepared, deployed, independent = (read(n) for n in
        ('manifest.json', 'prepared.json', 'deployed.json', 'independent-verified.json'))
    assert manifest['kind'] == 'direct-heal-binary-only-v1' and manifest['environment'] == 'local'
    assert all(x['status'] == 'PASS' for x in (prepared, deployed, independent))
    pin = digest('manifest.json')
    assert prepared['manifest'] == deployed['manifest'] == independent['manifest'] == pin
    assert prepared['baseline'] == manifest['baseline'] and prepared['aa_catalog'] == manifest['aa_catalog']
    assert prepared['image_built_sha256'] == digest('image-built.json')
    image = prepared['image']
    assert image == read('image-built.json')['image'] == deployed['image'] == independent['image'] == read('opening.json')['image']
    assert read('image-built.json')['binaries'] == dict(manifest['baseline']['binaries'], **manifest['binaries'])
    assert read('activation-started.json')['manifest'] == pin
    assert independent['prepared_sha256'] == digest('prepared.json')
    assert independent['deployed_sha256'] == digest('deployed.json')
    assert independent['started'] == read('verified-closed.json')['started']
    assert len(independent['workers']) == 12 and all(w[2] == manifest['binaries']['zone'] for w in independent['workers'])
    assert manifest['source'] == deployed['source'] == independent['source']
    assert independent['native_binding'] == manifest['native_binding']
    assert digest('independent-verified.json') == value['independent_sha256']
    return independent


def runtime_class(base):
    class BinaryRuntime(base):
        def apply(self, *args, **kwargs):
            raise AssertionError('Binary-only release forbids SQL mutation')

        def sql_file(self, *args, **kwargs):
            raise AssertionError('Binary-only release forbids SQL files')

        def rehearsal(self, *args, **kwargs):
            raise AssertionError('Binary-only release forbids migration rehearsal/cache rebuild')

        def storage(self):
            assert self.archive.is_absolute() and self.archive.exists() and not self.archive.is_symlink()
            if self.local:
                assert self.archive.resolve().is_relative_to(Path('E:/EQ_Local_Dev').resolve())
            else:
                mount = Path('/mnt/archive')
                assert mount.is_mount() and mount.stat().st_dev != self.root.stat().st_dev
                assert self.archive.resolve().is_relative_to(mount.resolve())
                assert self.stage.resolve().is_relative_to(mount.resolve())
            database = int(self.sql("SELECT COALESCE(SUM(data_length+index_length),0) FROM information_schema.tables WHERE table_schema='peq'"))
            root_free, archive_free = (shutil.disk_usage(p).free for p in (self.root, self.archive))
            return space_requirements(database, (self.stage/'zone').stat().st_size, root_free, archive_free,
                                      self.local and self.root.stat().st_dev == self.archive.stat().st_dev)

        def contract(self, state='after', sql=None):
            assert state == 'after', 'Current corrected content contract only'
            return super().contract('after', sql)
    return BinaryRuntime


def verify(rt, policy, prepared, candidate=False, closed=False):
    expected = copy.deepcopy(prepared['baseline'])
    if candidate:
        expected['image'] = prepared['image']
        expected['binaries'].update(rt.m['binaries'])
        expected['restarts'] = 0
    current = rt.snapshot()
    rt.compare(current, expected)
    assert policy.verify(rt.sql, 'after') == prepared['items']
    rt.contract('after')
    if closed:
        rt.assert_closed()
    current = rt.stable()
    rt.compare(current, expected)
    rt.check_config(expected, closed)
    return current


def activate(rt, policy, prepared, authorization, check=verify):
    """Caller holds lifecycle locks and authenticated every input before this call."""
    assert __debug__
    assert not any((rt.stage/name).exists() for name in TERMINAL), 'Never replay uncertain activation'
    assert authorization['status'] == 'PASS' and authorization['source'] == rt.m['source']
    assert 0 <= time.time()-authorization['captured_unix'] <= 900, 'Refresh source ancestry immediately before activation'
    assert authorization['environment'] == rt.m['environment']
    keys = ('source', 'test') if rt.m['environment'] == 'local' else ('source', 'main', 'test')
    assert all(re.fullmatch('[0-9a-f]{40}', authorization[k]) for k in keys)
    if rt.m['environment'] == 'production':
        qa = validate_local(authorization['local_validation'])
        assert qa['status'] == 'PASS' and qa['source'] == rt.m['source']
        assert qa['native_binding'] == rt.m['native_binding']
    assert prepared['manifest'] == sha(rt.stage/'manifest.json')
    assert prepared['image'] == rt.candidate
    rt.check_locks()
    rt.storage()
    rt.assert_open_zero()
    current = check(rt, policy, prepared)
    assert current['started'] == prepared['baseline']['started'] and current['workers'] == prepared['baseline']['workers']
    rt.assert_open_zero()
    rt.save('activation-started.json', dict(manifest=prepared['manifest'], image=prepared['image'], ancestry=authorization))
    stopping = opening = False
    try:
        rt.close_admission()
        rt.assert_closed()
        rt.assert_generation(prepared['baseline'])
        rt.save('admission-drained.json', {'zero_players': True})
        stopping = True
        rt.stop()
        rt.save('stopped.json', {'clean': True})
        saved, market = rt.saved(), rt.market()
        rt.aa_check()
        copied = rt.backup()
        assert copied['gzip_integrity'] and sha(copied['path']) == copied['sha256']
        rt.save('backup.json', copied)
        rt.storage()
        assert rt.saved() == saved and rt.market() == market
        lock = rt.lock_boot(prepared['baseline'])
        rt.save('locked-boot.json', lock)
        rt.ensure_locked_boot(lock)
        rt.stopped_guard(prepared)
        assert policy.verify(rt.sql, 'after') == prepared['items']
        rt.contract('after')
        rt.aa_check()
        assert rt.saved() == saved and rt.market() == market
        expected = rt.boot_state(saved)
        rt.select(prepared['image'])
        rt.start()
        current = check(rt, policy, prepared, candidate=True, closed=True)
        assert rt.saved() == expected
        rotation = rt.verify_market(market, current['started'])
        rt.restore_boot(lock)
        rt.save('boot-config-restored.json', {'sha256': prepared['baseline']['config_sha256']})
        rt.assert_closed()
        rt.assert_config(prepared['baseline'])
        assert rt.saved() == expected
        rt.save('verified-closed.json', dict(started=current['started'], market=rotation))
        rt.save('opening.json', {'image': prepared['image']})
        opening = True
        rt.open_admission()
        final = check(rt, policy, prepared, candidate=True)
        assert final['started'] == current['started']
        rt.assert_open()
        rt.save('deployed.json', dict(status='PASS', image=prepared['image'], source=rt.m['source'],
                manifest=prepared['manifest'], backup=copied['sha256'], player_qa='open'))
    except BaseException:
        try:
            rt.hold(stopping and not opening)
        finally:
            rt.save('held.json', dict(stop_attempted=stopping, opening_attempted=opening))
        raise


def independent_verify(rt, policy, prepared):
    assert not any((rt.stage/name).exists() for name in ('held.json', 'recovery-started.json', 'independent-verified.json'))
    def read(name):
        return json.loads((rt.stage/name).read_bytes())
    deployed = read('deployed.json')
    assert deployed['status'] == 'PASS' and deployed['manifest'] == prepared['manifest']
    assert deployed['source'] == rt.m['source'] and deployed['image'] == prepared['image']
    assert read('opening.json')['image'] == prepared['image']
    current = verify(rt, policy, prepared, candidate=True)
    assert current['started'] == read('verified-closed.json')['started']
    rt.assert_config(prepared['baseline'])
    rt.assert_open()
    rt.save('independent-verified.json', dict(status='PASS', manifest=prepared['manifest'], source=rt.m['source'],
            prepared_sha256=sha(rt.stage/'prepared.json'), native_binding=rt.m['native_binding'],
            deployed_sha256=sha(rt.stage/'deployed.json'), image=current['image'], started=current['started'],
            workers=current['workers'], player_qa='open'))
