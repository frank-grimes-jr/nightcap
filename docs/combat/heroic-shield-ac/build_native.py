"""Build the heroic STR and shield AC candidate against the reproduced shipping zone."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, '/work')
import build as b
sys.path.insert(0, '/work/ascended-seven')
import native

STAGE = Path('/work/heroic-shield-ac')
LOCAL = '--local-baseline' in sys.argv
OUTPUT = Path('/tmp/heroic-shield-ac-20261203' + ('-local' if LOCAL else ''))
UNITS = ('attack', 'bonuses', 'tune')
FILES = [f'zone/{name}.cpp' for name in UNITS] + ['zone/mob.h']


def main():
    OUTPUT.mkdir(exist_ok=True)
    baseline = OUTPUT/'baseline'
    baseline.mkdir(exist_ok=True)
    candidate = OUTPUT/'candidate'
    candidate.mkdir(exist_ok=True)
    b.stage = Path('/tmp/bag-sort-native-20261130/stage')
    extra = {
        'loot': '/tmp/ascended-seven-20261127/final/loot.o',
        'client_packet': str(b.out/'candidate/client_packet.o'),
        'dungeon_service': '/tmp/raid-native-20261202/candidate/dungeon_service.o',
        'attack': '/tmp/raid-native-20261202/candidate/attack.o',
        'mob': '/tmp/raid-native-20261202/candidate/mob.o',
        'spawn2': '/tmp/raid-native-20261202/candidate/spawn2.o',
    }
    if LOCAL:
        extra = {'loot': extra['loot'], 'client_packet': extra['client_packet'],
                 'dungeon_service': str(b.out/'contract/dungeon_service.o')}
    previous = '656b744914f1c19837476667685de3678d0952e98ee16ba131a744039c1f8189'
    if LOCAL:
        previous = '123252ca3d4bfe445f96adfe6646d60b4c6b64a8f4f7131b088999e7cefebc3a'
    shipped = b.link(extra, baseline)
    assert b.pin(baseline/'zone') == previous
    print('Reproduced shipping zone '+previous, flush=True)
    layer_path = '/tmp/bag-sort-native-20261130/candidate.json' if LOCAL else '/tmp/raid-native-20261202/candidate/vfs.json'
    layer = json.loads(Path(layer_path).read_bytes())
    original = {name: native.source_from(layer, b.source/name) for name in FILES}
    source = candidate/'source'
    for name, path in original.items():
        dest = source/name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(path.read_bytes().replace(b'\r\n', b'\n'))
    before = {name: b.pin(source/name) for name in FILES}
    patch = STAGE/'approved.patch'
    subprocess.run(['patch', '--batch', '--forward', '--fuzz=0', '-p3', '-i', patch], cwd=source, check=True)
    after = {name: b.pin(source/name) for name in FILES}
    assert all(before[name] != after[name] for name in FILES)
    roots = {r['name']: r for r in layer['roots']}
    for name in FILES:
        roots[str(b.source/name)] = {'type': 'file', 'name': str(b.source/name), 'external-contents': str(source/name)}
    layer['roots'] = list(roots.values())
    vfs = candidate/'vfs.json'
    vfs.write_text(json.dumps(layer))
    pch_flags = b.flags(b.obj_path/'cmake_pch.hxx.pch')
    pch_flags = pch_flags[:pch_flags.index('-MD')]
    b.pch = candidate/'zone.pch'
    b.command([*pch_flags, '-ivfsoverlay', str(vfs), '-o', str(b.pch), '-c',
               str(b.build/b.obj_path/'cmake_pch.hxx.cxx')], candidate/'pch.log')
    print('Built current-source PCH', flush=True)
    effective = {str(p.relative_to(b.source)): b.pin(native.source_from(layer, p))
                 for p in b.source.rglob('*') if p.is_file() and '.git' not in p.parts}
    pins = None
    for name in UNITS:
        obj = candidate/(name+'.o')
        b.compile(name, vfs, obj)
        extra[name] = str(obj)
        print('Compiled '+name, flush=True)
    pins = b.link(extra, candidate)
    same = shipped.keys() & pins.keys()
    assert len(pins) == len(shipped) == 144 and len(same) == 141
    assert all(pins[name] == shipped[name] for name in same)
    assert native.dependencies(candidate/'zone') == native.dependencies(baseline/'zone')
    assert all(b.pin(native.source_from(layer, b.source/name)) == pin for name, pin in effective.items())
    symbols = subprocess.check_output(['nm', '-C', candidate/'zone'], text=True)
    assert ' T Mob::GetShieldACBonus()' in symbols
    assert ' T Client::SortBags()' in symbols
    result = dict(source='ad375c13e8a060253d2ea3661c07a5f3c076f59d', previous=previous,
                  zone=b.pin(candidate/'zone'), units=list(UNITS), retained_link_inputs=len(same),
                  source_before=before, source_after=after, effective_source=effective,
                  link_inputs=pins, approved_patch=b.pin(patch), smoke=native.smoke(candidate/'zone'),
                  client_cache_pairing='Existing binaries other than zone, quests, caches and signed client retained',
                  player_qa='open')
    shutil.copyfile(candidate/'zone', STAGE/('zone-local' if LOCAL else 'zone'))
    (STAGE/('native-build-local.json' if LOCAL else 'native-build.json')).write_text(json.dumps(result, indent=2)+'\n')
    print('Built heroic/shield AC zone '+result['zone'], flush=True)


if __name__ == '__main__':
    main()
