"""Offline LocalDev package sealing; never installs or contacts a game runtime."""
import argparse
import copy
import difflib
import tempfile
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from progression_release import sha, TaskProjection, QUESTS, expected_quests
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
REPLACED={'aa','attack','client_packet','client_process','effects','exp','task_client_state','zoning'}
HELPERS=('data_runtime.py','paired_runtime.py','local_runtime.py','snapshot.py','preservation.py','boot_config.py','common.py','world_count.py','isolated.py','runtime-patterns.json','lantern_contract.py','world_start.py','public_float.py','item_stat_rounding.py','baseline_content.py','content.py','correction_sql.py','aa_catalog.py','native_world_probe.py','correction.json.gz','projection.json','runtime-contract-after.json','lantern-after.json','install_core.py','binary_release.py')

def read(p):return json.loads(p.read_bytes())

def validate_native(proof,current,zone):
    assert proof['status']=='PASS' and proof['target']==current['environment']
    assert proof['baseline']==current['current']['binaries']['zone'] and proof['zone']==sha(zone)
    assert proof['exact_baseline_reproduced'] is True
    left,right=proof['baseline_link_inputs'],proof['link_inputs']
    assert len(left)==144 and len(right)==145 and proof['retained_inputs']==136
    assert set(proof['replaced_units'])==REPLACED and set(proof['added_units'])=={'nightcap_progression'}
    removed,added=set(),set()
    for name,row in proof['replaced_units'].items():
        before,after=row['before_object'],row['after_object']
        assert left[before]==row['before_sha256'] and right[after]==row['after_sha256']
        assert Path(before).name in (name+'.o',name+'.cpp.o') and Path(after).name in (name+'.o',name+'.cpp.o')
        assert row['before_sha256']!=row['after_sha256']
        assert re.fullmatch('[0-9a-f]{64}',row['patch_sha256'])
        removed.add(before);added.add(after)
    row=proof['added_units']['nightcap_progression']
    assert right[row['object']]==row['sha256'];added.add(row['object'])
    assert len(removed)==8 and len(added)==9
    retained_left={k:v for k,v in left.items() if k not in removed}
    retained_right={k:v for k,v in right.items() if k not in added}
    assert retained_left==retained_right and len(retained_left)==136
    assert proof['dependencies']=='PASS' and proof['missing_config_smoke']=='PASS before DB' and proof['strip_proof']
    assert proof['header_inputs'] and proof['compile_commands'] and proof['link_command']

SOURCE_BASE='548d79f06e93cdf0a09b47c6b5310013d9e7e4f3'
# Set only from the authenticated retained zoning preimage, never a candidate.
ZONING_BASE_SHA256='46a55489ddbf070748f19e900f9c74f7f495a80509ad414e79b4d267943d119d'

def canonical(path):return path.read_bytes().replace(b'\r\n',b'\n')
def digest(raw):return hashlib.sha256(raw).hexdigest()

def supporting_evidence(review, receipt):
    """Archive actual probe/object bytes; all supporting pins are raw SHA256."""
    supporting=review.get('supporting_evidence',{})
    assert isinstance(supporting,dict)
    if any(row['outcome']=='REVIEWED_STATIC_CODEGEN' for row in review['units'].values()):
        assert supporting,'Static codegen review requires actual supporting evidence'
    evidence={}
    for relative,pin in supporting.items():
        assert isinstance(relative,str) and isinstance(pin,str) and re.fullmatch('[0-9a-f]{64}',pin)
        assert not Path(relative).is_absolute() and '..' not in Path(relative).parts
        path=receipt.parent/relative
        assert path.resolve().is_relative_to(receipt.parent.resolve())
        assert path.is_file() and not path.is_symlink() and sha(path)==pin,relative
        evidence[relative]=path
    return evidence

