"""Build in memory from the verified EC baseline. No installation or signing."""
import hashlib
import math
import struct
from classic_model_archives import actor_names, crypt, read_pfs, write_pfs
from classic_model_materials import _Wld
from gilded_court import DECOR
from gilded_models import COLORS, model

BASE = '3c067fad12db7243d5f4d7f5bff12c5080cd993f562b5bb21c9bb10c2868c0b4'
COURT = "0d129a329ec6283e50b8080b7c6c7e8a8fb4a3d340fe28991b3f1e2a8ccc7c4a"
WORLD = 'ecommons_obj.wld'
NAMES = sorted({name for name,x,y in DECOR})


def pack(fmt, *args):
    return struct.pack('<'+fmt, *args)


def atlas():
    # 8-bit BMP. Identical scanlines keep the palette independent of V convention.
    palette = b''.join(bytes.fromhex(c)[::-1]+b'\0' for c in COLORS).ljust(1024,b'\0')
    pixels = bytes(i//16 for i in range(256))*64
    return (pack('2sIHHI', b'BM',1078+len(pixels),0,0,1078)
            +pack('IIIHH6I',40,256,64,1,8,0,len(pixels),0,0,256,0)+palette+pixels)


def geometry(name, material):
    faces = model(name)
    verts, uvs, normals, polys = (bytearray() for _ in range(4))
    # Use local offsets from an origin on the floor, with no collision.
    points = [v for c,tri in faces for v in tri]
    radius = max(math.dist(v,(0,0,0)) for v in points)+.01
    low = [min(axis)-.01 for axis in zip(*points)]
    high = [max(axis)+.01 for axis in zip(*points)]
    for j,(color,tri) in enumerate(faces):
        a,b,c = tri
        u,v,w = [i-k for i,k in zip(b,a)]
        x,y,z = [i-k for i,k in zip(c,a)]
        n = (v*z-w*y,w*x-u*z,u*y-v*x)
        length = math.hypot(*n)
        if length < .000001:
            raise ValueError(f'Degenerate triangle {name} {j}')
        for vertex,(du,dv) in zip(tri,[(-3,0),(3,0),(0,16)]):
            verts.extend(pack('3h',*(round(t*1024) for t in vertex)))
            uvs.extend(pack('hh',color*16+8+du,100+dv))
            normals.extend(pack('3b',*(round(k*127/length) for k in n)))
        # The zone mesh format stores clockwise faces, unlike the Blender preview.
        polys.extend(pack('4H',16,j*3+2,j*3+1,j*3))
    nv,nf = len(points),len(faces)
    header = pack('5I3f3If6f10H',0x14003,material,0,0,0xfffffffe,0,0,0,
                  0,0,0,radius,*low,*high,nv,nv,nv,0,nf,0,1,1,0,10)
    return header + verts + uvs + normals + polys + pack('4H',nf,0,nv,0)


def extend(raw):
    w = _Wld(raw)
    strings = bytearray(w.strings[:w.strings.rindex(b'\0')+1])
    fragments = w.fragments.copy()
    hdr = list(struct.unpack('<7I',w.header))
    callback = -(strings.index(b'\0SPRITECALLBACK\0')+1)

    def add(kind, label, payload):
        ref = 0
        if label:
            ref = -len(strings)
            strings.extend(label.encode('ascii')+b'\0')
            hdr[6] += 1
        payload += bytes(-len(payload)%4)
        fragments.append(pack('IIi',len(payload)+4,kind,ref)+payload)
        return len(fragments)

    bmp = crypt(b'NCGAU.BMP\0')
    image = add(3,'NCGAU',pack('IH',0,len(bmp))+bmp)
    sprite = add(4,'NCGAU_SPRITE',pack('3I',16,1,image))
    texture = add(5,'',pack('2I',sprite,0))
    material = add(0x30,'NCGAU_MDF',pack('3I2f3I',2,0x80000001,0xffffff,0,.75,texture,0,0))
    for name in NAMES:
        palette = add(0x31,name+'_MP',pack('3I',0,1,material))
        mesh = add(0x36,name+'_DMSPRITEDEF',geometry(name,palette))
        ref = add(0x2d,'',pack('2I',mesh,0))
        add(0x14,name+'_ACTORDEF',pack('Ii8I',128,callback,1,1,0,1,0,0x7149f2ca,ref,0))
    hdr[2] = len(fragments)
    hdr[4] = max(len(f)-8 for f in fragments)
    hdr[5] = len(strings)+(-len(strings)%4)
    result = pack('7I',*hdr)+crypt(strings).ljust(hdr[5],b'\0')+b''.join(fragments)+w.trailer
    check = _Wld(result)
    if check.fragments[:len(w.fragments)] != w.fragments or check.names[:len(w.names)] != w.names:
        raise ValueError('Original WLD changed')
    if actor_names(result) != actor_names(raw)+[n+'_ACTORDEF' for n in NAMES]:
        raise ValueError('Actor registry drift')
    return result


def build(source):
    digest = hashlib.sha256(source).hexdigest()
    if digest == COURT:
        return source
    if digest != BASE:
        raise ValueError('EC object baseline mismatch')
    files = read_pfs(source)
    if 'ncgau.bmp' in files:
        raise ValueError('Texture collision')
    files[WORLD] = extend(files[WORLD])
    files['ncgau.bmp'] = atlas()
    candidate = write_pfs(files)
    if read_pfs(candidate) != files:
        raise ValueError('PFS round-trip failed')
    if hashlib.sha256(candidate).hexdigest() != COURT:
        raise ValueError('Court generation differs from the reviewed package')
    return candidate
