"""Run offline with python -B -m unittest test_library."""
from datetime import datetime, timezone, timedelta
from pathlib import Path
import gzip
import json
import tempfile
import unittest
from unittest.mock import patch

import craft_sources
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
        self.assertEqual(len(seed['rewards']),500)
        self.assertTrue({963200,186400,940024} <= set(seed['rewards']))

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
        # The regular world advanced to Velious. Both inputs must agree
        # before the first expansion-2 recipe can be advertised.
        velious = dict(raw, era=2)
        loot = dict(era=2, max_level=60, schema=1, items=[], captured_at=raw['captured_at'])
        current = library_index.project(velious, loot, seed)
        self.assertEqual([v['id'] for v in current['recipe']], [1, 2])
        self.assertEqual(current['npc'], doc['npc'])
        self.assertEqual(current['item'], doc['item'])
        self.assertNotIn('SECRET', json.dumps(current))
        for game_era, loot_era in [(2, 1), (1, 2), (3, 3)]:
            with self.assertRaisesRegex(ValueError, 'Review expansion'):
                library_index.project(dict(raw, era=game_era), dict(loot, era=loot_era), seed)
        seed['rewards']=[77]
        raw['fits']=[dict(id=k,augtype=64,augrestrict=0,slots=4,classes=7,reqlevel=45) for k in (77,88)]
        def project():
            return library_index.project(raw,dict(era=1,max_level=60,schema=1,items=[],captured_at=raw['captured_at']),seed)
        self.assertEqual(project()['rewardFits'],{'77':[64,4,7]})
        raw['fits'][0].update(slots=128,reqlevel=61)
        self.assertEqual(project()['rewardFits'],{'77':[0,128,7]})
        raw['fits'].pop(0)
        with self.assertRaisesRegex(ValueError,'Missing reviewed reward'):
            project()

    def test_material_links(self):
        def allowed(r,sql=True):
            return not r.get('locked')
        raw = dict(forage=[dict(zoneid=1,Itemid=5),dict(zoneid=2,Itemid=5)],
                   fishing=[dict(zoneid=0,Itemid=5)],ground=[dict(zoneid=1,item=5,locked=True)])
        self.assertEqual(craft_sources.gather_sources(raw,allowed,{1:'a'},{5})[5],
                         {('Forage','a'),('Fish','')})
        spell = dict(id=9,effect_base_value1=5,components1=1,component_counts1=2,
                     components2=0,components3=-1,components4=-1)
        raw['craft_spells'] = [spell]
        self.assertFalse(craft_sources.spell_routes(raw,{}, {1}, {5}))
        self.assertFalse(craft_sources.spell_routes(raw,{9}, {}, {5}))
        self.assertEqual(craft_sources.spell_routes(raw,{9}, {1}, {5})[5],[[9,[[1,2]]]])

    def test_material_farms(self):
        actor=dict(id=1,loottable_id=3,skip_global_loot=True)
        e=dict(item_id=5,lootdrop_id=4,chance=10,multiplier=1,trivial_min_level=0,
               trivial_max_level=0,npc_min_level=1,npc_max_level=0)
        link=dict(loottable_id=3,lootdrop_id=4,probability=50,multiplier=1,droplimit=0,mindrop=0)
        raw=dict(drops=[dict(id=4)],tables=[dict(id=3)],npcs=[actor],global_loot=[],no_combat=[],
                 entries=[e],links=[link],zones=[dict(short_name='a')],default_ruleset=1,rules=[])
        def farm():
            return craft_sources.farm_sources(raw,lambda row,sql:True,{'a'},
                [dict(id=1,level=5,high=6,zones=['a'])],{5},{5:dict(id=5)},60)
        self.assertEqual(farm()[5],{(1,'a')})
        for field,value in [('chance',0),('npc_min_level',7),('npc_max_level',4),
                            ('trivial_min_level',61),('multiplier',0)]:
            with patch.dict(e,{field:value}):
                self.assertFalse(farm())
        with patch.dict(link,probability=0):
            self.assertFalse(farm())
        raw['no_combat']=[dict(id=1)]
        self.assertFalse(farm())

    def test_preserve_last_good(self):
        at=datetime.now(timezone.utc)
        doc={kind:[dict(id=i+1,name='Row') for i in range(n)]
             for kind,n in zip(library_index.KINDS,[5000,1000,1000,500])}
        doc.update(captured=at.isoformat(),lootCaptured=at.isoformat(),schema=1,era=0)
        with self.assertRaisesRegex(ValueError, 'Missing material'):
            library_index.validate(dict(doc, era=2))
        with self.assertRaisesRegex(ValueError, 'Review expansion'):
            library_index.validate(dict(doc, era=3))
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
