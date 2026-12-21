"""Run offline with python -B -m unittest test_library."""
from datetime import datetime, timezone, timedelta
from pathlib import Path
import gzip
import json
import tempfile
import unittest
from unittest.mock import patch

import library_bundle
import library_capture
import library_index
import library_refresh
import library_seed


class LibraryTests(unittest.TestCase):
    def test_allowlist(self):
        sql = library_capture.statements('default')
        self.assertIn('WITH CONSISTENT SNAPSHOT, READ ONLY', sql)
        self.assertTrue(sql.endswith('ROLLBACK;'))
        for name in ['character_', 'account', 'password', 'bucket_name', 'SELECT *', 'UPDATE ', 'DELETE ', 'INSERT ']:
            self.assertNotIn(name, sql)
        with self.assertRaises(ValueError):
            library_capture.statements("name'")

    def test_private_package(self):
        with tempfile.TemporaryDirectory() as folder:
            target=Path(folder)/'reader'
            library_bundle.bundle(target)
            names=set(library_bundle.SCRIPTS+library_bundle.CONFIG)|{'seed.json','SHA256SUMS'}
            self.assertEqual({p.name for p in target.iterdir()},names)
            self.assertEqual(json.loads((target/'seed.json').read_bytes()),library_seed.seed())
            with self.assertRaises(FileExistsError):
                library_bundle.bundle(target)
            with self.assertRaises(ValueError):
                library_bundle.bundle(Path(folder)/'public'/'reader')

    def test_timer_cadence(self):
        from configparser import ConfigParser
        timer = ConfigParser()
        timer.read(Path(__file__).parent/'nightcap-wiki-library.timer')
        settings = timer['Timer']
        self.assertEqual(settings['Unit'], 'nightcap-wiki-library.service')
        self.assertEqual(settings['AccuracySec'], '1s')
        self.assertTrue(settings.getboolean('Persistent'))
        self.assertEqual(set(settings), {'oncalendar','accuracysec','persistent','unit'})
        self.assertEqual(settings['OnCalendar'], '*-*-* *:05,20,35,50:00 UTC')

    def test_public_route(self):
        conf=(Path(__file__).parent/'library-nginx.conf').read_text()
        self.assertEqual(conf.count('location '),1)
        self.assertIn('location = /library-data/index.json {',conf)
        self.assertIn('limit_except GET { deny all; }',conf)
        self.assertIn('alias /srv/public/wiki-library/index.json;',conf)
        for header in ['X-Content-Type-Options nosniff','X-Frame-Options DENY','Referrer-Policy no-referrer',
                       'Strict-Transport-Security', 'Content-Security-Policy','Cache-Control "no-cache, must-revalidate, no-transform"']:
            self.assertIn('add_header '+header,conf)

    def test_authority(self):
        seed = library_seed.seed()
        self.assertEqual(seed['cultural']['27826'], 623414)
        self.assertEqual(seed['levels']['44381'], [[17,1]])
        self.assertIn([2,1],seed['levels']['11'])
        self.assertEqual(len(seed['deities']),15)

    def test_projection(self):
        seed = dict(schema=1, cultural={}, levels={'6':[[11,47],[5,61]]},deities={})
        raw = dict(era=1, flags=[], zones=[dict(short_name='a',long_name='Town',min_status=0,expansion=0)],
                   spawns=[dict(id=1,zone='a',version=0,spawngroupID=9),dict(id=2,zone='a',version=0,spawngroupID=10)],
                   disabled_spawns=[dict(spawn2_id=2,disabled=1)],
                   spawn_entries=[dict(spawngroupID=9,npcID=i,chance=1) for i in (1,2,3)]+[dict(spawngroupID=10,npcID=4,chance=1)],
                   npcs=[dict(id=i,name=n,merchant_id=8,level=10,maxlevel=0,untargetable=i==2,private='SECRET')
                         for i,n in enumerate(['Seller','Hidden','Trigger','Disabled'],1)],
                   merchants=[dict(merchantid=8,item=i,level_required=1,probability=1) for i in (1,3)],
                   spells=[dict(id=6,name='One',classes1=1,cast_time=500,recast_time=1,mana=5,range=20),dict(id=7,name='No')],
                   recipes=[dict(id=i,quest=0,tradeskill=63,name='Recipe',trivial=20,must_learn=0,skillneeded=0,
                                 min_expansion=2 if i==2 else 0) for i in (1,2,3)],
                   parts=[dict(recipe_id=r,item_id=j,componentcount=n,successcount=1-n,iscontainer=0)
                          for r in (1,2,3) for j,n in [(1,1),(3 if r==3 else 2,0)]],
                   items=[dict(id=i,name='Book',minstatus=int(i==3),scrolleffect=6,**{f'augslot{n}visible':0 for n in range(1,7)})
                          for i in (1,2,3)], captured_at='2026-12-21T12:00:00Z')
        doc=library_index.project(raw,dict(era=1,max_level=60,schema=1,items=[],captured_at=raw['captured_at']),seed)
        self.assertEqual([x['id'] for x in doc['npc']],[1])
        self.assertEqual([x['id'] for x in doc['recipe']],[1])
        self.assertEqual([x['id'] for x in doc['item']],[1,2])
        self.assertEqual(doc['item'][0]['vendors'],[1])
        self.assertEqual(doc['spell'][0]['levels'],[[11,47]])
        self.assertEqual(len(doc['spell']),1)
        self.assertNotIn('SECRET',json.dumps(doc))

    def test_preserve_last_good(self):
        at=datetime.now(timezone.utc)
        doc={kind:[dict(id=i+1,name='Row') for i in range(n)]
             for kind,n in zip(library_index.KINDS,[5000,1000,1000,500])}
        doc.update(captured=at.isoformat(),lootCaptured=at.isoformat(),schema=1,era=0)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            library_refresh.publish(root,doc)
            original=(root/'index.json.gz').read_bytes()
            later=doc|{'captured':(at+timedelta(minutes=15)).isoformat()}
            for bad in [doc,later|{'npc':[]},later|{'item':doc['item']*2},
                        later|{'lootCaptured':(at-timedelta(hours=3)).isoformat()}]:
                with self.assertRaises(ValueError):
                    library_refresh.publish(root,bad)
            with patch('library_refresh.os.replace',side_effect=OSError):
                with self.assertRaises(OSError):
                    library_refresh.publish(root,later)
            self.assertEqual(list(root.iterdir()),[root/'index.json.gz'])
            self.assertEqual((root/'index.json.gz').read_bytes(), original)
            library_refresh.publish(root,later)
            self.assertEqual(json.loads(gzip.decompress((root/'index.json.gz').read_bytes())),later)


if __name__ == '__main__':
    unittest.main()
