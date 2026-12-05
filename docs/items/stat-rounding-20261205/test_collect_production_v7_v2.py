"""Collector fault tests execute its generated remote program against temporary files."""
import contextlib,hashlib,io,json,subprocess,tempfile,types,unittest
from pathlib import Path
from unittest.mock import patch
import collect_production_v7_v2 as op

def sha(data):return hashlib.sha256(data).hexdigest()

class CollectorTests(unittest.TestCase):
    def exercise(self,fault=None):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);here=root/'docs/items/stat-rounding-20261205';(here/'ops').mkdir(parents=True)
            stage=root/'artifacts/stat-rounding-20261205/release-production-v7';stage.mkdir(parents=True)
            source=b'# reviewed read-only adapter\n';(here/'verify_rounded_production_v1.py').write_bytes(source)
            manifest=dict(source='a'*40,source_provenance={'baseline':'approved'},source_semantics=op.original.binding.SEMANTICS,
                          files={'runtime-contract-after.json':'d'*64},baseline={'binaries':{'world':'e'*64}},binaries={'zone':'f'*64})
            raw=json.dumps(manifest).encode();(stage/'manifest.json').write_bytes(raw);pin=sha(raw)
            prepared=dict(manifest=pin,image='candidate',rehearsal={'changed':216965})
            (stage/'prepared.json').write_text(json.dumps(prepared))
            deployed=dict(image='candidate',source=manifest['source'],definitions=216965)
            (stage/'deployed.json').write_text(json.dumps(deployed))
            resolution=dict(status='PASS',reviewed_source='b'*40);retry_source=b'# reviewed retry verifier\n'
            request=dict(retry_resolution=resolution,retry_verifier_sha256=sha(retry_source),main='c'*40)
            if fault=='proof':request['retry_resolution']={'status':'FAIL'}
            (stage/'activation-request.json').write_text(json.dumps(request))
            output=here/'ops/production-verified.json'
            if fault=='exists':output.write_bytes(b'original receipt')
            verification=dict(status='PASS',adapter_sha256=sha(source),workers=12,manifest_sha256=pin,
                              deployed_sha256=sha((stage/'deployed.json').read_bytes()),aa_catalog_preservation={'status':'PASS'})
            for name,value in [('status','FAIL'),('workers',11),('adapter_sha256','0'*64),('manifest_sha256','0'*64),('deployed_sha256','0'*64)]:
                if fault==name:verification[name]=value
            transport_calls=[]
            def output_command(command,**kwargs):
                if command[0]=='systemctl':return 'active' if fault=='running' else 'inactive'
                if command[1]=='rev-parse':return 'c'*40
                if command[1]=='show':return b'uncommitted' if fault=='uncommitted' else source
                raise AssertionError(command)
            def run(command,**kwargs):
                if command[0]=='git':
                    if fault=='ancestry':raise subprocess.CalledProcessError(1,command)
                    return types.SimpleNamespace(returncode=0)
                transport_calls.append(command)
                code=kwargs['input'].decode();compile(code,'generated-collector','exec')
                self.assertNotIn("'activate'",code);self.assertNotIn('systemd-run',code)
                stdout=io.StringIO()
                def verifier(*args,**kwargs):
                    self.assertEqual(args[0][0],'python3')
                    return types.SimpleNamespace(returncode=1 if fault=='remote_process' else 0,stdout=json.dumps(verification),stderr='controlled verifier failure')
                try:
                    with patch.object(subprocess,'run',side_effect=verifier),contextlib.redirect_stdout(stdout):exec(code,{})
                except (AssertionError,RuntimeError) as error:
                    return types.SimpleNamespace(returncode=1,stdout=b'',stderr=str(error).encode())
                return types.SimpleNamespace(returncode=0,stdout=stdout.getvalue().encode(),stderr=b'')
            with patch.object(op,'ROOT',root),patch.object(op,'HERE',here),patch.object(op.original,'STAGE',str(stage)),\
                 patch.object(op.original.binding,'package',return_value=(manifest,{},{})),patch.object(op.original.binding,'sources',return_value='c'*40),\
                 patch.object(op.original,'local_retry',return_value=(resolution,retry_source)),\
                 patch.object(op.original,'retry_auth_code',return_value='retry_resolution='+repr(resolution)+'\n'),\
                 patch.object(subprocess,'check_output',side_effect=output_command),patch.object(subprocess,'run',side_effect=run),contextlib.redirect_stdout(io.StringIO()):
                if fault:
                    with self.assertRaises((AssertionError,RuntimeError,subprocess.CalledProcessError)):op.collect()
                else:op.collect()
            if fault=='exists':self.assertEqual(output.read_bytes(),b'original receipt')
            elif fault:self.assertFalse(output.exists(),'Failed verification must not produce a success receipt')
            else:
                result=json.loads(output.read_bytes());self.assertEqual(result['result'],'PASS')
                self.assertEqual(result['independent_verification'],verification)
                self.assertEqual(result['retry_resolution'],resolution)
            if fault in ('exists','uncommitted'):self.assertEqual(transport_calls,[])

    def test_success_records_exact_independent_proof(self):self.exercise()
    def test_existing_receipt_never_overwritten(self):self.exercise('exists')
    def test_uncommitted_adapter_blocked_before_transport(self):self.exercise('uncommitted')
    def test_remote_process_failure_writes_no_receipt(self):self.exercise('remote_process')
    def test_ancestry_failure_writes_no_receipt(self):self.exercise('ancestry')
    def test_remote_guard_failures_write_no_receipt(self):
        for fault in ['proof','running','status','workers','adapter_sha256','manifest_sha256','deployed_sha256']:
            with self.subTest(fault=fault):self.exercise(fault)

if __name__=='__main__':unittest.main()
