"""Run in Linux as root to verify actual uid1000 runtime readability."""
import hashlib,json,os,subprocess,sys,tempfile,unittest
from pathlib import Path
import boot_config

@unittest.skipUnless(os.name=='posix' and hasattr(os,'geteuid') and os.geteuid()==0,'Linux root fixture required')
class ConfigPermissions(unittest.TestCase):
    def reader(self,path):
        def identity():os.setgroups([]);os.setgid(1000);os.setuid(1000)
        return subprocess.run([sys.executable,'-c','from pathlib import Path;import sys;Path(sys.argv[1]).read_bytes()',str(path)],preexec_fn=identity,capture_output=True).returncode
    def test_actual_nonroot_reader_lock_restore_and_private_backup(self):
        for mode in (0o600,0o640):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as root:
                folder=Path(root);folder.chmod(0o755)
                path=folder/'eqemu_config.json';raw=b'{"server":{"world":{"name":"fixture"}}}\n'
                path.write_bytes(raw);os.chown(path,1000,1000);path.chmod(mode)
                self.assertEqual(self.reader(path),0)
                receipt=boot_config.apply('lock',path,hashlib.sha256(raw).hexdigest())
                self.assertEqual(receipt['metadata'],dict(uid=1000,gid=1000,mode=mode))
                self.assertEqual(self.reader(path),0)
                self.assertNotEqual(self.reader(folder/'.classic-balance-original-config'),0)
                boot_config.apply('verify',path,json.dumps(receipt))
                boot_config.apply('restore',path,json.dumps(receipt))
                self.assertEqual(path.read_bytes(),raw);self.assertEqual(boot_config.metadata(path),receipt['metadata'])
                self.assertEqual(self.reader(path),0)
                self.assertFalse((folder/'.classic-balance-original-config').exists())
    def test_original_root0600_failure_is_reproduced(self):
        with tempfile.TemporaryDirectory() as root:
            folder=Path(root);folder.chmod(0o755);path=folder/'eqemu_config.json'
            path.write_bytes(b'{}');path.chmod(0o600)
            self.assertNotEqual(self.reader(path),0)
    def test_metadata_drift_blocks_restore(self):
        with tempfile.TemporaryDirectory() as root:
            path=Path(root)/'eqemu_config.json';raw=b'{"server":{"world":{}}}'
            path.write_bytes(raw);os.chown(path,1000,1000);path.chmod(0o600)
            receipt=boot_config.apply('lock',path,hashlib.sha256(raw).hexdigest());path.chmod(0o644)
            with self.assertRaises(AssertionError):boot_config.apply('restore',path,json.dumps(receipt))

if __name__=='__main__':unittest.main()
