"""Preserve the independently built personal-era release and change only the dungeon guard."""
from pathlib import Path
import base64, hashlib, json, subprocess, sys

ROOT=Path(__file__).resolve().parents[3]
BUILDER='nightcap-qa-build-20261127'
PROGRESSION={'local':'cbb5f75c5918ee9473a9f58f80cc560a8a84b0f93c23add070269ff581831dcb',
             'production':'df9ec74f49be431fd5b26df7cdb1e301463de23aaa0f797e0c4dce416e75ea1f'}


def sha(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def compose(target, parent, socket):
    assert parent['target']==socket['target']==target
    assert parent['status']==socket['status']=='PASS'
    assert parent['zone']==PROGRESSION[target] and parent['baseline']==socket['baseline']
    source=Path('/tmp/nightcap-dungeon-sockets-20261209-v1')/target
    art=Path('/tmp/nightcap-raid-appearance-20261208-v1')/target
    original=Path('/tmp/nightcap-master-yael-20261206-v2')/target
    yael=json.loads((original/'build.json').read_bytes())
    folder='with-progression-final' if target=='production' else 'with-progression'
    work=source/folder
    work.mkdir()
    assert socket['zone']==sha(source/'zone') and socket['header']==sha(source/'dungeon_contract.h')
    assert socket['cache_validator']==sha(source/'cache-validator')
    assert sha(art/'zone')==parent['baseline']
    assert len(parent['link_inputs'])==145 and len(yael['link_inputs'])==144
    for inputs in (parent['link_inputs'],yael['link_inputs']):
        for file,digest in inputs.items():
            assert sha(file)==digest,file
    cwd=Path(yael['compile_command'][-1]).parents[2]/'build'
    obj=source/'dungeon_service.o'
    previous=art/'dungeon_service.o'
    assert sha(previous)==parent['link_inputs'][str(previous)]
    def link(args,name,replace=None):
        cmd=args[:]
        if replace:
            assert cmd.count(str(replace))==1
            cmd[cmd.index(str(replace))]=str(obj)
        cmd[cmd.index('-o')+1]=str(work/(name+'.full'))
        subprocess.run(cmd,cwd=cwd,check=True)
        subprocess.run(['objcopy','--strip-debug',work/(name+'.full'),work/name],check=True)
        return sha(work/name)
    assert link(yael['link_command'],'socket-parent',original/'candidate/dungeon_service.o')==socket['zone']
    assert link(parent['link_command'],'baseline')==parent['zone']
    assert sha(work/'baseline.full')==parent['unstripped']
    result=link(parent['link_command'],'zone',previous)
    assert result not in (parent['zone'],socket['zone'])
    deps=subprocess.check_output(['ldd','-r',work/'zone'],stderr=subprocess.STDOUT)
    assert b'not found' not in deps and b'undefined symbol' not in deps
    smoke=subprocess.run([work/'zone'],cwd=work,capture_output=True,timeout=45)
    assert smoke.returncode==1 and b'Loading server configuration failed' in smoke.stdout+smoke.stderr
    assert b'Connecting to MySQL' not in smoke.stdout+smoke.stderr
    proof=dict(socket,zone=result,baseline=parent['zone'],retained_inputs=144,
               socket_parent=socket['zone'],dungeon_object=sha(obj),previous_dungeon_object=sha(previous),
               appearance_parent=parent['baseline'],progression_parent_reproduced=True)
    (work/'build.json').write_text(json.dumps(proof,indent=2)+'\n')
    print(target,proof['baseline'],result,flush=True)


if __name__=='__main__':
    target=sys.argv[1]
    assert target in PROGRESSION
    base=ROOT/'artifacts/sockets'/target
    parent=Path(sys.argv[2])
    code='import base64,json,sys; s,p,b=json.load(sys.stdin); n={"__name__":"compose","__file__":"/tmp/compose/ops/file.py"};exec(base64.b64decode(s),n);n["compose"](sys.argv[1],p,b)'
    data=[base64.b64encode(Path(__file__).read_bytes()).decode(),json.loads(parent.read_bytes()),json.loads((base/'build.json').read_bytes())]
    subprocess.run(['docker','exec','-i',BUILDER,'python3','-B','-c',code,target],input=json.dumps(data).encode(),check=True)
    folder='with-progression-final' if target=='production' else 'with-progression'
    dest=base/folder
    dest.mkdir()
    src=f'{BUILDER}:/tmp/nightcap-dungeon-sockets-20261209-v1/{target}/{folder}/'
    for name in ('zone','build.json'):
        subprocess.run(['docker','cp',src+name,dest/name],check=True)
