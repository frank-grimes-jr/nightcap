"""Reject mismatched validated source, contracts, headers and native package."""
import importlib.util,json,hashlib,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('paired_activation',HERE/'activate_production_v5.py');op=importlib.util.module_from_spec(spec);spec.loader.exec_module(op)

class BindingTests(unittest.TestCase):
 def check_case(self,kind):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);here=root/'evidence';here.mkdir();art=root/'artifacts/stat-rounding-20261205'
   localdir=art/'release-local-v3';proddir=art/'release-production-v5';localdir.mkdir(parents=True);proddir.mkdir()
   m=dict(kind='item-zone-pair',source='a'*40,files={'item_stat_rounding.py':'b'*64,'runtime-contract-after.json':'c'*64,'zone':'d'*64})
   raw=json.dumps(m).encode();(localdir/'manifest.json').write_bytes(raw);(proddir/'manifest.json').write_bytes(raw)
   headers={'dungeon_contract.h':'e'*64,'last_lantern_catalog.h':'f'*64}
   (proddir/'candidate-build.json').write_text(json.dumps(dict(status='PASS',headers=headers)))
   receipt=dict(result='PASS',workers=12,admission_open=True,source=m['source'],manifest_sha256=hashlib.sha256(raw).hexdigest(),policy_sha256='b'*64,contract_sha256='c'*64,zone_sha256='d'*64,headers=headers)
   if kind!='valid':receipt[kind]={'unexpected':'x'} if kind=='headers' else '9'*64
   (here/'local-verified.json').write_text(json.dumps(receipt))
   with patch.object(op,'ROOT',root),patch.object(op,'HERE',here),patch.object(op.subprocess,'check_output',return_value='a'*40),patch.object(op.subprocess,'run'),patch.object(op,'remote',side_effect=RuntimeError('transport sentinel')) as remote:
    if kind=='valid':
     with self.assertRaisesRegex(RuntimeError,'transport sentinel'):op.start()
     remote.assert_called_once()
     code=remote.call_args.args[0]
     self.assertIn('from paired_runtime import Runtime',code)
     self.assertIn(hashlib.sha256(raw).hexdigest(),code)
    else:
     with self.assertRaises(AssertionError):op.start()
     remote.assert_not_called()
 def test_source(self):self.check_case('source')
 def test_manifest(self):self.check_case('manifest_sha256')
 def test_policy(self):self.check_case('policy_sha256')
 def test_contract(self):self.check_case('contract_sha256')
 def test_zone(self):self.check_case('zone_sha256')
 def test_headers(self):self.check_case('headers')
 def test_valid(self):self.check_case('valid')

if __name__=='__main__':unittest.main()


