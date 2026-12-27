"""Offline checks. Only DDL is used from the dated schema capture."""
import json
import math
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from gilded_court import ROOT,CENTER,DECOR,roster,quests
from gilded_models import PAINTED, RESIDENT, model
from gilded_archive import COURT, NAMES, WORLD, build, read_pfs, geometry, ordered
from classic_model_archives import crypt
from classic_model_materials import _Wld, validate_materials
from test_classic_model_pfs import read_with_native_block_capacity
from gilded_migration import SCOPES,generate,empty
from tunnel_compact_layout import WALKERS

ASSETS = Path(os.getenv('NIGHTCAP_TEST_ASSETS', ROOT))
SCENE = ASSETS/'artifacts/tunnel-cozy-20261013'
DB = os.getenv('NIGHTCAP_TEST_MYSQLD') or shutil.which('mysqld') or 'C:/Program Files/MariaDB 10.11/bin/mysqld.exe'
CLIENT = ASSETS/'Client_RoF2_Dev/everquest_rof2/ecommons_obj.s3d'
MAP = ASSETS/'akk-stack/server/maps/base/ecommons.map'


def map_faces():
    buf=zlib.decompress(MAP.read_bytes()[12:])
    n,m=struct.unpack_from('<II',buf)
    verts=list(struct.iter_unpack('<3f',buf[40:40+n*12]))
    for ix in struct.iter_unpack('<III',buf[40+n*12:40+n*12+m*4]):
        tri = [verts[i] for i in ix]
        if min(v[0] for v in tri)<0 and max(v[0] for v in tri)>-115 and min(v[1] for v in tri)<-1740 and max(v[1] for v in tri)>-1870:
            yield tri


def heights(triangles,x,y):
    for (a,b,h),(c,d,k),(e,f,l) in triangles:
        div=(d-f)*(a-e)+(e-c)*(b-f)
        if abs(div)<.0001:
            continue
        u=((d-f)*(x-e)+(e-c)*(y-f))/div
        v=((f-b)*(x-e)+(a-e)*(y-f))/div
        if min(u,v,1-u-v)>-.00001:
            yield u*h+v*k+(1-u-v)*l


