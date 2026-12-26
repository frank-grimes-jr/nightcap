"""Read-only floor, clearance and Detour walkable-polygon checks for the paid sites."""
from pathlib import Path
import os
import re
import struct
import zlib
import math

ROOT=Path(__file__).resolve().parents[2]
MAPS=Path(os.getenv('NIGHTCAP_TEST_ASSETS',ROOT))/'akk-stack/server/maps'
NAMES={21:'commons',34:'nro',15:'eastkarana',14:'southkarana',13:'northkarana',
       50:'rathemtn',30:'everfrost',47:'feerrott',78:'fieldofbone',86:'dreadlands',
       92:'frontiermtns',93:'overthere'}


def points():
    src=(ROOT/'server-mods/code/common/treasure_policy.h').read_text()
    for zone,coords in re.findall(r'\{(\d+),"[^"]+","[^"]+",\s*([-\d.,f]+)\}', src):
        yield NAMES[int(zone)],tuple(map(float,coords.replace('f','').split(',')))


def mesh(name):
    buf=zlib.decompress((MAPS/'base'/(name+'.map')).read_bytes()[12:])
    n,m=struct.unpack_from('<II',buf)
    verts=list(struct.iter_unpack('<3f',buf[40:40+n*12]))
    for a,b,c in struct.iter_unpack('<III',buf[40+n*12:40+n*12+m*4]):
        yield verts[a],verts[b],verts[c]


def height(tri,x,y):
    (a,b,h),(c,d,k),(e,f,l)=tri
    div=(d-f)*(a-e)+(e-c)*(b-f)
    if abs(div)<.00001:
        return
    u=((d-f)*(x-e)+(e-c)*(y-f))/div
    v=((f-b)*(x-e)+(a-e)*(y-f))/div
    if min(u,v,1-u-v)>=-.00001:
        return u*h+v*k+(1-u-v)*l


def nav(name,x,y):
    data=(MAPS/'nav'/(name+'.nav')).read_bytes()
    assert data[:13]==b'EQNAVMESH\x02\x00\x00\x00'
    buf=zlib.decompress(data[21:])
    off=32
    for _ in range(struct.unpack_from('<I',buf)[0]):
        ref,length=struct.unpack_from('<II',buf,off)
        start=off+8
        off=start+length
        header=struct.unpack_from('<15i10f',buf,start)
        assert header[:2]==(0x444e4156,7)
        if not (header[18]<=x<=header[21] and header[20]<=y<=header[23]):
            continue
        count,n=header[6:8]
        verts=[(a,c,b) for a,b,c in struct.iter_unpack('<fff',buf[start+100:start+100+12*n])]
        for j in range(count):
            poly=struct.unpack_from('<I6H6HHBB',buf,start+100+12*n+32*j)
            if poly[-1]&192:
                continue
            for k in range(2,poly[-2]):
                h=height((verts[poly[1]],verts[poly[k]],verts[poly[k+1]]),x,y)
                if h is not None:
                    yield h,poly[-3],poly[-1]


def verify(name,xyz,triangles):
    x,y,z=xyz
    near=[t for t in triangles if min(t[0][0],t[1][0],t[2][0])<=x+16 and max(t[0][0],t[1][0],t[2][0])>=x-16
          and min(t[0][1],t[1][1],t[2][1])<=y+16 and max(t[0][1],t[1][1],t[2][1])>=y-16]
    for dx,dy in [(0,0)]+[(16*math.cos(i*math.pi/8),16*math.sin(i*math.pi/8)) for i in range(16)]:
        heights=[h for t in near if (h:=height(t,x+dx,y+dy)) is not None]
        assert any(abs(h+3.75-z)<3 for h in heights) and not any(z<h<z+12 for h in heights),(name,xyz,heights)
    hits=list(nav(name,x,y))
    assert any(abs(h+3.75-z)<4 and flags&1 for h,flags,area in hits),(name,xyz,hits)


if __name__=='__main__':
    prior=None
    for name,point in points():
        if name!=prior:
            triangles=list(mesh(name))
            prior=name
        print(name,point,list(nav(name,*point[:2])))
        try:
            verify(name,point,triangles)
        except AssertionError as exc:
            print('FAIL',exc)
