"""Offline support staging by default; --capture explicitly runs public capture."""
import argparse
import base64
import hashlib
import json
import subprocess
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE / 'ops'))
import package
import aa_baseline

NAMES = ('aa_catalog.py', 'aa_baseline.py', 'capture_aa.py')
REMOTE = '/mnt/archive/item-stat-rounding-20261205/capture-support-v3'


def sources(source):
    assert subprocess.check_output(['git', 'rev-parse', source], cwd=ROOT).decode().strip() == source
    # Original bundled operators remain exactly the reviewed delta implementation.
    for path in sorted((HERE / 'ops').glob('*.py')):
        rel = path.relative_to(ROOT).as_posix()
        raw = subprocess.check_output(['git', 'show', aa_baseline.DELTA_SOURCE + ':' + rel], cwd=ROOT)
        assert raw.decode().replace('\r\n', '\n') == path.read_text(encoding='utf8'), rel
    for name in NAMES + ('capture_production_aa.py',):
        path = HERE / name
        committed = subprocess.check_output(['git', 'show', source + ':' + path.relative_to(ROOT).as_posix()], cwd=ROOT)
        assert committed.decode().replace('\r\n', '\n') == path.read_text(encoding='utf8'), name
    files = package.payloads()
    files.update({name: (HERE / name).read_bytes() for name in NAMES})
    return files


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--packaging-source', required=True)
    parser.add_argument('--capture', action='store_true')
    args = parser.parse_args()
    files = sources(args.packaging_source)
    art = ROOT / 'artifacts/stat-rounding-20261205'
    support = art / 'capture-support-v3'
    if not support.exists():
        package.write_files(support, files)
    assert {p.name:p.read_bytes() for p in support.iterdir() if p.is_file()} == files
    package.smoke(support)
    pins = {n:hashlib.sha256(raw).hexdigest() for n,raw in files.items()}
    if not args.capture:
        print(json.dumps(dict(status='OFFLINE PASS', files=pins, provenance=aa_baseline.provenance(args.packaging_source))))
        return
    outputs = {'baseline.json':'production-baseline-v3.json', 'preimages.json.gz':'production-preimages-v3.json.gz',
               'aa-catalog.json':'production-aa-catalog-v3.json'}
    assert not any((art / name).exists() for name in outputs.values())
    sys.path.insert(0, str(ROOT / 'docs/balance/classic-20261204/release'))
    from activate_job import remote
    encoded = {n:base64.b64encode(raw).decode() for n,raw in files.items()}
    code = f'''import base64,hashlib,json,os,subprocess
from pathlib import Path
root=Path('/mnt/archive');assert root.is_mount()
stage=Path({REMOTE!r});assert stage.resolve().is_relative_to(root.resolve()) and not stage.exists()
os.umask(0o077);stage.mkdir(parents=True)
for name,raw in {encoded!r}.items():
 assert Path(name).name==name
 value=base64.b64decode(raw);assert hashlib.sha256(value).hexdigest()=={pins!r}[name]
 with (stage/name).open('xb') as stream:stream.write(value)
p=subprocess.run(['python3',str(stage/'capture_aa.py'),'--packaging-source',{args.packaging_source!r}],capture_output=True,text=True,timeout=900)
if p.returncode:raise RuntimeError(p.stderr[-2500:])
print(json.dumps(dict(outputs={{n:base64.b64encode((stage/n).read_bytes()).decode() for n in {list(outputs)!r}}},summary=json.loads(p.stdout))))
'''
    result = remote(code)
    for name, destination in outputs.items():
        with (art / destination).open('xb') as stream:
            stream.write(base64.b64decode(result['outputs'][name]))
    print(json.dumps(result['summary']))


if __name__ == '__main__':
    main()
