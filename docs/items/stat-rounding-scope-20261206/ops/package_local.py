"""Offline immutable LocalDev preparation package; no Docker/SQL execution."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]


def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def reviewed_sources(source, paths):
    """Bind reviewed source text without pretending Windows newline bytes match."""
    result={}
    for path in paths:
        relative=path.relative_to(ROOT).as_posix()
        committed=subprocess.check_output(['git','show',source+':'+relative],cwd=ROOT)
        raw=path.read_bytes()
        assert raw.replace(b'\r\n',b'\n')==committed.replace(b'\r\n',b'\n'), 'Uncommitted package source: '+relative
        result[relative]=dict(raw_sha256=hashlib.sha256(raw).hexdigest(),
                              git_blob_sha256=hashlib.sha256(committed).hexdigest())
    return result


def bind_payload_sources(files, binding):
    mapping={'content.py':HERE/'correction_content.py',
             'prepare_local.py':HERE/'prepare_local.py',
             'correction_sql.py':HERE.parent/'correction_sql.py',
             'aa_catalog.py':ROOT/'docs/items/stat-rounding-20261205/aa_catalog.py'}
    for name,path in mapping.items():
        expected=binding[path.relative_to(ROOT).as_posix()]['raw_sha256']
        assert hashlib.sha256(files[name]).hexdigest()==expected, 'Payload source changed: '+name
    own=HERE/'package_local.py'
    assert sha(own)==binding[own.relative_to(ROOT).as_posix()]['raw_sha256'], 'Packager changed during packaging'


def native_status(proof, typed, candidate_sha):
    assert proof['status']=='PASS' and proof['target']=='local'
    assert proof['exact_baseline_reproduced'] is True
    assert proof['retained_inputs_unchanged'] is True and proof['retained_inputs']==143
    assert typed['status']=='PASS' and typed['candidate_zone_sha256']==candidate_sha


def package(spec, destination):
    assert not destination.exists()
    assert re.fullmatch('[0-9a-f]{40}',spec['source'])
    source_binding=reviewed_sources(spec['source'],[
        HERE/'package_local.py',HERE/'prepare_local.py',HERE/'correction_content.py',
        HERE.parent/'correction_sql.py',ROOT/'docs/items/stat-rounding-20261205/aa_catalog.py'])
    prior=Path(spec['prior_stage'])
    assert sha(prior/'manifest.json') == spec['prior_manifest_sha256']
    old=json.loads((prior/'manifest.json').read_bytes())
    assert old['environment']=='local'
    for name,pin in old['files'].items():
        assert Path(name).name==name and not (prior/name).is_symlink()
        assert sha(prior/name)==pin,name
    # Explicit reused source set. No previous activation CLI is carried forward.
    reused=('content.py','data_runtime.py','paired_runtime.py','local_runtime.py',
            'snapshot.py','preservation.py','boot_config.py','common.py','world_count.py',
            'isolated.py','runtime-patterns.json','lantern_contract.py','world_start.py',
            'public_float.py','item_stat_rounding.py')
    files={name:(prior/name).read_bytes() for name in reused}
    for name,raw in files.items():
        assert hashlib.sha256(raw).hexdigest()==old['files'][name], 'Reused source changed: '+name
    files['baseline_content.py']=files.pop('content.py')
    files['content.py']=(HERE/'correction_content.py').read_bytes()
    files['prepare_local.py']=(HERE/'prepare_local.py').read_bytes()
    files['correction_sql.py']=(HERE.parent/'correction_sql.py').read_bytes()
    files['aa_catalog.py']=(ROOT/'docs/items/stat-rounding-20261205/aa_catalog.py').read_bytes()
    names=('correction.json.gz','projection.json','forward.sql.gz','rollback.sql.gz',
           'runtime-contract-before.json','runtime-contract-after.json','lantern-before.json',
           'lantern-after.json','layout.json','layout-provenance.json','candidate-build.json',
           'zone','cache-validator','capture.json')
    for name in names:files[name]=Path(spec['inputs'][name]).read_bytes()
    cap=json.loads(files['capture.json']); proof=json.loads(files['candidate-build.json'])
    plan=json.loads(gzip.decompress(files['correction.json.gz']))
    assert plan['summary']['environment']=='local'
    assert plan['summary']['current_sha256']==cap['rows_sha256']
    assert plan['summary']['records']==cap['records']==324798
    image=cap['before']['services']['game']['image']
    assert image=='sha256:1b7eb643fc8a02c180c0149e1dbc6b96b65e20a9f6dae10645d044f8c3172db2'
    assert cap['before']==cap['after']
    pins={name:hashlib.sha256(raw).hexdigest() for name,raw in files.items()}
    assert proof['baseline']['zone']==cap['before']['binaries']['zone']
    assert proof['binaries']=={'zone':pins['zone']}
    for key,name in (('runtime_contract_sha256','runtime-contract-after.json'),
                     ('before_runtime_contract_sha256','runtime-contract-before.json'),
                     ('last_lantern_catalog_sha256','lantern-after.json'),
                     ('before_last_lantern_catalog_sha256','lantern-before.json'),
                     ('cache_validator_sha256','cache-validator')):
        assert proof[key]==pins[name],key
    layout=json.loads(files['layout.json']);typed=json.loads(files['layout-provenance.json'])
    native_status(proof,typed,pins['zone'])
    assert proof['item_layout_sha256']==pins['layout.json']
    assert proof['layout_receipt_sha256']==pins['layout-provenance.json']
    assert typed['layout_sha256']==pins['layout.json']
    assert typed['shared_memory_sha256']==proof['shared_memory_sha256']==cap['before']['binaries']['shared_memory']
    assert typed['paired_zone_sha256']==cap['before']['binaries']['zone']
    assert typed['header_sha256']==proof['item_data_header_sha256']
    sys.path.insert(0,str(HERE.parent));sys.path.insert(0,str(ROOT/'tools'))
    import correction_sql
    projection=json.loads(files['projection.json'])
    for name,reverse in (('forward.sql.gz',False),('rollback.sql.gz',True)):
        assert gzip.decompress(files[name]).decode()==correction_sql.generate(plan,projection,reverse)
    manifest=dict(kind='local-item-scope-preparation',environment='local',source=spec['source'],
        archive=spec['archive'],cache_bytes=spec['cache_bytes'],files=pins,layout=layout,
        baseline=dict(image=image,binaries=cap['before']['binaries'],cache=cap['before']['caches']),
        binaries=proof['binaries'],aa_catalog=cap['aa_catalog'],
        reviewed_sources=source_binding,
        reuse=dict(manifest_sha256=spec['prior_manifest_sha256'],
                   files={name:old['files'][name] for name in reused}))
    assert Path(spec['archive']).is_absolute() and spec['cache_bytes']>0
    bind_payload_sources(files,source_binding)
    destination.mkdir(parents=True)
    for name,raw in files.items():
        with (destination/name).open('xb') as f:f.write(raw)
    with (destination/'manifest.json').open('x',encoding='utf8') as f:
        json.dump(manifest,f,indent=2);f.write('\n')
    return dict(status='PACKAGED_NOT_PREPARED',manifest_sha256=sha(destination/'manifest.json'))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--spec',type=Path,required=True)
    p.add_argument('--destination',type=Path,required=True);a=p.parse_args()
    print(json.dumps(package(json.loads(a.spec.read_bytes()),a.destination)))
