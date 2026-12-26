import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from test_production import accounts, configure, start


class SingleWorld(unittest.TestCase):
    def test_registration_is_additive(self):
        sql=accounts.sql_for('single-world','nightcap-single','fixture')
        self.assertIn("'Nightcap - Single Class','NightcapSingle',''",sql)
        self.assertIn("short_name='NightcapSingle'",sql)
        self.assertIn('WHERE @created=1',sql)
        self.assertNotIn('login_accounts',sql)
        self.assertNotIn('UPDATE ',sql)
        with self.assertRaises(ValueError):
            accounts.sql_for('single-world','nightcap-world','fixture')

    def test_independent_world_single_authority(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            base=root/'base'
            base.write_text(json.dumps({'server':{'world':{'loginserver2':{}},'qsdatabase':{}}}))
            with patch.object(configure,'os',wraps=os) as mock:
                mock.name='posix'
                configure.configure(base,root/'first')
                configure.configure(base,root/'second',True)
            self.assertFalse((root/'second/login.json').exists())
            cfg=root/'second/eqemu_config.json'
            s=json.loads(cfg.read_text())['server']
            first=json.loads((root/'first/eqemu_config.json').read_text())['server']
            self.assertNotEqual(first['database']['password'],s['database']['password'])
            self.assertNotEqual(first['world']['key'],s['world']['key'])
            self.assertEqual(first['world']['longname'],'Nightcap')
            self.assertEqual(s['world']['longname'],'Nightcap - Single Class')
            self.assertNotIn('loginserver2',s['world'])
            prev=os.getcwd()
            try:
                os.chdir(root/'second')
                with patch.dict(os.environ,{'NIGHTCAP_WORLD':'NightcapSingle'}):
                    start.validate()
                    for key in ('database','content_database','qsdatabase'):
                        s[key]['host']='db'
                        cfg.write_text(json.dumps({'server':s}))
                        with self.assertRaises(ValueError):
                            start.validate()
                        s[key]['host']='db-single'
                    s['world']['loginserver']['host']='127.0.0.1'
                    cfg.write_text(json.dumps({'server':s}))
                    with self.assertRaises(ValueError):
                        start.validate()
            finally:
                os.chdir(prev)
