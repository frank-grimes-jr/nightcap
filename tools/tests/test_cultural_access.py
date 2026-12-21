"""Run with python -B tools/tests/test_cultural_access.py. --native also compiles C++17."""
from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from cultural_access import *
from check_cultural_access import verify

NATIVE='--native' in sys.argv
if NATIVE:sys.argv.remove('--native')
get=lambda name:json.loads((DOC/(name+'.json')).read_bytes())


class Access(unittest.TestCase):
    def test_sql(self):
        p=get('plan')
        a=get('rehearsal')
        self.assertEqual(a['before'],a['restored'])
        self.assertEqual(a['item_columns'],285)
        for op in ['forward','rollback']:
            sql=migration(p,op=='rollback')
            self.assertEqual(sql,(DOC/(op+'.sql')).read_text())
            self.assertEqual(digest(sql.encode()),a[op+'_sha256'])
        self.assertTrue(a['exact_diff'] and a['replay_rejected'] and a['rollback_rejected_on_drift'])

    def test_recipes(self):
        p=get('plan')
        self.assertEqual(records({int(k):v for k,v in p['names'].items()}),(p['recipes'],p['entries']))
        self.assertEqual(len(p['recipes']),14)
        self.assertEqual(len({r[0] for r in p['entries']}),99)
        for rid,k,triv,forges,parts,hammer in definitions():
            self.assertFalse(set(parts)&{22566,22568,22095,22096,22564})
            rows=[r for r in p['entries'] if r[1]==rid]
            self.assertEqual({r[2] for r in rows if r[3] and not r[5]},{k})
            self.assertEqual({r[2] for r in rows if r[4]}, {hammer} if hammer else set())
            self.assertEqual([r[2] for r in rows if r[7]],list(forges))
            self.assertTrue(all(r[5]==1 and r[6]==int(r[2]!=hammer) for r in rows if r[5]))

    def test_reach(self):
        p=get('plan')
        routes=get('routes')
        prior=verify(routes,p)
        restored={x['ascended_item_id'] for x in CATALOG}-prior
        self.assertEqual(len(restored),477)
        self.assertTrue({623884,623887}<=restored)
        for k in [22519,12019,10457,10426,17806]:
            data=json.loads(json.dumps(routes))
            data['sources'].pop(str(k),None)
            data['intermediates'].pop(str(k),None)
            if k==17806:
                data['stations'].pop('50')
            with self.assertRaises((ValueError,KeyError)):
                verify(data,p)

    def test_hosts(self):
        hosts=set(map(int,get('plan')['chests']))
        header=(ROOT/'server-mods/code/zone/cultural_catalog.h').read_text()
        ids=set(map(int,re.findall(r'\d+',header.split('mastercrafted[] = {')[1].split('};')[0])))
        self.assertEqual(len(hosts),41)
        self.assertTrue(hosts<=ids)
        self.assertTrue({623887,624367,624406,624419}<=hosts)
        self.assertFalse(hosts.intersection({623411,623884,23887,602990}))

    @unittest.skipUnless(NATIVE,'--native requires a C++17 compiler and the snapshot')
    def test_native(self):
        data=snapshot(os.environ['CULTURAL_FIXTURE'])['items']
        rows=[dict(zip(data['columns'],v)) for v in data['rows'] if str(v[0]) in get('plan')['chests']]
        self.assertTrue(all(x['augslot3visible']==1 and x['augslot3type']==0 for x in rows))
        args=''.join(f"{x['id']} {x['deity']} {x['mana']}\n" for x in rows)
        args+=''.join(' '.join(map(str,parts))+'\n' for _,_,_,_,parts,_ in definitions())
        source=ROOT/'server-mods/code'
        impl=(source/'zone/raid_augment.inc').read_text()
        with tempfile.TemporaryDirectory() as tmp:
            temp=Path(tmp)
            start=impl.index('void Refresh(Client &c)')
            end=impl.index('static bool Ready',start)
            (temp/'refresh.inc').write_text('namespace NightcapRaidAug {\n'+impl[start:end]+'}\n')
            for f in ('cultural_chest','cultural_sets'):
                exe=temp/(f+'.exe')
                subprocess.run(['g++','-std=c++17','-I'+str(source),'-I'+tmp,str(ROOT/('tools/tests/'+f+'.cpp')),'-o',str(exe)],check=True)
                subprocess.run([str(exe)],input=args,text=True,check=True)


if __name__=='__main__':unittest.main()