def composition_evidence(proof,receipt,review_pin):
    if proof['target']!='local':
        assert not review_pin
        return {}
    assert review_pin and proof['composition_review_sha256']==review_pin
    parents=proof['parent_receipts']
    assert set(parents)=={'parents/progression-build-reviewed.json','parents/appearance-build.json'}
    pins=dict(parents,**{proof['composition_review_file']:review_pin})
    evidence=supporting_evidence({'units':{},'supporting_evidence':pins},receipt)
    review=json.loads(evidence[proof['composition_review_file']].read_bytes())
    assert review['status']=='PASS_BY_REVIEW' and review['target']=='local'
    assert review['parent_receipts']==parents and review['zone_sha256']==proof['zone']
    assert review['full_zone_sha256']==proof['unstripped']
    original=receipt.parent/'build.json'
    assert sha(original)==review['proof_sha256']
    evidence['build.json']=original
    parent=json.loads(evidence['parents/progression-build-reviewed.json'].read_bytes())
    appearance=json.loads(evidence['parents/appearance-build.json'].read_bytes())
    assert appearance['status']==parent['status']=='PASS'
    assert appearance['zone']==proof['baseline'] and appearance['baseline_reproduced'] is True
    for key in ('replaced_units','added_units','new_source_inputs'):
        assert parent[key]==proof[key],key
    def without_dungeon(inputs):
        names=[n for n in inputs if Path(n).name in ('dungeon_service.o','dungeon_service.cpp.o')]
        assert len(names)==1
        return {k:v for k,v in inputs.items() if k!=names[0]}
    assert without_dungeon(parent['link_inputs'])==without_dungeon(proof['link_inputs'])
    return evidence

def validate_sources(proof,receipt,source,review_pin,preimage_review_pin):
    assert proof['source_base_ref']==SOURCE_BASE
    assert re.fullmatch('[0-9a-f]{64}',review_pin)
    evidence={}
    def pinned(relative,pin):
        path=receipt.parent/relative
        assert not Path(relative).is_absolute() and '..' not in Path(relative).parts
        assert path.is_file() and not path.is_symlink() and digest(canonical(path))==pin,relative
        evidence[relative]=path
        return canonical(path)
    assert re.fullmatch('[0-9a-f]{64}',preimage_review_pin)
    assert proof['preimage_review_sha256']==preimage_review_pin
    preimage_review=json.loads(pinned(proof['preimage_review_file'],preimage_review_pin))
    assert preimage_review['status']=='PASS_BY_REVIEW' and set(preimage_review['units'])==REPLACED
    evidence.update(supporting_evidence(preimage_review,receipt))
    for name,row in preimage_review['units'].items():
        assert row['shipping_object_sha256']==proof['replaced_units'][name]['before_sha256']
        assert re.fullmatch('[0-9a-f]{64}',row['preimage_object_sha256'])
        assert row['outcome'] in ('EXACT_FUNCTIONS','REVIEWED_STATIC_CODEGEN') and row['notes']
        pinned(row['comparison_file'],row['comparison_sha256'])
    for name,row in proof['replaced_units'].items():
        before=pinned(row['source_before_file'],row['source_before'])
        after=pinned(row['source_after_file'],row['source_after'])
        patch=pinned(row['patch_file'],row['patch_sha256'])
        assert row['transplant_review_sha256']==review_pin
        review=json.loads(pinned(row['transplant_review_file'],review_pin))
        assert review['status']=='PASS'
        reviewed=review['units'][name]
        for key in ('source_before','source_after','patch_sha256','reviewed_repo_delta_sha256'):
            assert reviewed[key]==row[key],(name,key)
        path='server-mods/code/zone/'+name+'.cpp'
        repo=subprocess.check_output(['git','show',source+':'+path],cwd=ROOT).replace(b'\r\n',b'\n')
        assert digest(repo)==row['reviewed_repo_source_sha256']
        if name=='zoning':
            assert ZONING_BASE_SHA256 and digest(before)==ZONING_BASE_SHA256
            baseline=before
        else:baseline=subprocess.check_output(['git','show',SOURCE_BASE+':'+path],cwd=ROOT).replace(b'\r\n',b'\n')
        delta=''.join(difflib.unified_diff(baseline.decode().splitlines(True),repo.decode().splitlines(True),fromfile='a/zone/'+name+'.cpp',tofile='b/zone/'+name+'.cpp')).encode()
        assert delta and digest(delta)==row['reviewed_repo_delta_sha256'],name
        # Exact patch application is independently reproduced; malformed paths or
        # extra file changes are rejected by comparing the complete temp tree.
        with tempfile.TemporaryDirectory() as temporary:
            temp=Path(temporary);(temp/'zone').mkdir();unit=temp/'zone'/f'{name}.cpp';unit.write_bytes(before)
            subprocess.run(['git','apply','--check','-'],input=patch,cwd=temp,check=True,capture_output=True)
            subprocess.run(['git','apply','-'],input=patch,cwd=temp,check=True,capture_output=True)
            assert canonical(unit)==after
            assert {p.relative_to(temp).as_posix() for p in temp.rglob('*') if p.is_file()}=={'zone/'+name+'.cpp'}
    expected={'server-mods/code/zone/nightcap_progression.cpp','server-mods/code/zone/nightcap_progression.h','server-mods/code/common/personal_era_policy.h'}
    assert set(proof['new_source_inputs'])==expected
    for path,pin in proof['new_source_inputs'].items():
        raw=subprocess.check_output(['git','show',source+':'+path],cwd=ROOT).replace(b'\r\n',b'\n')
        assert digest(raw)==pin,path
    added=proof['added_units']['nightcap_progression']
    assert added['source_sha256']==proof['new_source_inputs']['server-mods/code/zone/nightcap_progression.cpp']
    pinned(added['source_file'],added['source_sha256'])
    # header_inputs uses repository-relative keys for new compiled headers.
    for path in expected-{'server-mods/code/zone/nightcap_progression.cpp'}:
        assert proof['header_inputs'][path]==proof['new_source_inputs'][path]
    return evidence

