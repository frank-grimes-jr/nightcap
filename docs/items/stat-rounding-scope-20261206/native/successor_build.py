"""Fresh production correction build preserving deployed Twin Grip Dual Wield.

Reuses the reviewed build machinery, not old build outputs. Every baseline and
candidate contract consumer compiles anew in a distinct isolated QA directory.
"""
import base64
import json
from pathlib import Path
import subprocess

import build

HERE = build.HERE
ROOT = build.ROOT
CONTAINER = build.CONTAINER
STAGE = Path('/tmp/nightcap-item-stat-rounding-scope-20261206-v3')
EXPECTED = {'production': 'cc73fdeaf6a4b0ddc67883ab13e9fef7817a3f8cb62d05207dbed59bfce4333b'}
DIRECT = 'e2fb73af4ffc887ec678a91a417c1ce3d4c6026180c97840a0f69e74517b9f14'
ARTIFACT = 'artifacts/item-stat-rounding-scope-20261206/native/production-successor-v1'
sha, read, write = build.sha, build.read, build.write
legacy_inputs = build.production_inputs


def production_inputs():
    # The original reader authenticates the direct-equipment predecessor first.
    build.EXPECTED['production'] = DIRECT
    try:
        config = legacy_inputs()
    finally:
        build.EXPECTED['production'] = EXPECTED['production']
    successor = Path('/tmp/twin-grip-dual-wield-yt9xfbqr')
    pins = {
        'attack.cpp.o': 'c345cf42398b6df3b0f07da66ad5d8152d73b3e2c1550ec0bd74cd1020925eca',
        'attack.cpp': 'f3240c74e60d2da5f1e551de5fa3703a5f8f5c8989def2b6e385133cab7499e7',
        'zone': EXPECTED['production'],
        'base': '160a8cd7a52ca5e11eb36173337a466ce90f75408d43d91693ecad033332a19d',
        'before': '5a3f046065439afd7028f21d26cbe2225002d8013a11e9a7253c421f922d4432',
        'after': '88fa2b7e6477d7678d6e6e87bd2cb7322e011c690132f5f15594408308153bc3',
    }
    build.check_inputs({str(successor / p): h for p, h in pins.items()})
    attacks = [p for p in config['inputs'] if Path(p).name == 'attack.cpp.o']
    if len(attacks) != 1:
        raise RuntimeError('Expected exactly one predecessor combat object')
    config['predecessor'] = DIRECT
    config['predecessor_link'] = config['link'].copy()
    config['link'] = [str(successor/'attack.cpp.o') if p == attacks[0] else p for p in config['link']]
    del config['inputs'][attacks[0]]
    config['inputs'][str(successor/'attack.cpp.o')] = pins['attack.cpp.o']
    config['extra_sources'].update({str(successor/p): h for p,h in pins.items()})
    config['zone'] = successor/'zone'
    if len(config['inputs']) != 144:
        raise RuntimeError('Successor input count changed')
    return config


def native_build(payload):
    if payload['target'] != 'production' or payload.get('verified_baseline'):
        raise RuntimeError('Successor requires fresh production baseline compilation')
    build.production_inputs = production_inputs
    build.STAGE = STAGE
    build.EXPECTED['production'] = EXPECTED['production']
    build.native_build(payload)


def main():
    paths = {name: HERE/name for name in ('build.py','successor_build.py','prepare.py','item_layout.cpp')}
    paths.update({'headers/'+name: ROOT/'server-mods/code/common'/name for name in build.HEADERS})
    pins = {name: sha(path) for name,path in paths.items()}
    payload = dict(target='production', sha256=pins, verified_baseline=False,
                   files={name:base64.b64encode(path.read_bytes()).decode() for name,path in paths.items()})
    loader = """import base64,json,sys,types
d=json.load(sys.stdin)
b=types.ModuleType('build');b.__file__='/tmp/nightcap-item-stat-rounding-scope-20261206-v3/build.py'
exec(compile(base64.b64decode(d['files']['build.py']),b.__file__,'exec'),b.__dict__);sys.modules['build']=b
n={'__name__':'successor_builder','__file__':'/tmp/nightcap-item-stat-rounding-scope-20261206-v3/successor_build.py'}
exec(compile(base64.b64decode(d['files']['successor_build.py']),n['__file__'],'exec'),n);n['native_build'](d)
"""
    subprocess.run(['docker','exec','-i',CONTAINER,'python3','-B','-c',loader],input=json.dumps(payload).encode(),check=True)
    for name,path in paths.items():
        if sha(path) != pins[name]:
            raise RuntimeError('Checkout source changed during build: '+name)
    output = ROOT/ARTIFACT
    if output.exists():
        raise RuntimeError('Fresh export directory required')
    output.mkdir(parents=True)
    subprocess.run(['docker','cp',CONTAINER+':'+str(STAGE/'production')+'/.',str(output)],check=True)
    report = read(output/'build.json')
    assert report['status']=='PASS' and report['baseline']==EXPECTED['production']
    assert sha(output/'after/zone')==report['candidate']
    compact={key:value for key,value in report.items() if key not in {'baseline_link_inputs','candidate_link_inputs','source_inputs','compile_flags','link_recipe'}}
    compact.update(full_receipt_sha256=sha(output/'build.json'),artifact_directory=str(output))
    write(HERE/'build-production-successor.json',compact)
    print(json.dumps(dict(status='PASS',baseline=report['baseline'],candidate=report['candidate'],artifact_directory=str(output))))


if __name__ == '__main__':
    main()
