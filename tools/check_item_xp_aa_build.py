"""Compile changed full zone units in the retained QA container; never install/link."""
import argparse
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
FILES = ['common/item_xp_aa.h', 'common/item_xp_inventory.h', 'common/nightcap_aa_policy.h',
         'zone/aa.cpp', 'zone/advanced_loot_inventory.cpp', 'zone/advanced_loot_inventory.h']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--container', default='nightcap-qa-build-20261127')
    parser.add_argument('--base', default='/tmp/nightcap-raid-augments-shipping-20261112-v3/source')
    parser.add_argument('--vfs', default='/tmp/raid-native-20261202/candidate/vfs.json')
    parser.add_argument('--stage', default='/tmp/nightcap-aa-item-experience-20261203')
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    data = {name: (ROOT/'server-mods/code'/name).read_text(encoding='utf-8') for name in FILES}
    script = r'''
import hashlib,json,shlex,shutil,subprocess
from pathlib import Path
stage=Path(STAGE);base=Path(BASE)
assert stage.parent==Path('/tmp') and stage.name.startswith('nightcap-aa-item-experience-')
stage.mkdir();overlay=stage/'source';overlay.mkdir()
vfs=json.loads(Path(VFS).read_text())
replaced={str(base/name) for name in FILES}
vfs['roots']=[r for r in vfs['roots'] if r['name'] not in replaced]
for name,text in FILES.items():
 p=overlay/name
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text)
 vfs['roots'].append({'type':'file','name':str(base/name),'external-contents':str(p)})
(stage/'vfs.json').write_text(json.dumps(vfs))
flags=Path('/home/eqemu/code/build/zone/CMakeFiles/zone.dir/flags.make')
values=dict(line.split(' = ',1) for line in flags.read_text().splitlines() if ' = ' in line)
options=sum((shlex.split(values[k]) for k in ('CXX_DEFINES','CXX_INCLUDES','CXX_FLAGS')),[])
pch=stage/'pch.hxx'
pch.write_text(Path('/home/eqemu/code/build/zone/CMakeFiles/zone.dir/cmake_pch.hxx').read_text().replace('/home/eqemu/code',str(base)))
result={'scope':'Full translation units only; no link, installation or runtime changes',
 'base':str(base),'files':{k:hashlib.sha256((overlay/k).read_bytes()).hexdigest() for k in FILES},'units':[]}
for name in ('zone/aa.cpp','zone/advanced_loot_inventory.cpp'):
 obj=stage/(Path(name).stem+'.o')
 cmd=['clang++','-ivfsoverlay',str(stage/'vfs.json'),'-I'+str(base),'-I'+str(base/'zone'),
  *options,'-include',str(pch),'-c',str(base/name),'-o',str(obj)]
 print('Compiling '+name,flush=True)
 p=subprocess.run(cmd,capture_output=True,text=True)
 (stage/(obj.stem+'.log')).write_text(p.stdout+p.stderr)
 result['units'].append({'file':name,'returncode':p.returncode,'object_sha256':hashlib.sha256(obj.read_bytes()).hexdigest() if p.returncode==0 else None})
 (stage/'build.json').write_text(json.dumps(result,indent=2)+'\n')
 if p.returncode:print(p.stdout+p.stderr);raise SystemExit(p.returncode)
print(json.dumps(result))
'''
    preamble = '\n'.join(f'{key}={value!r}' for key, value in {
        'STAGE': args.stage, 'BASE': args.base, 'VFS': args.vfs, 'FILES': data}.items())+'\n'
    result = subprocess.run(['docker', 'exec', '-i', args.container, 'python3', '-'], input=preamble+script, text=True)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(['docker', 'cp', f'{args.container}:{args.stage}/build.json', str(args.out)], check=True)
    raise SystemExit(result.returncode)


if __name__ == '__main__':
    main()
