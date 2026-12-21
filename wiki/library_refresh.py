"""Atomic, compressed game library. Run from the private service directory."""
from pathlib import Path
import argparse
import gzip
import json
import os
import tempfile

from library_capture import read
from library_index import KINDS, project, validate
from loot_refresh import PUBLIC_ROOT, locked, encoded, read_payload

ROOT = PUBLIC_ROOT.parent/'wiki-library'


def publish(root, doc):
    """The whole library is one gzip stream. No client can mix revisions."""
    if root.is_symlink():
        raise ValueError('Unsafe output directory')
    root.mkdir(exist_ok=True, parents=True)
    dest = root/'index.json.gz'
    if dest.is_symlink():
        raise ValueError('Unsafe index')
    previous = json.loads(gzip.decompress(dest.read_bytes())) if dest.exists() else None
    validate(doc, previous)
    body = encoded(doc)
    if len(body) > 48 * 1024 * 1024:
        raise ValueError('Review catalog size before expanding')
    payload = gzip.compress(body, compresslevel=5, mtime=0)
    handle, name = tempfile.mkstemp(dir=root, prefix='.building-')
    try:
        with os.fdopen(handle, 'wb') as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        if gzip.decompress(Path(name).read_bytes()) != body:
            raise IOError('Staging readback failed')
        os.chmod(name, 0o644)
        os.replace(name, dest)
    finally:
        Path(name).unlink(missing_ok=True)
    return len(payload)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed', type=Path, default=Path('seed.json'))
    parser.add_argument('--capture', type=Path, help='Private test bundle containing raw and loot')
    parser.add_argument('--preview', type=Path, help='Local uncompressed preview, requires --capture')
    args = parser.parse_args()
    seed = json.loads(args.seed.read_bytes())
    if args.capture or args.preview:
        if not (args.preview and args.capture):
            parser.error('Use --capture and --preview together')
        bundle = json.loads(gzip.decompress(args.capture.read_bytes()))
        doc = project(bundle['raw'], bundle['loot'], seed)
        validate(doc)
        target = args.preview/'library-data'
        target.mkdir(parents=True, exist_ok=True)
        payload = encoded(doc)
        (target/'index.json').write_bytes(payload)
        size = len(payload)
    else:
        with locked(ROOT/'.refresh.lock'):
            loot = json.loads(read_payload(PUBLIC_ROOT/'current/index.json'))
            raw = read()
            doc = project(raw, loot, seed)
            del raw, loot
            size = publish(ROOT, doc)
    print(json.dumps(dict(captured=doc['captured'], bytes=size, **{k:len(doc[k]) for k in KINDS})))


if __name__ == '__main__':
    main()
