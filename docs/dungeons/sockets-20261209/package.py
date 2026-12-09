"""Seal only this catalog and authenticated predecessor helpers. No live writes."""
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from capture import LOCAL, PINS, ROOT
from release import sha, read, save
import socket_policy

HERE=Path(__file__).resolve().parent
ART=ROOT/'artifacts/sockets'
REMOTE='/mnt/archive/nightcap-releases/'
sys.path.insert(0,str(ROOT/'tools'))


def seal(target,version,source):
    assert target in PINS and version.isdigit() and len(source)==40
    prior=Path(LOCAL) if target=='local' else Path(LOCAL).parent/'raid-art-20261208-production-v1'
    pin=PINS[target]
    assert sha(prior/'manifest.json')==pin
    old=read(prior/'manifest.json')
    capture=read(ART/(target+'.json'))
    assert capture['predecessor_manifest']==pin and capture['status']=='PASS'
    assert capture['predecessor_verified_sha256']==sha(prior/'independent-verified.json')
    baseline=capture['current']
    assert baseline['image']==read(prior/'independent-verified.json')['image']
    proof=read(ART/target/'build.json')
    assert proof['target']==target and proof['baseline']==baseline['binaries']['zone']
    assert proof['header']==sha(ROOT/'server-mods/code/common/dungeon_contract.h')
    assert proof['retained_inputs']==143 and proof['zone']==sha(ART/target/'zone')
    files=[*HERE.glob('*.py'),HERE/'layout.cpp',ROOT/'server-mods/code/common/dungeon_contract.h',
           ROOT/'docs/dungeons/runtime-contract.json',ROOT/'docs/dungeons/catalog.json',
           *(ROOT/'tools'/name for name in ('dungeon_sockets.py','dungeon_appearance.py','dungeon_catalog.py',
             'chapterhouse_content.py','warhelm_content.py','dungeon_refresh_contract.py'))]
    bindings={}
    for path in files:
        name=path.relative_to(ROOT).as_posix()
        blob=subprocess.check_output(['git','show',source+':'+name],cwd=ROOT)
        assert blob.replace(b'\r\n',b'\n')==path.read_bytes().replace(b'\r\n',b'\n'),name
        bindings[name]=hashlib.sha256(blob).hexdigest()
    rows=socket_policy.plan()
    name=f'dungeon-sockets-20261209-{target}-v{version}'
    stage=ART/name
    archive=str(ART/(name+'-runtime')) if target=='local' else REMOTE+name+'-runtime'
    stage.mkdir()
    if target=='local':
        Path(archive).mkdir()
    for key,digest in old['files'].items():
        assert Path(key).name==key and sha(prior/key)==digest,key
        if key in ('appearance.py','release.py','plan.json','build.json','cache-validator',
                   'runtime-contract-before.json','forward.sql.gz','rollback.sql.gz'):
            continue
        if key.startswith('yael') or key in ('zone','capture.json','native-candidate.json','package.py',
           'production_gate.py','production_operator.py','release_operator.py','local-validation.json','selector-before.yml'):
            continue
        dest='runtime-contract-before.json' if key=='runtime-contract-after.json' else key
        shutil.copyfile(prior/key,stage/dest)
    shutil.copyfile(prior/'lantern-after.json',stage/'lantern-before.json')
    shutil.copyfile(ROOT/'docs/dungeons/runtime-contract.json',stage/'runtime-contract-after.json')
    for key in ('build.json','cache-validator','zone'):
        shutil.copyfile(ART/target/key,stage/key)
    for key in ('socket_policy.py','release.py'):
        shutil.copyfile(HERE/key,stage/key)
    save(stage,'plan.json',rows)
    for reverse,key in enumerate(('forward','rollback')):
        (stage/(key+'.sql.gz')).write_bytes(gzip.compress(socket_policy.statement(rows,reverse).encode(),mtime=0))
    m=dict(kind='dungeon-sockets-20261209',environment=target,source=source,archive=archive,baseline=baseline,
           baseline_image_ref=baseline['image_ref'],binaries={'zone':proof['zone']},header=proof['header'],
           layout=proof['layout'],cache_bytes=440000000,aa_catalog=capture['aa_catalog'],helpers=old.get('helpers',{}),
           predecessor_manifest=pin,bindings=bindings,plan=sha(stage/'plan.json'))
    if target=='local':
        selector=Path(old['image_selector']['publication_key'])
        assert sha(selector)==baseline['publication'].pop(str(selector))
        shutil.copyfile(selector,stage/'selector-before.yml')
        m['image_selector']=dict(publication_key=str(selector),before_sha256=sha(selector))
    m['files']={p.name:sha(p) for p in stage.iterdir()}
    save(stage,'manifest.json',m)
    print(stage,sha(stage/'manifest.json'))


if __name__=='__main__':
    seal(*sys.argv[1:])
