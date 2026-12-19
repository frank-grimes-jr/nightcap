"""Replace only the 26 existing HE90 meshes in the two managed Classic archives."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from build_winged_helmet_client import CLASSIC_ARCHIVES, helmet_files
from classic_model_archives import read_pfs, write_pfs
from classic_model_materials import _Wld
from helmet_wld import decode_mesh
from helmet_wld_layout import registered_meshes

ROOT = Path(__file__).resolve().parents[1]
BASE = {
    'global4_chr.s3d': '236c47432584be3875d34e36b7442b63f5194d90d80185662bcbf0b43fecae8d',
    'global_chr.s3d': '95a14fd148d82cd380e1d55aa2c95de435d4b9b19cc8cb2a2e103aa62992607d',
}

def digest(data):
    return hashlib.sha256(data).hexdigest()


def replace_heads(archive, current, canonical):
    """Retain the final palette and registration after the robe and HE91 passes."""
    if digest(current) != BASE[archive]:
        raise ValueError('Review changed Classic predecessor: ' + archive)
    files, source = read_pfs(current), read_pfs(canonical)
    name = archive[:-4] + '.wld'
    before, donor = _Wld(files[name]), _Wld(source[name])
    if files['humch0301.bmp'] != source['humch0301.bmp']:
        raise ValueError('Unexpected helmet bitmap')
    fragments = list(before.fragments)
    changed = set()
    for code in CLASSIC_ARCHIVES[archive]:
        target = code + 'HE90_DMSPRITEDEF'
        if target not in registered_meshes(before, code):
            raise ValueError('Unregistered predecessor: ' + target)
        idx = before.by_name[target][0] - 1
        prior = fragments[idx]
        replacement = bytearray(donor.fragments[donor.by_name[target][0] - 1])
        mesh = decode_mesh(replacement)
        if len(mesh['bones']) != 1 or mesh['bones'][0][1] != max(decode_mesh(prior)['bones'])[1]:
            raise ValueError('Unexpected head binding: ' + code)
        # The restored native face can use several actor-specific skin slots.
        # Every slot must still address the same material in the managed world.
        materials = []
        for world, fragment in ((before, prior), (donor, replacement)):
            palette = world.references(struct.unpack_from('<I', fragment, 16)[0])
            slots = [world.names[palette[i][1]-1] for _,i in mesh['polygon_materials']]
            materials.append(slots)
        if (materials[0] != materials[1] or len(slots) < 4 or
                slots[-3:] != [code+'_WING_'+m for m in ('SILVER','GOLD','IVORY')] or
                any(not name.startswith(code+'HE00') for name in slots[:-3])):
            raise ValueError('Unpaired helmet or face palette: ' + code)
        # Only name and palette IDs can differ after later archive passes.
        for field in (8, 16):
            replacement[field:field+4] = prior[field:field+4]
        fragments[idx] = bytes(replacement)
        changed.add(idx)
    prefix = files[name][:len(before.header) + len(before.strings)]
    files[name] = prefix + b''.join(fragments) + before.trailer
    result = write_pfs(files)
    reread = read_pfs(result)
    after = _Wld(reread[name])
    if reread != files or before.names != after.names or changed != {
        i for i,(a,b) in enumerate(zip(before.fragments,after.fragments,strict=True)) if a!=b
    }:
        raise ValueError('Unexpected archive delta')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('reference', 'installed', 'output'):
        parser.add_argument('--'+key, type=Path, required=True)
    args = parser.parse_args()
    out = args.output.resolve()
    if out.exists() or any(p.resolve() in out.parents for p in (args.installed,args.reference)):
        raise ValueError('Choose a new output outside both clients')
    mesh = (ROOT/'assets/winged-helmet/helmet-game-mesh.json').read_bytes()
    built, audit = helmet_files(args.reference, json.loads(mesh))
    results = {}
    for archive, raw in built.items():
        results[archive] = replace_heads(archive, (args.installed/archive).read_bytes(), raw)
        audit[archive].update(managed_source=BASE[archive], managed_output=digest(results[archive]))
    out.mkdir(parents=True)
    for name, data in results.items():
        (out/name).write_bytes(data)
        print(name, len(data), digest(data))
    (out/'helmet-audit.json').write_text(json.dumps(dict(mesh_sha256=digest(mesh),archives=audit),indent=2)+'\n')


if __name__ == '__main__':
    main()
