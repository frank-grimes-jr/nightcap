"""Read-only retry status, with authenticated completion resolution when available."""
import base64,hashlib,json,shlex,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'docs/balance/classic-20261204/release'))
from control import SSH
import verify_prepare_retry_v7 as proof

def main():
    source=(HERE/'verify_prepare_retry_v7.py').read_bytes()
    code=f'''import base64,hashlib,json,subprocess
from pathlib import Path
ns={{}};exec(compile(base64.b64decode({base64.b64encode(source).decode()!r}),'verify_prepare_retry_v7.py','exec'),ns)
stage=Path('/mnt/archive/item-stat-rounding-20261205/release-production-v7');support=stage.parent/'prepare-v7-retry1'
assert hashlib.sha256((stage/'manifest.json').read_bytes()).hexdigest()==ns['PIN']
m=json.loads((stage/'manifest.json').read_bytes())
unit=subprocess.check_output(['systemctl','show',ns['UNIT'],'--property=LoadState,ActiveState,SubState,Result,ExecMainStatus'],text=True).splitlines()
r=dict(unit=unit,unit_name=ns['UNIT'],prepared=(stage/'prepared.json').exists(),rehearsal=(stage/'rehearsal.json').exists(),manifest_sha256=ns['PIN'],source_provenance=m['source_provenance'])
if (support/'terminal.json').exists():
 terminal=json.loads((support/'terminal.json').read_bytes())
 if terminal['status']=='PASS':
  paths=dict(manifest=stage/'manifest.json',image_built=stage/'image-built.json',original_request=stage/'prepare-request.json',failed_log=stage/'prepare.log',helper=support/'prepare_retry_v7_remote.py',request=support/'request.json',started=support/'started.json',terminal=support/'terminal.json',prepared=stage/'prepared.json')
  proof_files={{name:p.read_bytes() for name,p in paths.items()}}
  resolution=ns['verify'](proof_files)
  prepared=json.loads(paths['prepared'].read_bytes())
  r.update(result='PASS',rehearsal=prepared['rehearsal'],storage=prepared['storage'],retry_resolution=resolution,_proof_files={{name:base64.b64encode(data).decode() for name,data in proof_files.items()}})
 else:r.update(result='FAIL',terminal=terminal,log_tail=(support/'retry.log').read_text(errors='replace')[-2500:])
print(json.dumps(r))
'''
    p=subprocess.run([*SSH,'sudo -n python3 -c '+shlex.quote(code)],capture_output=True,text=True,timeout=120)
    if p.returncode:raise RuntimeError(p.stderr[-2500:])
    result=json.loads(p.stdout);result['retry_verifier_sha256']=hashlib.sha256(source).hexdigest()
    if result.get('result')=='PASS':
        files={name:base64.b64decode(value,validate=True) for name,value in result.pop('_proof_files').items()}
        assert proof.verify(files)==result['retry_resolution']
        names=dict(manifest='manifest.json',image_built='image-built.json',original_request='prepare-request.json',failed_log='prepare.log',helper='prepare_retry_v7_remote.py',request='request.json',started='started.json',terminal='terminal.json',prepared='prepared.json')
        dest=ROOT/'artifacts/stat-rounding-20261205/production-v7-prepare-retry-proof';dest.mkdir(exist_ok=True)
        for key,name in names.items():
            path=dest/name
            if path.exists():assert path.read_bytes()==files[key], 'Retained retry proof drift'
            else:
                with path.open('xb') as f:f.write(files[key])
        result['retry_proof_directory']='artifacts/stat-rounding-20261205/production-v7-prepare-retry-proof'
    (HERE/'production-paired-v7-prepare-status.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))

if __name__=='__main__':main()
