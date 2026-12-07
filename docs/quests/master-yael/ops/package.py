"""Offline immutable Yael package; no server calls or activation."""
import argparse
import copy
import difflib
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

from yael_release import sha, SpawnProjection

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
HELPERS = ('data_runtime.py', 'paired_runtime.py', 'local_runtime.py', 'snapshot.py',
    'preservation.py', 'boot_config.py', 'common.py', 'world_count.py', 'isolated.py',
    'runtime-patterns.json', 'lantern_contract.py', 'world_start.py', 'public_float.py',
    'item_stat_rounding.py', 'baseline_content.py', 'content.py', 'correction_sql.py',
    'aa_catalog.py', 'native_world_probe.py', 'correction.json.gz', 'projection.json',
    'runtime-contract-after.json', 'lantern-after.json', 'install_core.py', 'binary_release.py')


def read(path):
    return json.loads(path.read_bytes())


def validate_native(proof, old, current, zone, source):
    assert proof['status'] == 'PASS' and proof['target'] == current['environment']
    assert proof['zone'] == sha(zone) and proof['baseline'] == current['current']['binaries']['zone']
    assert proof['exact_baseline_reproduced'] is True
    assert proof['current_receipt_sha256'] == old['files']['native-candidate.json']
    left, right = proof['baseline_link_inputs'], proof['link_inputs']
    retained = set(left) & set(right)
    assert len(left) == len(right) == 144 and len(retained) == proof['retained_inputs'] == 143
    assert all(left[n] == right[n] for n in retained)
    assert len(set(left)-retained) == len(set(right)-retained) == 1
    assert Path(next(iter(set(left)-retained))).name in ('dungeon_service.o', 'dungeon_service.cpp.o')
    assert Path(next(iter(set(right)-retained))).name == 'dungeon_service.o'
    assert proof['dependencies'] == 'PASS' and proof['missing_config_smoke'] == 'PASS before DB'
    assert proof['strip_proof']
    path='server-mods/code/zone/dungeon_service.cpp'
    before=subprocess.check_output(['git','show','0a346f8:'+path],cwd=ROOT).decode()
    after=subprocess.check_output(['git','show',source+':'+path],cwd=ROOT).decode()
    patch=''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='a/zone/dungeon_service.cpp',tofile='b/zone/dungeon_service.cpp')).encode()
    assert patch and hashlib.sha256(patch).hexdigest() == proof['patch_sha256']


