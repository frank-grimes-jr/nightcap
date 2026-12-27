"""Build in memory from the verified EC baseline. No installation or signing."""
import hashlib
from itertools import groupby
import math
import struct
from classic_model_archives import actor_names, crypt, read_pfs, write_pfs
from classic_model_materials import _Wld
from gilded_court import DECOR, ROOT
from gilded_models import PAINTED, RESIDENT, model

BASE = '3c067fad12db7243d5f4d7f5bff12c5080cd993f562b5bb21c9bb10c2868c0b4'
COURT = "e8ad0c5270b6a03c07eaf9829899a01128141e3d3163dc9a6951706b6f21aa34"
LEGACY = "0d129a329ec6283e50b8080b7c6c7e8a8fb4a3d340fe28991b3f1e2a8ccc7c4a"
WORLD = 'ecommons_obj.wld'
NAMES = sorted({name for name,x,y in DECOR})


def pack(fmt, *args):
    return struct.pack('<'+fmt, *args)


def ordered(name):
    return sorted(model(name), key=lambda face: face.image)


def geometry(faces, palette):
    verts, uvs, normals, polys = (bytearray() for _ in range(4))
    groups = bytearray()
    total = 0
    for slot, (_, group) in enumerate(groupby(faces, key=lambda f: f.image)):
        count = sum(1 for _ in group)
        groups.extend(pack('HH', count, slot))
        total += count
    if not total or total*3 >= 32768:
        raise ValueError('Court actor exceeds the native mesh budget')

    points = []
    for j, face in enumerate(faces):
        # The native EC zone uses Y, X, Z. Rotate the local market-facing
        # axis to north without reflecting the front faces or lettering.
        tri = [(round(y*1024), round(-x*1024), round(z*1024)) for x,y,z in face.points]
        points.extend(tuple(k/1024 for k in v) for v in tri)
        a,b,c = tri
        u,v,w = [i-k for i,k in zip(b,a)]
        x,y,z = [i-k for i,k in zip(c,a)]
        n = (v*z-w*y,w*x-u*z,u*y-v*x)
        length = math.hypot(*n)
        if length == 0:
            raise ValueError(f'Degenerate triangle {j}')
        for vertex,uv in zip(tri, face.uv):
            verts.extend(pack('3h',*vertex))
            uvs.extend(pack('2h',*uv))
            normals.extend(pack('3b',*(round(k*127/length) for k in n)))
        # Clockwise winding, flag 16 keeps the entire display non-solid.
        polys.extend(pack('4H',16,j*3+2,j*3+1,j*3))
    radius = max(math.hypot(*v) for v in points)+.01
    low = [min(axis)-.01 for axis in zip(*points)]
    high = [max(axis)+.01 for axis in zip(*points)]
    nv,nf = len(points),len(faces)
    count = len(groups)//4
    header = pack('5I3f3If6f10H',0x14003,palette,0,0,0xfffffffe,0,0,0,
                  0,0,0,radius,*low,*high,nv,nv,nv,0,nf,0,count,count,0,10)
    vertices = b''.join(pack('HH',3*size,slot) for size,slot in struct.iter_unpack('<HH',groups))
    return header + verts + uvs + normals + polys + groups + vertices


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

    # New fragment names stay in the actor family. Original material bytes
    # are addressed by filename in the same PFS, never duplicated or retinted.
    materials = {}
    for slot,key in enumerate(sorted(RESIDENT | PAINTED)):
        label = f'NCGMS{slot:02d}'
        bmp = crypt((key.upper()+'.BMP\0').encode('ascii'))
        image = add(3,label,pack('IH',0,len(bmp))+bmp)
        sprite = add(4,label+'_SPRITE',pack('3I',16,1,image))
        texture = add(5,'',pack('2I',sprite,0))
        materials[key] = add(0x30,label+'_MDF',pack('3I2f3I',2,0x80000001,0xffffff,0,.75,texture,0,0))
    for name in NAMES:
        faces = ordered(name)
        refs = [materials[key] for key in sorted({face.image for face in faces})]
        palette = add(0x31,name+'_MP',pack('2I',0,len(refs))+pack('I'*len(refs),*refs))
        mesh = add(0x36,name+'_DMSPRITEDEF',geometry(faces,palette))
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


def original_world(raw):
    """Only called for the exact 2026122601 archive. Recover the pinned stock WLD."""
    w = _Wld(raw)
    # The first delivery appended one bitmap chain and five actors. It
    # replaced the two zero padding bytes at the end of the encoded names.
    result = (pack('7I',0x54503D02,0x15500,722,0,10972,5528,418)
              +crypt(w.strings[:5526])+bytes(2)+b''.join(w.fragments[:722])+w.trailer)
    if hashlib.sha256(result).hexdigest() != 'b48a66ea97a4821883f59eb7d0cc0ca51a6c5082e80db8f06eeb696eec10bb6b':
        raise ValueError('Prior Court WLD does not match stock')
    return result


def assemble(source):
    digest = hashlib.sha256(source).hexdigest()
    if digest not in (BASE, LEGACY):
        raise ValueError('EC object baseline mismatch')
    files = read_pfs(source)
    if digest == LEGACY:
        del files['ncgau.bmp']
        files[WORLD] = original_world(files[WORLD])
    for key in RESIDENT:
        if key+'.bmp' not in files:
            raise ValueError('Missing EC material '+key)
    for key in PAINTED:
        member = key+'.bmp'
        if member in files:
            raise ValueError('Texture collision')
        files[member] = (ROOT/'assets/gilded-court'/member).read_bytes()
    files[WORLD] = extend(files[WORLD])
    candidate = write_pfs(files)
    if read_pfs(candidate) != files:
        raise ValueError('PFS round-trip failed')
    return candidate


def build(source):
    if hashlib.sha256(source).hexdigest() == COURT:
        return source
    candidate = assemble(source)
    if hashlib.sha256(candidate).hexdigest() != COURT:
        raise ValueError('Court generation differs from the reviewed package')
    return candidate
