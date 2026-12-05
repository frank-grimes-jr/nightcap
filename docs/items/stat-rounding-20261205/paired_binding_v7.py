"""Pure/offline binding for the fresh AA-baseline production package."""
import hashlib
import json
from pathlib import Path
import re
import subprocess

import aa_baseline as pins

ZONE = '332483e245b6b9cb2ffab9abc20be022a5f761ba582e9516babf96e4c869cd8c'
SEMANTICS = 'source identifies reviewed rounding delta; baseline_source identifies retained AA native base'
SHARED = ('paired_runtime.py','data_runtime.py','content.py','item_stat_rounding.py','public_float.py','world_start.py')


def sha(path):
    with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def manifest_files(folder):
    m=json.loads((folder/'manifest.json').read_bytes())
    for name,pin in m['files'].items():
        path=folder/name
        assert Path(name).name==name and path.is_file() and not path.is_symlink()
        assert sha(path)==pin, 'Package file drift: '+name
    return m


def production_binding(m, build, aa):
    assert m['kind']=='item-zone-pair' and m['environment']=='production'
    assert m['source']==pins.DELTA_SOURCE
    pins.validate(m['baseline'])
    assert m['source_semantics']==SEMANTICS
    p=m['source_provenance']
    assert re.fullmatch('[0-9a-f]{40}',p['capture_source'])
    assert p==dict(pins.provenance(p['packaging_source']),capture_source=p['capture_source'])
    assert build['status']=='PASS' and build['target']=='production-aa'
    assert build['baseline']==pins.BINARIES
    assert m['binaries']==build['binaries']=={'zone':ZONE}
    assert m['files']['zone']==ZONE
    assert build['shared_memory_sha256']==pins.BINARIES['shared_memory']
    assert build['runtime_contract_sha256']==m['files']['runtime-contract-after.json']
    assert build['before_runtime_contract_sha256']==m['files']['runtime-contract-before.json']
    assert build['cache_validator_sha256']==m['files']['cache-validator']
    assert build['last_lantern_catalog_sha256']==m['files']['lantern-after.json']
    assert aa['baseline_sha256']==m['files']['baseline-capture.json']
    assert aa['preimages_sha256']==m['files']['preimages.json.gz']
    assert aa['provenance']==pins.provenance(p['capture_source'])
    assert set(aa['tables'])=={'aa_ability','aa_ranks','aa_rank_effects','aa_rank_prereqs'}
    assert m['files']['release.py'] != m['files']['release_core.py'], 'AA wrapper missing'
    for name in SHARED+('release_core.py','aa_catalog.py','aa_baseline.py','aa_catalog_check.py','aa_preserving_runtime.py','native_world_probe.py'):
        assert re.fullmatch('[0-9a-f]{64}',m['files'][name])


def package(folder):
    m=manifest_files(folder)
    build=json.loads((folder/'candidate-build.json').read_bytes())
    aa=json.loads((folder/'aa-catalog.json').read_bytes())
    production_binding(m,build,aa)
    return m,build,aa


def local_binding(local, lm, pm, build, local_manifest_sha):
    assert local['result']=='PASS' and local['workers']==12 and local['admission_open']
    assert local['errors']=={'native':0,'quest':0,'database':0}
    assert local['source']==lm['source']==pm['source']==pins.DELTA_SOURCE
    assert lm['kind']==pm['kind']=='item-zone-pair' and lm['environment']=='local'
    assert local['manifest_sha256']==local_manifest_sha
    assert local['policy_sha256']==lm['files']['item_stat_rounding.py']==pm['files']['item_stat_rounding.py']
    assert local['contract_sha256']==lm['files']['runtime-contract-after.json']==pm['files']['runtime-contract-after.json']
    assert local['zone_sha256']==lm['files']['zone']
    assert local['headers']==build['headers'] and build['status']=='PASS'
    assert local['native_user_probe_sha256']==pm['files']['native_world_probe.py'], 'Different validated native world probe'
    assert local['native_user_probe_source']=='docs/items/stat-rounding-20261205/native_world_probe.py'
    for key in ('continuation_v2_manifest_sha256','continuation_v2_terminal_sha256','continuation_v2_helper_sha256'):
        assert re.fullmatch('[0-9a-f]{64}',local[key]), 'Missing resolved LocalDev hold: '+key
    assert lm['files']['release.py']==pm['files']['release_core.py'], 'Different validated core lifecycle'
    for name in SHARED:
        assert lm['files'][name]==pm['files'][name], 'Different validated runtime: '+name


def sources(m, root):
    main=subprocess.check_output(['git','rev-parse','origin/main'],cwd=root,text=True).strip()
    for source in (m['source'],m['source_provenance']['packaging_source']):
        subprocess.run(['git','merge-base','--is-ancestor',source,main],cwd=root,check=True)
    subprocess.run(['git','merge-base','--is-ancestor',m['source_provenance']['capture_source'],
                    m['source_provenance']['packaging_source']],cwd=root,check=True)
    return main


def candidate_sources(m, root):
    """Offline rehearsal may precede main; activation retains sources()."""
    packaging=m['source_provenance']['packaging_source']
    capture=m['source_provenance']['capture_source']
    for source in (m['source'],capture):
        subprocess.run(['git','merge-base','--is-ancestor',source,packaging],cwd=root,check=True)
    prefix='docs/items/stat-rounding-20261205/'
    for name in ('package_production_aa.py','capture_production_aa.py','capture_aa.py',
                 'aa_baseline.py','aa_catalog.py','aa_catalog_check.py','aa_preserving_runtime.py','release_aa.py','native_world_probe.py'):
        raw=subprocess.check_output(['git','show',packaging+':'+prefix+name],cwd=root)
        assert raw.decode().replace('\r\n','\n')==(root/prefix/name).read_text(encoding='utf8'),name
        key='release.py' if name=='release_aa.py' else name
        if key in m['files']:
            assert sha(root/prefix/name)==m['files'][key],name
        if name=='package_production_aa.py':
            assert sha(root/prefix/name)==m['packaging_wrapper_sha256']
    return subprocess.check_output(['git','rev-parse','origin/main'],cwd=root,text=True).strip()
