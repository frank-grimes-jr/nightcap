"""Offline AA-baseline paired package; original bundled operator code is retained."""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE / 'ops'))
import paired_package
import aa_baseline as pins
from capture_production_aa import sources


def final_smoke(destination):
    code = """import sys,subprocess
sys.dont_write_bytecode=True
sys.path.insert(0,sys.argv[1])
def forbidden(*a,**k):raise AssertionError('Final AA package smoke attempted runtime IO')
subprocess.check_output=subprocess.run=subprocess.Popen=subprocess.call=subprocess.check_call=forbidden
subprocess.getoutput=subprocess.getstatusoutput=forbidden
import release,release_core,aa_preserving_runtime,aa_catalog_check,native_world_probe
print('PASS final AA packaged imports; external process transport disabled')
"""
    subprocess.run([sys.executable,'-I','-c',code,str(destination.resolve())],
                   check=True,cwd=destination)


def package(args):
    sources(args.packaging_source)  # Committed wrapper and unchanged e49 operators.
    for name in ('tools/item_stat_rounding.py', 'tools/rounded_item_migration.py', 'tools/item_stat_contracts.py',
                 'tools/dungeon_refresh_contract.py', 'tools/last_lantern_content.py',
                 'server-mods/code/common/dungeon_contract.h', 'server-mods/code/common/last_lantern_catalog.h',
                 'docs/dungeons/runtime-contract.json'):
        committed = subprocess.check_output(['git','show',pins.DELTA_SOURCE + ':' + name], cwd=ROOT)
        assert committed.decode().replace('\r\n','\n') == (ROOT / name).read_text(encoding='utf8'), name
    for name in ('package_production_aa.py', 'aa_catalog_check.py', 'aa_preserving_runtime.py', 'release_aa.py', 'native_world_probe.py'):
        path = HERE / name
        committed = subprocess.check_output(['git','show',args.packaging_source + ':' + path.relative_to(ROOT).as_posix()], cwd=ROOT)
        assert committed.decode().replace('\r\n','\n') == path.read_text(encoding='utf8'), name
    captured = json.loads(args.capture.read_bytes())
    assert captured['environment'] == 'production'
    pins.validate(captured['baseline'])
    aa = json.loads(args.aa_catalog.read_bytes())
    assert aa['baseline_sha256'] == hashlib.sha256(args.capture.read_bytes()).hexdigest()
    assert aa['preimages_sha256'] == hashlib.sha256(args.preimages.read_bytes()).hexdigest()
    capture_source = aa['provenance']['packaging_source']
    assert aa['provenance'] == pins.provenance(capture_source)
    subprocess.run(['git','merge-base','--is-ancestor',capture_source,args.packaging_source],cwd=ROOT,check=True)
    for name in ('aa_catalog.py','aa_baseline.py','capture_aa.py','capture_production_aa.py'):
        rel = (HERE/name).relative_to(ROOT).as_posix()
        observed = subprocess.check_output(['git','show',capture_source + ':' + rel],cwd=ROOT)
        assert observed.decode().replace('\r\n','\n') == (HERE/name).read_text(encoding='utf8'), name
    from aa_catalog import TABLES
    assert set(aa['tables']) == set(TABLES)
    paired_package.base.PINS['production'] = (pins.IMAGE, pins.BINARIES['zone'])
    result = paired_package.package(args.destination,args.capture,args.preimages,args.forward,args.rollback,
        args.layout,args.layout_proof,args.before_contract,args.after_contract,args.lantern_before,args.lantern_after,
        args.zone,args.validator,args.build,pins.DELTA_SOURCE,args.archive,args.image_ref)
    manifest_path = args.destination / 'manifest.json'
    manifest = json.loads(manifest_path.read_bytes())
    manifest['source_provenance'] = pins.provenance(args.packaging_source)
    manifest['source_provenance']['capture_source'] = capture_source
    manifest['source_semantics'] = 'source identifies reviewed rounding delta; baseline_source identifies retained AA native base'
    additions = {'aa-catalog.json':args.aa_catalog.read_bytes()}
    additions.update({name:(HERE/name).read_bytes() for name in ('aa_catalog.py','aa_baseline.py','aa_catalog_check.py','aa_preserving_runtime.py','native_world_probe.py')})
    original_core = (args.destination/'release.py').read_bytes()
    assert original_core == (HERE/'ops/paired_release.py').read_bytes()
    additions['release_core.py'] = original_core
    for name, raw in additions.items():
        with (args.destination/name).open('xb') as stream: stream.write(raw)
        manifest['files'][name] = hashlib.sha256(raw).hexdigest()
    wrapper = (HERE/'release_aa.py').read_bytes()
    (args.destination/'release.py').write_bytes(wrapper)
    manifest['files']['release.py'] = hashlib.sha256(wrapper).hexdigest()
    manifest['packaging_wrapper_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    # This fresh offline package has no prepared receipt or runtime history.
    manifest_path.write_text(json.dumps(manifest,indent=2)+'\n', encoding='utf8')
    final_smoke(args.destination)
    result['manifest_sha256'] = hashlib.sha256(manifest_path.read_bytes()).hexdigest()
    result['source_provenance'] = manifest['source_provenance']
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for name in ('destination','capture','preimages','forward','rollback','layout','layout-proof','before-contract',
                 'after-contract','lantern-before','lantern-after','zone','validator','build','aa-catalog'):
        parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--packaging-source',required=True)
    parser.add_argument('--archive',required=True)
    parser.add_argument('--image-ref',required=True)
    print(json.dumps(package(parser.parse_args())))
