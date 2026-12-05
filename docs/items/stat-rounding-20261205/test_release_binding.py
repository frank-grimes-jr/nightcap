"""Prove stale LocalDev receipts cannot reach production transport."""
import importlib.util,json,hashlib,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('rounding_activation',HERE/'activate_production.py');op=importlib.util.module_from_spec(spec);spec.loader.exec_module(op)
class BindingTests(unittest.TestCase):
 def check_case(self,kind):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);here=root/'evidence';here.mkdir();art=root/'artifacts/stat-rounding-20261205'
   localdir=art/'release-local-v1';proddir=art/'release-production-v1';localdir.mkdir(parents=True);proddir.mkdir()
   m=dict(source='a'*40,files={'item_stat_rounding.py':'b'*64});raw=json.dumps(m).encode();(localdir/'manifest.json').write_bytes(raw);(proddir/'manifest.json').write_bytes(raw)
   receipt=dict(result='PASS',workers=12,admission_open=True,source=m['source'],manifest_sha256=hashlib.sha256(raw).hexdigest(),policy_sha256='b'*64)
   if kind=='source':receipt['source']='c'*40
   if kind=='manifest':receipt['manifest_sha256']='c'*64
   if kind=='policy':receipt['policy_sha256']='c'*64
   (here/'local-verified.json').write_text(json.dumps(receipt))
   with patch.object(op,'ROOT',root),patch.object(op,'HERE',here),patch.object(op.subprocess,'check_output',return_value='d'*40),patch.object(op.subprocess,'run'),patch.object(op,'remote',side_effect=RuntimeError('transport sentinel')) as remote:
    if kind=='valid':
     with self.assertRaisesRegex(RuntimeError,'transport sentinel'):op.start()
     remote.assert_called_once()
    else:
     with self.assertRaises(AssertionError):op.start()
     remote.assert_not_called()
 def test_wrong_source(self):self.check_case('source')
 def test_wrong_manifest(self):self.check_case('manifest')
 def test_wrong_policy(self):self.check_case('policy')
 def test_matching_release_reaches_transport_only(self):self.check_case('valid')
if __name__=='__main__':unittest.main()
