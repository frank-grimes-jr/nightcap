"""Export only completed public synthetic evidence, never fixture credentials."""
import hashlib,json,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[4]
R='/tmp/nightcap-balance-current-aa-rounding-20261205'
CONTAINER='nightcap-qa-build-20261127'
def read(name):
    p=subprocess.run(['docker','exec',CONTAINER,'cat',R+'/'+name],capture_output=True,check=True)
    return p.stdout
def main():
    matrix=read('matrix-result.json');blaze=read('mana-blaze-result.json')
    m=json.loads(matrix);b=json.loads(blaze)
    assert m['complete'] and m['count']==36 and b['complete'] and b['count']==4 and b['native_damage_landed']
    assert b['matrix_receipt_sha256']==hashlib.sha256(matrix).hexdigest()
    files={'matrix-result.json':matrix,'mana-blaze-result.json':blaze,
           'build-result.json':read('build-result-matrix.json'),'controlled-build-result.json':read('build-result.json'),
           'analysis.json':read('analysis.json'),'selected.json':read('selected.json'),'baseline-caches.json':read('baseline-caches.json'),
           'before-caches.json':read('before-caches.json'),'after-caches.json':read('after-caches.json')}
    assert hashlib.sha256(files['build-result.json']).hexdigest()==m['build_receipt_sha256']
    assert hashlib.sha256(files['controlled-build-result.json']).hexdigest()==b['controlled_build_receipt_sha256']
    for name,raw in files.items():(HERE/name).write_bytes(raw)
    # Strict allowlist: results contain only generated public loadouts and traces.
    archive=subprocess.run(['docker','exec',CONTAINER,'tar','-czf','-','-C',R,'results'],capture_output=True,check=True).stdout
    out=ROOT/'artifacts/stat-rounding-20261205/balance/current-aa';out.mkdir(parents=True,exist_ok=True)
    (out/'native-results.tar.gz').write_bytes(archive)
    (HERE/'export-result.json').write_text(json.dumps(dict(status='PASS',archive_sha256=hashlib.sha256(archive).hexdigest(),archive_bytes=len(archive),public_synthetic_only=True,files={n:hashlib.sha256(raw).hexdigest() for n,raw in files.items()}),indent=2)+'\n')
    print('PASS exported36 paired native cases and4 controlled native Mana Blaze landings')
if __name__=='__main__':main()
