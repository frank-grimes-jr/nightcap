"""Relink each installed appearance build and recompile just the dungeon contract consumer."""
import base64, hashlib, json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BUILDER = 'nightcap-qa-build-20261127'
OLD = Path('/tmp/nightcap-master-yael-20261206-v2')
ART = Path('/tmp/nightcap-raid-appearance-20261208-v1')
OUT = Path('/tmp/nightcap-dungeon-sockets-20261209-v1')


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def compile_target(target, files):
    prior = OLD/target
    work = OUT/target
    work.mkdir(parents=True, exist_ok=False)
    for name, data in files.items():
        (work/name).write_bytes(base64.b64decode(data))
    old = json.loads((prior/'build.json').read_bytes())
    art = ART/target
    installed = (work/'expected').read_text()
    assert sha(art/'zone') == installed
    assert sha(art/'dungeon_contract.h') == '48f8b9ca49b4588e0aa0f6ccd4b101f92cad685852cf33689a847d614138a165'
    for name, pin in (old['link_inputs'] | old['header_inputs']).items():
        assert sha(name) == pin, name
    command = old['compile_command'][:]
    cwd = Path(command[-1]).parents[2]/'build'
    vfs = Path(command[command.index('-ivfsoverlay')+1])
    assert sha(vfs) == old['vfs_sha256']
    mapping = json.loads(vfs.read_bytes())
    entry, = [r for r in mapping['roots'] if r['name'].endswith('/common/dungeon_contract.h')]
    unit, = [r for r in mapping['roots'] if r['name'].endswith('/zone/dungeon_service.cpp')]
    assert sha(unit['external-contents']) == old['source_after']
    assert sha(entry['external-contents']) == '2f06ddcc5253f3de0df703604ec693948e14836fc11a76b9b269a69dac402bda'
    def run(args):
        subprocess.run(args, cwd=cwd, check=True)
    def link(name, obj=None):
        argv = old['link_command'][:]
        if obj:
            argv[argv.index(str(prior/'candidate/dungeon_service.o'))] = str(obj)
        argv[argv.index('-o')+1] = str(work/(name+'.full'))
        run(argv)
        run(['objcopy','--strip-debug',work/(name+'.full'),work/name])
        return sha(work/name)
    assert link('baseline',art/'dungeon_service.o') == installed and sha(work/'baseline.full') == sha(art/'zone.full')
    entry['external-contents'] = str(work/'dungeon_contract.h')
    (work/'vfs.json').write_text(json.dumps(mapping))
    command[command.index('-ivfsoverlay')+1] = str(work/'vfs.json')
    command[command.index('-o')+1] = str(work/'dungeon_service.o')
    run(command)
    digest = link('zone',work/'dungeon_service.o')
    assert digest != installed
    flags = command[:command.index('-include')]+['-ivfsoverlay',str(work/'vfs.json'),'-O0','-g0']
    for src in ('layout','cache-validator'):
        run(flags+[work/(src+'.cpp'),'-o',work/src])
    layout = json.loads(subprocess.check_output([work/'layout']))
    dep = subprocess.check_output(['ldd','-r',work/'zone'],stderr=subprocess.STDOUT)
    assert b'not found' not in dep and b'undefined symbol' not in dep
    check = subprocess.run([work/'zone'],cwd=work,capture_output=True,timeout=50)
    assert check.returncode==1 and b'Loading server configuration failed' in check.stdout+check.stderr
    proof = dict(status='PASS',target=target,baseline=installed,zone=digest,
        header=sha(work/'dungeon_contract.h'),retained_inputs=143,source=old['source_after'],
        cache_validator=sha(work/'cache-validator'),layout=layout,baseline_reproduced=True)
    (work/'build.json').write_text(json.dumps(proof,indent=2)+'\n')
    print(proof,flush=True)


if __name__ == '__main__':
    target = sys.argv[1]
    assert target in ('production','local')
    native = ROOT/'docs/items/stat-rounding-20261205/balance/native'
    files = {'build.py':HERE/'build.py', 'dungeon_contract.h':ROOT/'server-mods/code/common/dungeon_contract.h',
             'cache-validator.cpp':native/'cache_validator.cpp','layout.cpp':HERE/'layout.cpp'}
    data = {k:base64.b64encode(p.read_bytes().replace(b'\r\n',b'\n')).decode() for k,p in files.items()}
    expected = json.loads((ROOT/f'docs/dungeons/appearance-20261208/{target}-verified.json').read_bytes())['workers'][0][2]
    data['expected']=base64.b64encode(expected.encode()).decode()
    code = "import sys,json,base64;d=json.load(sys.stdin);n={'__name__':'builder','__file__':'/tmp/nightcap/appearance/b.py'};exec(base64.b64decode(d['build.py']),n);n['compile_target'](sys.argv[1],d)"
    subprocess.run(['docker','exec','-i',BUILDER,'python3','-B','-c',code,target],input=json.dumps(data).encode(),check=True)
    dst=ROOT/'artifacts/sockets'/target
    dst.mkdir(exist_ok=True)
    for name in ('zone','build.json','cache-validator'):
        subprocess.run(['docker','cp',f'{BUILDER}:{OUT/target/name}',dst/name],check=True)