class Court(unittest.TestCase):
    def test_scripts(self):
        for path,script in quests():
            self.assertEqual(path.read_text(),script)
            mock = r'''
                package quest;
                sub saylink { return $_[2]; }
                package Player;
                sub Message { push @main::msg,$_[2]; }
                sub TreasureMap { die unless $_[1]==71; push @main::calls,$_[2]; }
                package Actor;
                sub GetID { return 71; }
                sub ReturnHandinItems { die unless $_[1] == $main::client; $main::returned++; }
                package main;
                $client=bless {},Player; $npc=bless {},Actor;
                require $ARGV[0];
                for $text ("hail","court","buy") { EVENT_SAY(); }
                EVENT_ITEM();
                die unless $returned==1;
                if ($ARGV[0]=~/999840[.]pl$/) {
                    for $text ("Weathered","Gilded","Royal","claim","confirm 000000","hint") { EVENT_SAY(); }
                    die unless join(",",@calls) eq "hail,maps,Weathered,Gilded,Royal,claim,hint";
                } else {
                    die unless @msg==2 && $msg[0]=~/Gilded Court/ && $msg[1]=~/no payment/;
                }
            '''
            try:
                subprocess.run([os.getenv('NIGHTCAP_PERL','perl'),'-e',mock,str(path)],check=True)
            except OSError as exc:
                # Strawberry 5.24's standalone EXE can fail to relocate on Windows.
                # Use its embedded Perl interface in a fresh process for each quest.
                if getattr(exc,'winerror',None)!=623:
                    raise
                embedded = r'''
import ctypes as ct, os, sys
perl=os.add_dll_directory('C:/Strawberry/perl/bin')
compiler=os.add_dll_directory('C:/Strawberry/c/bin')
lib=ct.CDLL('C:/Strawberry/perl/bin/perl524.dll')
args=(ct.c_char_p*5)(b'C:/Strawberry/perl/bin/perl.exe',b'-e',sys.argv[1].encode(),sys.argv[2].encode(),None)
sys.exit(lib.RunPerl(4,args,(ct.c_char_p*1)(None)))
'''
                subprocess.run([sys.executable,'-B','-c',embedded,mock,str(path)],check=True,
                               env={**os.environ,'LC_ALL':'C','LANG':'C','LC_CTYPE':'C'})

    def test_layout(self):
        npcs=[(p['x'],p['y']) for p in roster()]
        self.assertEqual(len(set(npcs)),10)
        self.assertGreaterEqual(min(math.dist(a,b) for a in npcs for b in npcs if a!=b),14)
        props=[(CENTER[0]+x,CENTER[1]+y) for name,x,y in DECOR if name!='NCGRUG']
        self.assertGreaterEqual(min(math.dist(a,b) for a in npcs for b in props),7)
        self.assertTrue(all(abs(x-CENTER[0])>=11 or y<CENTER[1]-36 for x,y in props))
        for path in WALKERS.values():
            for a,b in zip(path,path[1:]):
                for j in range(101):
                    pt=[u+(v-u)*j/100 for u,v in zip(a,b)]
                    self.assertGreater(min(math.dist(pt,q) for q in npcs+props),14)
        if (SCENE/'geometry/scene.json').exists():
            scene=json.loads((SCENE/'geometry/scene.json').read_text())
            for other in scene['actors']+scene['objects']+scene['furniture']:
                self.assertGreater(min(math.dist((other['x'],other['y']),q) for q in npcs+props),14,other)

    @unittest.skipUnless(MAP.exists(),'requires EC map')
    def test_ground(self):
        triangles=list(map_faces())
        # Whole footprint, including banner tips, the rear bank and the aisle.
        for x in range(CENTER[0]-41,CENTER[0]+42):
            for y in range(CENTER[1]-47,CENTER[1]+29):
                levels=list(heights(triangles,x,y))
                self.assertTrue(any(abs(z)<.02 for z in levels),(x,y,levels))
                self.assertFalse(any(.02<z<21 for z in levels),(x,y,levels))

    @unittest.skipUnless(CLIENT.exists(),'requires original EC client archive')
    def test_asset(self):
        archive=build(CLIENT.read_bytes())
        self.assertEqual(build(archive),archive)
        previous=os.getenv('NIGHTCAP_GILDED_PREVIOUS')
        if previous:
            self.assertEqual(build(Path(previous).read_bytes()),archive)
        with self.assertRaises(ValueError):
            build(archive[:-1])
        self.assertEqual(read_with_native_block_capacity(archive),read_pfs(archive))
        with self.assertRaises(ValueError):
            build(b'wrong archive')
        old,new=read_pfs(CLIENT.read_bytes()),read_pfs(archive)
        self.assertEqual(new.keys()-old.keys(),{k+'.bmp' for k in PAINTED})
        for key in old.keys()-{WORLD}:
            self.assertEqual(old[key],new[key],key)
        validate_materials(new[WORLD],['NCG'])
        wld=_Wld(new[WORLD])
        for name in NAMES:
            index,=wld.by_name[name+'_MP']
            actual=[]
            for _,i in wld.references(index):
                for kind in (0x30,5,4):
                    self.assertEqual(wld.kind(i),kind)
                    (_,i),=wld.references(i)
                self.assertEqual(wld.kind(i),3)
                member=crypt(wld.fragments[i-1][18:]).split(b'\0')[0].decode().lower()
                self.assertIn(member,new)
                actual.append(member)
            self.assertEqual(actual,sorted({f.image+'.bmp' for f in model(name)}))

    def test_painted_maps(self):
        self.assertIn('"'+COURT+'"',(ROOT/'eq-launcher/cmd/nightcap-package/main.go').read_text())
        for key in PAINTED:
            buf=(ROOT/'assets/gilded-court'/(key+'.bmp')).read_bytes()
            self.assertEqual(buf[:2],b'BM')
            self.assertEqual(struct.unpack_from('<iiHHI',buf,18),(512,512,1,8,0))
            pixels=buf[struct.unpack_from('<I',buf,10)[0]:]
            self.assertEqual(len(pixels),512**2)
            # Check detail in both dimensions. A strip can have 256
            # colors yet leave every column perfectly flat.
            rows=[pixels[i:i+512] for i in range(0,len(pixels),512)]
            self.assertGreater(len(set(rows)),256,key)
            self.assertGreater(len(set(zip(*rows))),256,key)
            self.assertGreater(len(set(pixels)),64,key)

    def test_mapped_geometry(self):
        from itertools import groupby
        seen=set()
        meshes={}
        for name in NAMES:
            faces=ordered(name)
            seen.update(f.image for f in faces)
            self.assertTrue(all(0<=v[2]<=21 for f in faces for v in f.points))
            raw=geometry(faces,1)
            nv,uv,norm,colors,nf,_,ng,nvg,_,scale=struct.unpack_from('<10H',raw,72)
            self.assertEqual((nv,uv,norm,colors,nf,scale),(3*len(faces),)*3+(0,len(faces),10))
            self.assertLess(nv,32768)
            meshes[name]=list(struct.iter_unpack('<3h',raw[92:92+6*nv]))
            self.assertEqual(list(struct.iter_unpack('<hh',raw[92+6*nv:92+10*nv])),
                             [pair for f in faces for pair in f.uv])
            for f in faces:
                (a,b),(c,d),(e,g)=f.uv
                self.assertNotEqual((c-a)*(g-b),(e-a)*(d-b))
            start=92+13*nv
            for j in range(nf):
                self.assertEqual(struct.unpack_from('<4H',raw,start+8*j),(16,3*j+2,3*j+1,3*j))
            counts=[len(list(group)) for _,group in groupby(faces,key=lambda f:f.image)]
            self.assertEqual((ng,nvg),(len(counts),)*2)
            self.assertEqual(list(struct.iter_unpack('<HH',raw[start+8*nf:])),
                             [(k*n,i) for k in (1,3) for i,n in enumerate(counts)])
        self.assertEqual(seen,PAINTED|RESIDENT)
        # Heading-zero actors in the EC WLD. Match the long axis of the
        # aisle to north and keep the standards clear of the bullion stands.
        north,west,_=zip(*meshes['NCGRUG'])
        self.assertGreater(max(north)-min(north),54*1024)
        self.assertEqual(max(west)-min(west),15*1024)
        # At either side, the urns extend farther inward than the tray does.
        def envelope(points,west_offset=0):
            lo,hi={},{}
            for j in range(0,len(points),3):
                forward,side,_=zip(*points[j:j+3])
                for column in range(min(side)//64+west_offset,max(side)//64+west_offset+1):
                    lo[column]=min(lo.get(column,32768),min(forward))
                    hi[column]=max(hi.get(column,-32768),max(forward))
            return lo,hi
        _,seal=envelope(meshes['NCGSEAL'])
        for offset in (-11,11):
            tray,_=envelope(meshes['NCGBARS'],16*offset)
            for column in seal.keys() & tray.keys():
                self.assertLess(seal[column],tray[column])

    @unittest.skipUnless(Path(DB).exists() and (SCENE/'production-scoped-before.json').exists(),'requires MariaDB and EC schema')
    def test_isolated_database(self):
        schemas=json.loads((SCENE/'production-scoped-before.json').read_text())['schemas']
        with tempfile.TemporaryDirectory(prefix="nc-gilded-") as tmp:
            folder=Path(tmp)
            def run(*lines,error=None):
                result=subprocess.run([DB,'--no-defaults','--bootstrap','--skip-networking','--console',
                    '--datadir='+tmp,'--tmpdir='+tmp,'--innodb-buffer-pool-size=16M','--innodb-log-file-size=8M'],
                    cwd=tmp,input='\n'.join(lines)+'\n',capture_output=True,text=True,errors='backslashreplace',timeout=70)
                log=result.stderr+result.stdout
                if error:
                    self.assertNotEqual(result.returncode,0)
                    self.assertIn(error,log)
                else:
                    self.assertEqual(result.returncode,0,log[-1300:])
            def block(sql):
                body=sql.split('DELIMITER //\n')[1].split('END //')[0]
                statement = ' '.join(body.splitlines())+' END'
                # Bootstrap limits input lines to 20k and statements to 60k.
                # Assemble the full transaction inside this disposable session.
                chunks = [statement[i:i+8000].encode().hex() for i in range(0,len(statement),8000)]
                return '\n'.join(["SET @q='';"]+[f"SET @q=CONCAT(@q,0x{s});" for s in chunks]+["EXECUTE IMMEDIATE @q;"])
            use='USE court;'
            schema=[' '.join(schemas[t]['create'].splitlines())+';' for t in SCOPES]
            install=block(generate())
            run('CREATE DATABASE court;',use,*schema,
                "INSERT INTO doors(id,doorid,zone,version,name) VALUES(987,220,'ecommons',1,'OTHER');",
                install,error='Court count drift: doors')
            run(use,"DELETE FROM doors WHERE id=987;",
                "INSERT INTO npc_types(id,name) VALUES(999810,'Merrin');",
                "INSERT INTO doors(id,doorid,zone,name) VALUES(999606,211,'ecommons','CAMPFIRE');",install)
            run(use,install,error='Court count drift: npc_types')
            receipt=dict(empty(),schemas=schemas,scopes=SCOPES)
            selects=[]
            for t,scope in SCOPES.items():
                cols=re.findall(r'^\s*' + chr(96)+r'(\w+)'+chr(96)+' ',schemas[t]['create'],re.M)
                fields=','.join(f"'{c}',CAST(\x60{c}\x60 AS CHAR)" for c in cols)
                selects.append(f"SELECT JSON_OBJECT({fields}) INTO OUTFILE '{folder.as_posix()}/{t}.txt' FROM {t} WHERE {scope};")
            run(use,*selects)
            for t in SCOPES:
                receipt['rows'][t]=[json.loads(line) for line in (folder/(t+'.txt')).read_text().splitlines()]
            rollback=block(generate(receipt))
            run(use,"CREATE TABLE nightcap_treasure_config (id INT,revision INT,sales INT);",rollback,error='Incomplete treasure installation')
            run(use,"CREATE TABLE nightcap_treasure_maps (claimed_at DATETIME NULL);",
                "INSERT INTO nightcap_treasure_config VALUES(1,2026122601,1);",rollback,error='Close treasure sales first')
            run(use,"UPDATE nightcap_treasure_config SET sales=0;","INSERT INTO nightcap_treasure_maps VALUES(NULL);",
                rollback,error='Outstanding treasure maps')
            run(use,"UPDATE nightcap_treasure_maps SET claimed_at=NOW();")
            run(use,"INSERT INTO zone_state_spawns(spawn2_id,spawngroup_id,x,y,z,heading,respawn_time,variance) VALUES(999840,999840,0,0,0,0,60,0);",rollback,error='Court count drift: zone_state_spawns')
            run(use,"DELETE FROM zone_state_spawns WHERE spawn2_id=999840;")
            run(use,"UPDATE npc_types SET name='tessa_Farcoin' WHERE id=999840;",rollback,error='Court row drift: npc_types')
            run(use,"UPDATE npc_types SET name='Tessa_Farcoin' WHERE id=999840;",rollback,
                "SELECT (SELECT COUNT(*) FROM npc_types WHERE name='Merrin'),(SELECT COUNT(*) FROM doors WHERE name='CAMPFIRE') INTO OUTFILE '"+folder.as_posix()+"/retained';",
                install)
            self.assertEqual((folder/'retained').read_text().strip(),'1\t1')


if __name__=='__main__':
    unittest.main()
