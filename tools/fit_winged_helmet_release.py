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
    'global_chr.s3d': 'a20eaecaf0bb0e08342d600753fa013dafdc97b18691315245d9f5c1858822b5',
    'global4_chr.s3d': '3be6dc0b70b502648045faa0e71f600140c053fe2b772ec77631ce1cb8cf8091',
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
        for world, fragment in ((before, prior), (donor, replacement)):
            palette = world.references(struct.unpack_from('<I', fragment, 16)[0])
            slots = [world.names[palette[i][1]-1] for _,i in mesh['polygon_materials']]
            if slots != [code+'_WING_'+metal for metal in ('SILVER','GOLD','IVORY')]:
                raise ValueError('Unpaired helmet palette: ' + code)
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
