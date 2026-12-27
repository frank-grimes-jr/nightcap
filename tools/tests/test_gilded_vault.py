"""Exercise the chest route, actual zone surfaces and the final launcher archives."""
import hashlib
from itertools import combinations
import math
import os
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest
import zlib

from test_gilded_court import ROOT, CLIENT, MAP, heights, map_faces
from gilded_vault import STATIONS, xy
from gilded_vault_assets import ACTORS, RESIDENT, ordered, build, read_pfs, build_tunnel


class Vault(unittest.TestCase):
    def test_access(self):
        with tempfile.TemporaryDirectory() as tmp:
            target=Path(tmp)/'vault.exe'
            include=ROOT/'server-mods/code/zone'
            fixture=ROOT/'tools/tests/fixtures/gilded_vault.cpp'
            if os.name=='nt':
                (Path(tmp)/'build.cmd').write_text(
                    '@echo off\ncall C:/BuildTools/VC/Auxiliary/Build/vcvars64.bat >nul || exit /b 1\n'
                    f'cl /nologo /utf-8 /EHsc /std:c++20 /I"{include}" "{fixture}" /Fe:vault.exe\n')
                cmd=['cmd','/d','/c','build.cmd']
            else:
                cmd=['g++','-std=c++20','-Wall','-Werror','-I',include,fixture,'-o',target]
            subprocess.run(cmd,cwd=tmp,check=True,timeout=120)
            subprocess.run([target],check=True)

    def test_gallery(self):
        self.assertEqual(len(STATIONS),10)
        self.assertAlmostEqual(min(math.dist(a,b) for a,b in combinations(STATIONS,2)),21.6)
        self.assertLess(STATIONS[0][0],0)
        hall = zlib.decompress(MAP.with_name('somnium.map').read_bytes()[12:])
        n,m = struct.unpack_from('<II',hall)
        verts = list(struct.iter_unpack('<3f',hall[40:40+n*12]))
        nearby = []
        for a,b,c in struct.iter_unpack('<III',hall[40+n*12:40+n*12+4*m]):
            tri = (verts[a],verts[b],verts[c])
            if (min(v[0] for v in tri)<465 and max(v[0] for v in tri)>280
                and min(v[1] for v in tri)<-100 and max(v[1] for v in tri)>-280):
                nearby.append(tri)
        for u,d in STATIONS+[(0,i) for i in range(-20,164)]+[(-12,130),(12,130)]:
            # A second surface high above the gallery is its vaulted ceiling.
            levels=list(heights(nearby,*xy(u,d)))
            self.assertTrue(any(abs(z+27.036)<.06 for z in levels),(u,d,levels))
            self.assertFalse(any(-26.97<z<-16 for z in levels),(u,d,levels))
        ec=list(map_faces())
        for x,y in [(-53,-1762),(-53,-1780),(-63,-1781),(-43,-1781)]:
            levels=list(heights(ec,x,y))
            self.assertTrue(any(abs(z)<.02 for z in levels),(x,y,levels))
            self.assertFalse(any(.02<z<21 for z in levels),(x,y,levels))

    def test_packaged_models(self):
        source=CLIENT.with_name('somnium.eqg').read_bytes()
        tunnel=build_tunnel(CLIENT.read_bytes())
        result=build(source,tunnel)
        pin=(ROOT/'eq-launcher/cmd/nightcap-package/main.go').read_text()
        for file in (tunnel,result):
            self.assertIn(hashlib.sha256(file).hexdigest(),pin)
        original,parts,ec=map(read_pfs,(source,result,tunnel))
        self.assertEqual(len(original),497)
        self.assertEqual(len(parts)-len(original),15)
        for key,value in original.items():
            self.assertTrue(parts[key]==value,key)
        for name in ACTORS:
            blob=parts[name.lower()+'.mod']
            magic,ver,size,nmat,nvert,nface,rig=struct.unpack_from('<4s6I',blob)
            faces=ordered(name)
            self.assertEqual((magic,ver,nvert,nface,rig),(b'EQGM',3,3*len(faces),len(faces),0))
            ref=lambda off:blob[28+off:28+size].split(b'\0',1)[0].decode('ascii')
            cursor=28+size
            keys=[]
            for i in range(nmat):
                idx,material,shader,count,prop,kind,diffuse=struct.unpack_from('<7I',blob,cursor)
                cursor+=28
                self.assertEqual((idx,count,kind,ref(shader),ref(prop)),
                                 (i,1,2,'Opaque_MPLBasic.fx','e_TextureDiffuse0'))
                key=ref(diffuse)
                self.assertEqual(key,ref(material)+'.dds')
                image=parts[key]
                self.assertEqual(image[:4],b'DDS ')
                self.assertEqual(struct.unpack_from('<I',image,108)[0],4096)
                keys.append(key)
            self.assertEqual(len(blob),cursor+44*nvert+20*nface)
            for i,face in enumerate(faces):
                a,b,c,k,flag=struct.unpack_from('<5I',blob,cursor+44*nvert+20*i)
                self.assertEqual((a,b,c,keys[k],flag),(3*i,3*i+1,3*i+2,'ncg_'+face.image+'.dds',65536))
                for j,((x,y,z),(u,v)) in enumerate(zip(face.points,face.uv)):
                    actual=struct.unpack_from('<6fI4f',blob,cursor+44*(a+j))
                    self.assertAlmostEqual(math.hypot(*actual[3:6]),1,places=5)
                    for value,expected in zip(actual[:3]+actual[7:9],(y,-x,z,u/256,1-v/256)):
                        self.assertAlmostEqual(value,expected,places=5)
        for name in RESIDENT:
            self.assertTrue(parts['ncg_'+name+'.dds'][128:]==ec[name+'.bmp'][128:])
        with self.assertRaises(ValueError):
            build(result,tunnel)
