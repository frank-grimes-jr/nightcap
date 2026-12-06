"""Offline immutable correction package for the captured production successor."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
PRIOR='8fc3ca8c6cdd9959ec25354d7a6e0a04b6f607e9ae14008b554912baead16b29'
ORIGINAL='94d0efdaa10865611d27d0031866934de640eb233ff139a104b29593eeb5d347'

def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def binding(source,mapping):
    assert re.fullmatch('[0-9a-f]{40}',source)
    output={}
    for name,path in mapping.items():
        relative=path.relative_to(ROOT).as_posix()
        committed=subprocess.check_output(['git','show',source+':'+relative],cwd=ROOT)
        raw=path.read_bytes()
        assert raw.replace(b'\r\n',b'\n')==committed.replace(b'\r\n',b'\n'),relative
        output[name]=dict(path=relative,raw_sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha256=hashlib.sha256(committed).hexdigest())
    return output

def package(spec,destination):
    assert not destination.exists()
    prior=Path(spec['prior_stage'])
    assert sha(prior/'manifest.json')==spec['prior_manifest_sha256']==PRIOR
    old=json.loads((prior/'manifest.json').read_bytes())
    assert old['environment']=='production'
    reused=('content.py','data_runtime.py','paired_runtime.py','local_runtime.py','snapshot.py',
        'preservation.py','boot_config.py','common.py','world_count.py','isolated.py',
        'runtime-patterns.json','lantern_contract.py','world_start.py','public_float.py','item_stat_rounding.py')
    files={}
    for name in reused:
        path=prior/name
        assert path.is_file() and not path.is_symlink() and sha(path)==old['files'][name],name
        files[name]=path.read_bytes()
    files['baseline_content.py']=files.pop('content.py')
    mapping={'content.py':HERE/'correction_content.py','production_release.py':HERE/'production_release.py',
        'install_core.py':HERE/'install_local.py','correction_sql.py':HERE.parent/'correction_sql.py',
        'aa_catalog.py':ROOT/'docs/items/stat-rounding-20261205/aa_catalog.py',
        'native_world_probe.py':ROOT/'docs/items/stat-rounding-20261205/native_world_probe.py',
        'historical_guard.py':ROOT/'docs/items/stat-rounding-20261205/verify_rounded_production_v1.py',
        'package_production.py':Path(__file__).resolve(),
        'stripped_proof.py':HERE/'stripped_proof.py'}
    from stripped_proof import PROOF_FILES,validate as validate_stripped
    stripped=any(name in spec['inputs'] for name in PROOF_FILES)
    if stripped:
        assert all(name in spec['inputs'] for name in PROOF_FILES),'Incomplete stripped evidence'
        mapping['strip_successor.py']=HERE.parent/'native/strip_successor.py'
    sources=binding(spec['source'],mapping)
    files.update({name:path.read_bytes() for name,path in mapping.items()})
    names=('correction.json.gz','projection.json','forward.sql.gz','rollback.sql.gz',
        'runtime-contract-before.json','runtime-contract-after.json','lantern-before.json','lantern-after.json',
        'layout.json','layout-provenance.json','candidate-build.json','zone','cache-validator','capture.json','original-preimages.json.gz')
    files.update({name:Path(spec['inputs'][name]).read_bytes() for name in names})
    if stripped:
        files.update({name:Path(spec['inputs'][name]).read_bytes() for name in PROOF_FILES})
    pins={name:hashlib.sha256(raw).hexdigest() for name,raw in files.items()}
    assert pins['original-preimages.json.gz']==ORIGINAL
    cap=json.loads(files['capture.json']); proof=json.loads(files['candidate-build.json'])
    plan=json.loads(gzip.decompress(files['correction.json.gz']))
    assert plan['summary']['environment']=='production' and plan['summary']['current_sha256']==cap['rows_sha256']
    assert plan['summary']['records']==cap['records']==324799
    for key in ('services','workers','binaries','caches','channel_sha256','release'):
        assert cap['before'][key]==cap['after'][key],key
    before=cap['before'];game=before['services']['game']
    assert game['running'] and game['health']=='healthy' and game['restarts']==0
    assert proof['status']=='PASS' and proof['target']=='production'
    assert proof['exact_baseline_reproduced'] and proof['retained_inputs_unchanged'] and proof['retained_inputs']==143
    assert proof['baseline']['zone']==before['binaries']['zone'] and proof['binaries']=={'zone':pins['zone']}
    for key,name in (('runtime_contract_sha256','runtime-contract-after.json'),('before_runtime_contract_sha256','runtime-contract-before.json'),
        ('last_lantern_catalog_sha256','lantern-after.json'),('before_last_lantern_catalog_sha256','lantern-before.json'),
        ('cache_validator_sha256','cache-validator'),('item_layout_sha256','layout.json'),('layout_receipt_sha256','layout-provenance.json')):
        assert proof[key]==pins[name],key
    typed=json.loads(files['layout-provenance.json'])
    assert stripped==('post_link_strip_proof_sha256' in proof)==('post_link_strip_proof_sha256' in typed), 'Missing or unexpected strip evidence'
    postprocess=validate_stripped(files) if stripped else None
    assert typed['status']=='PASS' and typed['candidate_zone_sha256']==pins['zone']
    assert typed['layout_sha256']==pins['layout.json'] and typed['paired_zone_sha256']==before['binaries']['zone']
    assert typed['shared_memory_sha256']==proof['shared_memory_sha256']==before['binaries']['shared_memory']
    assert typed['header_sha256']==proof['item_data_header_sha256']
    sys.path.insert(0,str(HERE.parent));import correction_sql
    projection=json.loads(files['projection.json'])
    for name,reverse in (('forward.sql.gz',False),('rollback.sql.gz',True)):
        assert gzip.decompress(files[name]).decode()==correction_sql.generate(plan,projection,reverse)
    archive=PurePosixPath(spec['archive'])
    assert archive.is_absolute() and archive.is_relative_to('/mnt/archive') and '..' not in archive.parts
    assert spec['cache_bytes']>0
    manifest=dict(kind='production-item-scope-correction',environment='production',source=spec['source'],
        archive=str(archive),cache_bytes=spec['cache_bytes'],files=pins,reviewed_sources=sources,
        baseline=dict(image=game['image'],binaries=before['binaries'],cache=before['caches']),
        baseline_image_ref=game['configured_image'],binaries=proof['binaries'],helpers=old['helpers'],
        layout=json.loads(files['layout.json']),aa_catalog=cap['aa_catalog'],
        capture_identity={k:before[k] for k in ('services','workers','binaries','caches','channel_sha256','release')},
        reuse=dict(manifest_sha256=PRIOR,files={name:old['files'][name] for name in reused}))
    if postprocess:manifest['native_postprocessing']=postprocess
    for name,pin in sources.items():assert pins[name]==pin['raw_sha256']
    destination.mkdir(parents=True)
    for name,raw in files.items():
        with (destination/name).open('xb') as f:f.write(raw)
    (destination/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf8')
    return dict(status='PACKAGED_NOT_PREPARED',manifest_sha256=sha(destination/'manifest.json'))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--spec',type=Path,required=True);p.add_argument('--destination',type=Path,required=True)
    a=p.parse_args();print(json.dumps(package(json.loads(a.spec.read_bytes()),a.destination)))
