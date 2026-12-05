"""Independent read-only gate: run preflight, post-closed and post-open.

This command does not grant admission, select images, or invoke release actions.
The caller must bind the exact package manifest digest to its deployment receipt.
"""
import argparse
import hashlib
import json
from pathlib import Path
import aa_catalog


def authenticate(stage, expected_manifest):
    raw = (stage / 'manifest.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest() == expected_manifest, 'Unexpected reviewed manifest'
    manifest = json.loads(raw)
    assert manifest['environment'] == 'production'
    for name, pin in manifest['files'].items():
        assert Path(name).name == name
        assert (stage/name).is_file() and not (stage/name).is_symlink()
        assert hashlib.sha256((stage/name).read_bytes()).hexdigest() == pin, name
    proof = json.loads((stage/'aa-catalog.json').read_bytes())
    assert proof['baseline_sha256'] == manifest['files']['baseline-capture.json']
    assert proof['preimages_sha256'] == manifest['files']['preimages.json.gz']
    import aa_baseline
    assert proof['provenance'] == aa_baseline.provenance(manifest['source_provenance']['capture_source'])
    assert manifest['source_provenance'] == dict(aa_baseline.provenance(manifest['source_provenance']['packaging_source']),
                                                capture_source=manifest['source_provenance']['capture_source'])
    return manifest, proof


def check(stage, expected_manifest):
    manifest, proof = authenticate(stage, expected_manifest)
    from paired_runtime import Runtime
    runtime = Runtime(stage, manifest, lambda *_: (_ for _ in ()).throw(AssertionError('Read-only gate attempted receipt mutation')))
    value = aa_catalog.verify(runtime.sql, proof['tables'])
    return dict(status='PASS', manifest_sha256=expected_manifest, tables=value)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--manifest-sha256',required=True)
    args = parser.parse_args()
    print(json.dumps(check(Path(__file__).resolve().parent,args.manifest_sha256)))