def seal(previous, predecessor_pin, capture, zone, native_receipt, source, archive, output,
         before, sql_package, rehearsal, placement, geometry, local_stage=None):
    assert __debug__ and not output.exists() and re.fullmatch('[0-9a-f]{40}',source)
    assert sha(previous/'manifest.json') == predecessor_pin
    old, current = read(previous/'manifest.json'), read(capture)
    assert old['kind'] == 'direct-heal-binary-only-v1'
    assert current['status'] == 'PASS' and current['predecessor_manifest'] == predecessor_pin
    assert current['environment'] == old['environment']
    assert current['predecessor_verified_sha256'] == sha(previous/'independent-verified.json')
    for name,pin in old['files'].items():
        p=previous/name
        assert Path(name).name==name and p.is_file() and not p.is_symlink() and sha(p)==pin,name
    proof=read(native_receipt)
    validate_native(proof,old,current,zone,source)
    before_data, after_data = read(before), read(sql_package/'after.json')
    assert before_data['environment'] == current['environment']
    SpawnProjection(before_data,after_data)
    sys.path.insert(0,str(ROOT/'tools'))
    import master_yael
    expected,forward,inverse=master_yael.generate(before_data,read(placement))
    assert expected==after_data
    assert (sql_package/'forward.sql').read_text(encoding='utf8')==forward
    assert (sql_package/'rollback.sql').read_text(encoding='utf8')==inverse
    rehearsed=read(rehearsal)
    assert rehearsed['status']=='PASS'
    assert rehearsed['forward_sha256']==sha(sql_package/'forward.sql')
    assert rehearsed['rollback_sha256']==sha(sql_package/'rollback.sql')
    assert {r['case'] for r in rehearsed['cases']}=={'roundtrip','loot_drift','partial','saved_before','saved_after'}
    assert all(r['status']=='PASS' for r in rehearsed['cases'])
    assert read(placement)['geometry_sha256']==sha(geometry)
    baseline=copy.deepcopy(current['current'])
    files={name:previous/name for name in HELPERS}
    if current['environment']=='production':
        files.update({name:previous/name for name in ('production_release.py','historical_guard.py','original-preimages.json.gz')})
    extras={}
    if current['environment']=='local':
        selector=Path(old['image_selector']['publication_key'])
        assert sha(selector)==baseline['publication'].pop(str(selector))
        extras['selector-before.yml']=selector.read_bytes()
    bindings={}
    for relative in ['server-mods/code/zone/dungeon_service.cpp','tools/master_yael.py',
                     'tools/master_yael_capture.py','tools/content_patch.py','tools/pok_hub_migration.py',
                     'tools/tests/test_dungeon_lifecycle.py',
                     *[p.relative_to(ROOT).as_posix() for p in sorted(HERE.glob('*.py'))]]:
        path=ROOT/relative
        blob=subprocess.check_output(['git','show',source+':'+relative],cwd=ROOT)
        assert blob.replace(b'\r\n',b'\n')==path.read_bytes().replace(b'\r\n',b'\n'),'Commit reviewed source: '+relative
        bindings[relative]=hashlib.sha256(blob).hexdigest()
    for name in ('yael_release.py','release_operator.py','package.py'):
        files[name]=HERE/name
    if current['environment']=='production':
        assert local_stage is not None, 'Actual verified LocalDev stage is required'
        from production_gate import local_validation
        validation=local_validation(local_stage)
        extras['local-validation.json']=(json.dumps(validation,indent=2)+'\n').encode('utf8')
        for name in ('production_gate.py','production_operator.py'):
            files[name]=HERE/name
    files.update({'zone':zone,'capture.json':capture,'native-candidate.json':native_receipt,
        'yael-before.json':before,'yael-after.json':sql_package/'after.json',
        'yael-forward.sql':sql_package/'forward.sql','yael-rollback.sql':sql_package/'rollback.sql',
        'yael-rehearsal.json':rehearsal,'yael-placement.json':placement,'yael-geometry.json':geometry})
    if current['environment']=='production':
        from production_gate import validate_pair
        validate_pair(validation,dict(kind='master-yael-spawn-v1',environment='production',source=source,
            baseline=baseline,binaries={'zone':sha(zone)},native_binding=bindings,
            files={'yael-forward.sql':sha(sql_package/'forward.sql')}),proof)
    output.mkdir(parents=True)
    for name,path in files.items():
        with (output/name).open('xb') as stream:stream.write(path.read_bytes())
    for name,raw in extras.items():
        with (output/name).open('xb') as stream:stream.write(raw)
    manifest=dict(kind='master-yael-spawn-v1',environment=current['environment'],source=source,
        archive=str(archive).replace('\\','/'),baseline=baseline,baseline_image_ref=baseline['image_ref'],
        binaries={'zone':sha(zone)},aa_catalog=current['aa_catalog'],helpers=old.get('helpers',{}),
        predecessor_manifest=predecessor_pin,native_binding=bindings,
        files={p.name:sha(p) for p in output.iterdir()})
    if current['environment']=='local':
        manifest['image_selector']=dict(publication_key=str(selector),before_sha256=sha(selector))
    with (output/'manifest.json').open('x') as stream:json.dump(manifest,stream,indent=2);stream.write('\n')
    return sha(output/'manifest.json')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('previous','capture','zone','native-receipt','archive','output','before','sql-package','rehearsal','placement','geometry'):
        p.add_argument('--'+name,type=Path,required=True)
    for name in ('predecessor-pin','source'):p.add_argument('--'+name,required=True)
    p.add_argument('--local-stage',type=Path)
    a=p.parse_args();print(seal(**vars(a)))
