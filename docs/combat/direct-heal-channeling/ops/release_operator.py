"""Authenticated binary-only operator. Explicit action required; never auto-replays."""
import argparse
import gzip
import json
import os
from pathlib import Path
import sys
import types

sys.dont_write_bytecode = True


def load(name, path):
    mod = types.ModuleType(name)
    mod.__file__ = str(path)
    exec(compile(path.read_bytes(), str(path), 'exec'), mod.__dict__)
    return mod


def authenticate(stage, pin):
    import hashlib
    def sha(path):
        with path.open('rb') as f:
            return hashlib.file_digest(f, 'sha256').hexdigest()
    assert __debug__ and stage.is_dir() and not stage.is_symlink()
    assert sha(stage/'manifest.json') == pin
    m = json.loads((stage/'manifest.json').read_bytes())
    assert m['kind'] == 'direct-heal-binary-only-v1'
    assert set(m['binaries']) == {'zone'} and m['binaries']['zone'] == m['files']['zone']
    assert sha(Path(__file__)) == m['files']['release_operator.py']
    assert not any('sql.gz' in n or n == 'cache-validator' for n in m['files'])
    for name, digest in m['files'].items():
        assert Path(name).name == name
        path = stage/name
        assert path.is_file() and not path.is_symlink() and sha(path) == digest, name
    return m


def authenticate_prepared(stage, pin, prepared_pin, m, sha):
    assert prepared_pin and sha(stage/'prepared.json') == prepared_pin
    prepared = json.loads((stage/'prepared.json').read_bytes())
    assert prepared['status'] == 'PASS' and prepared['manifest'] == pin
    assert prepared['baseline'] == m['baseline']
    assert prepared['aa_catalog'] == m['aa_catalog']
    assert prepared['image_built_sha256'] == sha(stage/'image-built.json')
    built = json.loads((stage/'image-built.json').read_bytes())
    assert prepared['image'] == built['image'] and prepared['image'] != m['baseline']['image']
    assert built['binaries'] == dict(m['baseline']['binaries'], **m['binaries'])
    return prepared


def run(action, stage, pin, ancestry_path=None, ancestry_pin=None, prepared_pin=None):
    stage = stage.resolve()
    m = authenticate(stage, pin)
    assert not any(n in sys.modules for n in ('paired_runtime', 'content', 'data_runtime'))
    sys.path.insert(0, str(stage))
    import binary_release as binary
    import content
    import paired_runtime
    import aa_catalog
    core = load('install_core', stage/'install_core.py')
    native = load('native_probe', stage/'native_world_probe.py')
    policy = content.Policy(stage/'correction.json.gz')
    def save(name, value):
        assert Path(name).name == name
        with (stage/name).open('x', encoding='utf8') as stream:
            json.dump(value, stream, indent=2)
            stream.write('\n')
            stream.flush()
            os.fsync(stream.fileno())
    if m['environment'] == 'local':
        Base = core.runtime_class(paired_runtime.Runtime, native, aa_catalog)
        Runtime = binary.runtime_class(Base)
        rt = Runtime(stage, m, save)
    else:
        release = load('predecessor_release', stage/'production_release.py')
        historical = load('historical_guard', stage/'historical_guard.py')
        for name, digest in historical.LEGACY_FILES.items():
            assert binary.sha(historical.LEGACY.parent/name) == digest
        import item_stat_rounding
        originals = types.SimpleNamespace(rows={r['id']: r for r in json.loads(gzip.decompress((stage/'original-preimages.json.gz').read_bytes()))['items']})
        projection = release.expected_originals(originals, policy, item_stat_rounding.apply, 'after')
        Base = release.runtime_class(paired_runtime.Runtime, native, aa_catalog)
        Runtime = binary.runtime_class(Base)
        with historical.rounded_guard(originals, item_stat_rounding.FIELDS, projection, []):
            rt = Runtime(stage, m, save)
    with rt.locks():
        assert authenticate(stage, pin) == m
        if action == 'prepare':
            assert not any((stage/n).exists() for n in (*binary.TERMINAL, 'prepared.json', 'image-built.json'))
            rt.check_locks()
            before = rt.snapshot()
            rt.compare(before, m['baseline'])
            assert before['started'] == m['baseline']['started'] and before['workers'] == m['baseline']['workers']
            items = policy.verify(rt.sql, 'after')
            rt.contract('after')
            rt.assert_open()
            rt.assert_config(m['baseline'])
            image = rt.image()
            after = rt.stable()
            assert before == after
            save('prepared.json', dict(status='PASS', manifest=pin, image=image,
                baseline=before, items=items, aa_catalog=m['aa_catalog'], storage=rt.storage(),
                image_built_sha256=binary.sha(stage/'image-built.json')))
        elif action == 'activate':
            assert ancestry_path and binary.sha(ancestry_path) == ancestry_pin
            authorization = json.loads(ancestry_path.read_bytes())
            prepared = authenticate_prepared(stage, pin, prepared_pin, m, binary.sha)
            binary.activate(rt, policy, prepared, authorization)
        else:
            prepared = authenticate_prepared(stage, pin, prepared_pin, m, binary.sha)
            binary.independent_verify(rt, policy, prepared)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('action', choices=('prepare', 'activate', 'verify'))
    p.add_argument('--stage', type=Path, required=True)
    p.add_argument('--manifest-sha256', required=True)
    p.add_argument('--ancestry', type=Path)
    p.add_argument('--ancestry-sha256')
    p.add_argument('--prepared-sha256')
    a = p.parse_args()
    run(a.action, a.stage, a.manifest_sha256, a.ancestry, a.ancestry_sha256, a.prepared_sha256)
