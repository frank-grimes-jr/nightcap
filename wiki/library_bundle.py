"""Prepare the host's private reader directory separately from the static wiki."""
import argparse
import hashlib
import json
from pathlib import Path
import library_seed

HERE = Path(__file__).resolve().parent
SCRIPTS = ('craft_sources.py', 'library_capture.py', 'library_index.py', 'library_refresh.py',
           'loot_capture.py', 'loot_refresh.py', 'loot_model.py')
CONFIG = ('nightcap-wiki-library.service', 'nightcap-wiki-library.timer', 'library-nginx.conf')


def bundle(target):
    target = target.resolve()
    if target.is_relative_to(HERE/'dist') or 'public' in target.parts:
        raise ValueError('Use a new private directory outside the public site')
    files = {name:(HERE/name).read_bytes() for name in SCRIPTS + CONFIG}
    files['seed.json'] = json.dumps(library_seed.seed(),separators=(',', ':')).encode()
    target.mkdir(mode=0o700, exist_ok=False)
    manifest = []
    for name, body in files.items():
        (target/name).write_bytes(body)
        manifest.append(hashlib.sha256(body).hexdigest()+'  '+name)
    (target/'SHA256SUMS').write_bytes(('\n'.join(manifest)+'\n').encode())


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('target',type=Path)
    bundle(p.parse_args().target)