def seal(previous,predecessor_pin,capture,zone,native_receipt,source,archive,output,before,sql_package,rehearsal,native_review_pin,preimage_review_pin,local_stage=None,composition_review_pin=None):
    assert __debug__ and not output.exists() and re.fullmatch('[0-9a-f]{40}',source)
    assert sha(previous/'manifest.json')==predecessor_pin
    old,current=read(previous/'manifest.json'),read(capture)
    assert old['kind']=='raid-art-20261208' and old['environment']==current['environment']
    assert current['environment'] in ('local','production')
    from predecessor import authenticate
    authenticate(previous,predecessor_pin,capsule=current['predecessor_capsule'])
    assert current['status']=='PASS' and current['predecessor_manifest']==predecessor_pin
    assert current['predecessor_verified_sha256']==sha(previous/'independent-verified.json')
    for name,pin in old['files'].items():
        p=previous/name
        assert Path(name).name==name and p.is_file() and not p.is_symlink() and sha(p)==pin,name
    proof=read(native_receipt);validate_native(proof,current,zone)
    native_evidence=validate_sources(proof,native_receipt,source,native_review_pin,preimage_review_pin)
    native_evidence.update(composition_evidence(proof,native_receipt,composition_review_pin))
    sys.path.insert(0,str(ROOT/'tools'))
    import personal_era_tasks as compiler
    before_data,after=read(before),read(sql_package/'after.json')
    assert before_data['environment']==current['environment']
    TaskProjection(before_data,after)
    assert compiler.plan(before_data)==after
    assert (sql_package/'forward.sql').read_text()==compiler.migration(before_data,after)
    assert (sql_package/'rollback.sql').read_text()==compiler.migration(after,before_data)
    rehearsed=read(rehearsal)
    assert rehearsed['status']=='PASS' and rehearsed['environment']==current['environment']
    assert rehearsed['forward_sha256']==sha(sql_package/'forward.sql') and rehearsed['rollback_sha256']==sha(sql_package/'rollback.sql')
    assert {r['case'] for r in rehearsed['cases']}=={'roundtrip','partial','case_drift','schema_drift',*('before_'+t for t in compiler.REFERENCES),*('after_'+t for t in compiler.REFERENCES)}
    assert all(r['status']=='PASS' for r in rehearsed['cases'])
    files={name:previous/name for name in (*HELPERS,'appearance.py','plan.json')}
    if current['environment']=='production':
        files.update({name:previous/name for name in ('production_release.py','historical_guard.py','original-preimages.json.gz')})
    files.update({name:HERE/name for name in ('progression_release.py','release_operator.py','package.py','predecessor.py','promotion.py')})
    files.update({'zone':zone,'capture.json':capture,'native-candidate.json':native_receipt,'tasks-before.json':before,'tasks-after.json':sql_package/'after.json','tasks-forward.sql':sql_package/'forward.sql','tasks-rollback.sql':sql_package/'rollback.sql','tasks-rehearsal.json':rehearsal,'personal_era.pl':ROOT/'server-mods/plugins/personal_era.pl','The_Ancient_Chronicler.pl':ROOT/'server-mods/quests/ecommons/The_Ancient_Chronicler.pl'})
    quest_files={path:dict(sha256=sha(files[name]),mode=current['quests'].get(path,{}).get('mode',0o644)) for path,name in QUESTS.items()}
    quests_after=expected_quests(current['quests'],quest_files)
    baseline=copy.deepcopy(current['current']);runtime_after=dict(baseline['runtime'])
    assert 'plugins/personal_era.pl' not in runtime_after
    assert 'quests/ecommons/The_Ancient_Chronicler.pl' in runtime_after
    for path,value in quest_files.items():runtime_after[path]=value['sha256']
    selector=None
    if current['environment']=='local':
        selector=Path(old['image_selector']['publication_key'])
        assert sha(selector)==baseline['publication'].pop(str(selector))
    # Bind every changed tracked source in this release, not just operator files.
    names=set(subprocess.check_output(['git','diff','--name-only','11f58f977',source],cwd=ROOT).decode().splitlines())
    names.update(p.relative_to(ROOT).as_posix() for p in HERE.glob('*.py'))
    assert {'server-mods/code/zone/nightcap_progression.cpp','server-mods/code/common/personal_era_policy.h','config/personal-era-policy.json','tools/personal_era_tasks.py','server-mods/plugins/personal_era.pl'}<=names
    bindings={}
    for name in sorted(names):
        path=ROOT/name
        if not path.is_file():continue
        blob=subprocess.check_output(['git','show',source+':'+name],cwd=ROOT)
        assert blob.replace(b'\r\n',b'\n')==path.read_bytes().replace(b'\r\n',b'\n'),'Commit reviewed source: '+name
        bindings[name]=hashlib.sha256(blob).hexdigest()
    output.mkdir(parents=True)
    # Archive the complete reviewed native evidence under flat authenticated names.
    native_files={}
    for index,(relative,path) in enumerate(sorted(native_evidence.items())):
        name=f'native-evidence-{index:02d}.txt'
        files[name]=path;native_files[relative]=name
    for name,path in files.items():
        with (output/name).open('xb') as f:f.write(path.read_bytes())
    if selector:
        with (output/'selector-before.yml').open('xb') as f:f.write(selector.read_bytes())
    manifest=dict(kind='personal-era-successor-v2',environment=current['environment'],source=source,archive=str(archive).replace('\\','/'),baseline=baseline,baseline_image_ref=baseline['image_ref'],binaries={'zone':sha(zone)},aa_catalog=current['aa_catalog'],helpers=old.get('helpers',{}),predecessor_manifest=predecessor_pin,native_binding=bindings,native_review_pin=native_review_pin,preimage_review_pin=preimage_review_pin,native_evidence=native_files,quest_files=quest_files,quests_before=current['quests'],quests_after=quests_after,runtime_after=runtime_after,files={p.name:sha(p) for p in output.iterdir()})
    required={'server-mods/code/zone/'+unit+'.cpp' for unit in REPLACED}
    required.update(proof['new_source_inputs'])
    required.update({'server-mods/plugins/personal_era.pl','server-mods/quests/ecommons/The_Ancient_Chronicler.pl','tools/personal_era_tasks.py','config/personal-era-policy.json'})
    required.update(p.relative_to(ROOT).as_posix() for p in HERE.glob('*.py'))
    assert required<=bindings.keys()
    manifest['progression_binding']={name:bindings[name] for name in sorted(required)}
    if selector:manifest['image_selector']=dict(publication_key=str(selector),before_sha256=sha(selector))
    if current['environment']=='production':
        assert local_stage is not None,'Independently verified local progression required'
        from promotion import local_validation,validate_pair
        validation=local_validation(local_stage);validate_pair(validation,manifest)
        with (output/'local-validation.json').open('x') as f:json.dump(validation,f,indent=2);f.write('\n')
        manifest['files']['local-validation.json']=sha(output/'local-validation.json')
    with (output/'manifest.json').open('x') as f:json.dump(manifest,f,indent=2);f.write('\n')
    return sha(output/'manifest.json')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('previous','capture','zone','native-receipt','archive','output','before','sql-package','rehearsal'):p.add_argument('--'+name,type=Path,required=True)
    for name in ('predecessor-pin','source','native-review-pin','preimage-review-pin'):p.add_argument('--'+name,required=True)
    p.add_argument('--local-stage',type=Path)
    p.add_argument('--composition-review-pin')
    print(seal(**vars(p.parse_args())))
