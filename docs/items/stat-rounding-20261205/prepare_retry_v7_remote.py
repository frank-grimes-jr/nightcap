"""One-shot fresh preparation using the already authenticated candidate image.

Original immutable package and failed receipts stay intact. No activation.
"""
import hashlib,json,os,subprocess,sys,time
from pathlib import Path
STAGE=Path('/mnt/archive/item-stat-rounding-20261205/release-production-v7')
SUPPORT=Path(__file__).resolve().parent
PIN='8fc3ca8c6cdd9959ec25354d7a6e0a04b6f607e9ae14008b554912baead16b29'
BUILT='0c8d2d6d7a8e66655d2ca1da87fd89a7a68aff65ba346a5a8f7aba2b2def443f'
REQUEST='a6af52e33a6fe5c76afae8b2e912b8cadb1dfdd1c2efa479de78a232053cb9c7'
CANDIDATE='sha256:cecb1364044201d147304b199f4c853057ebd218f3eaf8f5971a8cef751fb12d'

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def authenticated_manifest():
    assert sha(STAGE/'manifest.json')==PIN
    manifest=json.loads((STAGE/'manifest.json').read_bytes())
    for name,pin in manifest['files'].items():
        path=STAGE/name
        assert Path(name).name==name and path.is_file() and not path.is_symlink() and sha(path)==pin,name
    return manifest

def retry_state(request):
    manifest=authenticated_manifest()
    assert sha(STAGE/'image-built.json')==BUILT and sha(STAGE/'prepare-request.json')==REQUEST
    assert sha(STAGE/'prepare.log')==request['failed_log_sha256']
    assert (STAGE/'prepare.log').read_text().endswith('AssertionError: Insufficient measured database/archive headroom\n')
    assert not any((STAGE/n).exists() for n in ['prepared.json','rehearsal.json','activation-started.json','activation-request.json'])
    assert not (Path(manifest['archive'])/('rehearsal-'+STAGE.name)).exists()
    return manifest

def prepare_locked(rt,policy,manifest,core,request):
    with rt.locks():
        assert retry_state(request)==manifest
        return core.prepare(rt,policy,manifest)

def authenticate_image(rt,command):
    assert rt.candidate is None and rt.state()['Image']==rt.m['baseline']['image']
    rt.storage()
    proof=json.loads((STAGE/'image-built.json').read_bytes())
    expected=dict(rt.m['baseline']['binaries'],**rt.m['binaries'])
    assert proof==dict(image=CANDIDATE,binaries=expected)
    assert json.loads(command('docker','image','inspect',CANDIDATE))[0]['Id']==CANDIDATE
    for name,pin in expected.items():
        assert command('docker','run','--rm','--network','none','--entrypoint','sha256sum',CANDIDATE,'/opt/nightcap/bin/'+name).split()[0].decode()==pin
    old=json.loads(command('docker','image','inspect',rt.m['baseline']['image']))[0]['RootFS']['Layers']
    new=json.loads(command('docker','image','inspect',CANDIDATE))[0]['RootFS']['Layers']
    assert new[:-1]==old and len(new)==len(old)+1
    assert b'not found' not in command('docker','run','--rm','--network','none','--entrypoint','ldd',CANDIDATE,'/opt/nightcap/bin/zone')
    command('docker','run','--rm','--network','none','--entrypoint','python3',CANDIDATE,'-c','import sys;sys.path.insert(0,"/opt/nightcap");import start;start.validate_native()')
    rt.storage();rt.candidate=CANDIDATE
    return CANDIDATE

def main():
    if not __debug__:raise RuntimeError('Assertions required')
    request=json.loads((SUPPORT/'request.json').read_bytes())
    assert request['helper_sha256']==sha(__file__) and request['manifest_sha256']==PIN
    checked=retry_state(request)  # Authenticate all package bytes before importing executable modules.
    assert not (SUPPORT/'started.json').exists() and not (SUPPORT/'terminal.json').exists()
    sys.path.insert(0,str(STAGE))
    import release_core as core
    from aa_preserving_runtime import Runtime
    from content import Policy
    m=core.manifest();assert m==checked
    assert not (Path(m['archive'])/('rehearsal-'+STAGE.name)).exists()
    class ReuseRuntime(Runtime):
        def image(self):
            return authenticate_image(self,lambda *args:subprocess.check_output(args,cwd=self.root,stderr=subprocess.STDOUT,timeout=180))
    def save_support(name,data):
        with (SUPPORT/name).open('x') as f:json.dump(data,f,indent=2);f.flush();os.fsync(f.fileno())
    save_support('started.json',dict(manifest=PIN,image_built=BUILT,original_request=REQUEST,request_sha256=sha(SUPPORT/'request.json'),helper_sha256=sha(__file__)))
    try:
        rt=ReuseRuntime(STAGE,m,core.save)
        # The unmodified core performs fresh snapshot/content/outside-row checks,
        # full isolated forward/replay/rollback/forward rehearsal, and final checks.
        result=prepare_locked(rt,Policy(STAGE/'preimages.json.gz'),m,core,request)
        save_support('terminal.json',dict(status='PASS',prepared_sha256=sha(STAGE/'prepared.json'),manifest=PIN,image=result['image']))
    except BaseException as error:
        save_support('terminal.json',dict(status='FAIL',error_type=type(error).__name__,manifest=PIN))
        raise

if __name__=='__main__':main()
