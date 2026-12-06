"""Local-only isolated preparation. No activation or live SQL entry point."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys


def authenticate(stage, expected_sha):
    assert hashlib.sha256((stage/'manifest.json').read_bytes()).hexdigest() == expected_sha
    manifest = json.loads((stage/'manifest.json').read_bytes())
    assert manifest['kind'] == 'local-item-scope-preparation'
    assert manifest['environment'] == 'local'
    required={'content.py','baseline_content.py','correction_sql.py','item_stat_rounding.py',
              'data_runtime.py','paired_runtime.py','local_runtime.py','common.py','isolated.py',
              'snapshot.py','preservation.py','boot_config.py','world_count.py','world_start.py',
              'public_float.py','lantern_contract.py','aa_catalog.py','runtime-patterns.json',
              'correction.json.gz','projection.json','forward.sql.gz','rollback.sql.gz',
              'runtime-contract-before.json','runtime-contract-after.json','lantern-before.json',
              'lantern-after.json','layout.json','layout-provenance.json','candidate-build.json',
              'zone','cache-validator','capture.json','prepare_local.py'}
    assert set(manifest['files']) == required
    assert manifest['baseline']['image'] == 'sha256:1b7eb643fc8a02c180c0149e1dbc6b96b65e20a9f6dae10645d044f8c3172db2'
    for name, pin in manifest['files'].items():
        path = stage/name
        assert Path(name).name == name and path.is_file() and not path.is_symlink()
        with path.open('rb') as f:
            assert hashlib.file_digest(f,'sha256').hexdigest() == pin, name
    assert manifest['binaries'] == {'zone':manifest['files']['zone']}
    return manifest


def prepare(stage, expected_sha):
    assert os.name == 'nt', 'LocalDev preparation is Windows-only'
    stage = stage.resolve()
    m = authenticate(stage, expected_sha)  # Before importing staged code.
    assert hashlib.sha256(Path(__file__).read_bytes()).hexdigest() == m['files']['prepare_local.py']
    assert not (stage/'__pycache__').exists(), 'Fresh source-only stage required'
    assert not any(stage.glob('*.pyc'))
    assert not any(name in sys.modules for name in ('content','paired_runtime','data_runtime','local_runtime','aa_catalog'))
    sys.dont_write_bytecode = True
    assert not (stage/'prepared.json').exists()
    assert not (stage/'preparation-started.json').exists(), 'Never replay a failed preparation'
    sys.path.insert(0,str(stage))
    from content import Policy, read, sha, contracts, lantern_pair
    import paired_runtime
    import data_runtime
    import aa_catalog
    def save(name, value):
        with (stage/name).open('x',encoding='utf8') as f:
            json.dump(value,f,indent=2); f.write('\n'); f.flush(); os.fsync(f.fileno())
    class Runtime(paired_runtime.Runtime):
        # Preparation observes the current image only; candidate image never
        # becomes a live service or changes any local compose selector.
        def snapshot(self):
            return data_runtime.Runtime.snapshot(self)
        def apply(self,*args): raise AssertionError('No live SQL in preparation')
        def select(self,*args): raise AssertionError('No live image selection')
        def stop(self,*args): raise AssertionError('No lifecycle in preparation')
        def start(self,*args): raise AssertionError('No lifecycle in preparation')
        def close_admission(self,*args): raise AssertionError('No admission changes')
        def open_admission(self,*args): raise AssertionError('No admission changes')
    policy = Policy(stage/'correction.json.gz')
    contracts(read(stage/'runtime-contract-before.json'),read(stage/'runtime-contract-after.json'),policy)
    lantern_pair(read(stage/'lantern-before.json'),read(stage/'lantern-after.json'),policy)
    rt = Runtime(stage,m,save)
    with rt.locks():
        assert authenticate(stage, expected_sha) == m
        rt.check_locks(); rt.storage()
        before = rt.snapshot()
        assert before['image'] == m['baseline']['image']
        assert before['binaries'] == m['baseline']['binaries']
        assert before['cache'] == m['baseline']['cache']
        assert aa_catalog.capture(lambda q:rt.sql(q).strip()) == m['aa_catalog']
        items = policy.verify(rt.sql,'before'); rt.contract('before')
        rt.m['baseline'] = before
        save('preparation-started.json',dict(manifest=sha(stage/'manifest.json'),baseline=before))
        image = rt.image()
        rehearsal = rt.rehearsal(policy)
        assert policy.verify(rt.sql,'before') == items
        assert aa_catalog.capture(lambda q:rt.sql(q).strip()) == m['aa_catalog']
        after = rt.snapshot(); rt.compare(after,before)
        for field in ('config_sha256','started','workers'):
            assert after[field] == before[field]
        result = dict(status='PASS',scope='Isolated LocalDev preparation only; live installation not performed',
                      manifest=sha(stage/'manifest.json'),image=image,baseline=before,
                      rehearsal=rehearsal,items=items,storage=rt.storage(),aa_catalog=m['aa_catalog'])
        save('prepared.json',result)
        return result


if __name__ == '__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--stage',type=Path,required=True)
    parser.add_argument('--manifest-sha256',required=True)
    args=parser.parse_args();print(json.dumps(prepare(args.stage,args.manifest_sha256)))
