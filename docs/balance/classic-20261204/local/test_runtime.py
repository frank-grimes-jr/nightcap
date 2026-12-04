"""Local operation locks and temporary locked-start config round trips."""
import contextlib,io,json,os,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
HERE=Path(__file__).parent
sys.path.insert(0,str(HERE));sys.path.insert(0,str(HERE.parent/'release'))
import runtime as rt
class Adapter(unittest.TestCase):
    def setUp(self):
        self.folder=Path(self.enterContext(tempfile.TemporaryDirectory()));self.config=self.folder/'eqemu_config.json'
        self.original=b'{"server":{"world":{"shortname":"test"},"database":{"password":"fixture-only"}}}\n';self.config.write_bytes(self.original)
    def test_lock_delegates_to_packaged_helper(self):
        receipt={'before':'before','locked':'locked','metadata':{'uid':1000,'gid':1000,'mode':384}}
        with patch.object(rt,'STAGE',HERE,create=True),patch.object(rt,'volume_command',return_value=json.dumps(receipt).encode()) as call:
            self.assertEqual(rt.lock_boot('pin'),receipt)
            self.assertEqual(call.call_args.args[1],('lock','pin'))
    def test_restore_requires_explicit_root_and_closed_world(self):
        with patch.object(rt,'STAGE',HERE,create=True),patch.object(rt,'world',lambda method:True if method=='IsLocked' else 0),patch.object(rt,'compose') as call:
            rt.restore_boot({'before':'pin'})
            self.assertEqual(call.call_args.args[:5],('exec','-T','--user','0',rt.SERVICE))
            self.assertEqual(call.call_args.args[-2],'restore')
    def test_restore_refuses_occupied_world(self):
        with patch.object(rt,'world',return_value=1),patch.object(rt,'compose') as call:
            with self.assertRaises(AssertionError):rt.restore_boot({})
            call.assert_not_called()
    @unittest.skipUnless(os.name=='nt','Windows byte-range locks')
    def test_operations_exclude_concurrent_lock_holder(self):
        with patch.object(rt,'ROOT',self.folder),patch.object(rt,'check_locks',lambda:None):
            with rt.locks():
                with self.assertRaises(OSError):
                    with rt.locks():pass
    def test_gm_write_lock_blocks(self):
        with patch.object(rt,'ROOT',self.folder),patch.object(rt,'sql',lambda q:'0'):
            with self.assertRaises(AssertionError):rt.check_locks()
if __name__=='__main__':unittest.main()
