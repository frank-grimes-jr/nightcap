"""Build two local launcher inputs without writing to the source client."""
import hashlib
import math
from pathlib import Path
import struct
import sys

from gilded_archive import build as build_tunnel, read_pfs, write_pfs, ordered, pack
from gilded_models import PAINTED, RESIDENT

SOMNIUM = '149c06d1187b5bb66105463f0b5ea8c983b6fc3bd458126eabf3723a4aa9831a'
ACTORS = ('NCGFLAG','NCGHOARD','NCGRUG','NCGSEAL')


def dds(bitmap):
    """Lossless conversion of the approved indexed BMP into an opaque BGRA texture."""
    if bitmap[:2] != b'BM' or struct.unpack_from('<iiHHI',bitmap,18) != (512,512,1,8,0):
        raise ValueError('Unexpected Court bitmap')
    offset, = struct.unpack_from('<I',bitmap,10)
    palette = [bitmap[54+i*4:57+i*4]+b'\xff' for i in range(256)]
    pixels = bitmap[offset:]
    if len(pixels)!=512*512 or offset<1078:
        raise ValueError('Truncated Court bitmap')
    header = pack('7I',124,0x100f,512,512,2048,0,0)+bytes(44)
    header += pack('8I',32,0x41,0,32,0xff0000,0xff00,0xff,0xff000000)
    header += pack('5I',0x1000,0,0,0,0)
    return b'DDS '+header+b''.join(palette[p] for y in range(511,-1,-1)
                                   for p in pixels[y*512:(y+1)*512])


def eqg_model(name):
    """EQGM v3 static mesh. Local forward is the first EQG axis at heading zero."""
    faces = ordered(name)
    textures = sorted({f.image for f in faces})
    strings = bytearray()
    def ref(s):
        start = len(strings)
        strings.extend(s.encode('ascii')+b'\0')
        return start
    materials, vertices, indices = bytearray(), bytearray(), bytearray()
    for i,key in enumerate(textures):
        materials.extend(pack('4I',i,ref('ncg_'+key),ref('Opaque_MPLBasic.fx'),1))
        materials.extend(pack('3I',ref('e_TextureDiffuse0'),2,ref('ncg_'+key+'.dds')))
    for j,f in enumerate(faces):
        a,b,c = [(y,-x,z) for x,y,z in f.points]
        x,y,z = (i-k for i,k in zip(b,a))
        u,v,w = (i-k for i,k in zip(c,a))
        normal = (y*w-z*v,z*u-x*w,x*v-y*u)
        length = math.hypot(*normal)
        if length<1e-10:
            raise ValueError('Degenerate face')
        normal = tuple(v/length for v in normal)
        for pos,(s,t) in zip((a,b,c),f.uv):
            vertices.extend(pack('6fI4f',*pos,*normal,0xffffffff,s/256,1-t/256,0,0))
        indices.extend(pack('5I',3*j,3*j+1,3*j+2,textures.index(f.image),65536))
    return b'EQGM'+pack('6I',3,len(strings),len(textures),3*len(faces),len(faces),0)+strings+materials+vertices+indices


def build(source, tunnel):
    if hashlib.sha256(source).hexdigest()!=SOMNIUM:
        raise ValueError('Expected the RoF2 Somnium archive')
    ec = read_pfs(build_tunnel(tunnel))
    files = read_pfs(source)
    additions = {name.lower()+'.mod':eqg_model(name) for name in ACTORS}
    used = {face.image for name in ACTORS for face in ordered(name)}
    if used != PAINTED | RESIDENT:
        raise ValueError('Court material set drift')
    for key in used:
        tex = ec[key+'.bmp']
        if key in PAINTED:
            tex = dds(tex)
        else:
            # The five EC files contain one DXT1 level. Their old headers advertise
            # a mip chain of length zero, which some EQG readers reject.
            if (len(tex)!=128+32768 or tex[84:88]!=b'DXT1' or
                struct.unpack_from('<6I',tex,8)!=(0xa1007,256,256,32768,0,0) or
                struct.unpack_from('<I',tex,108)!=(0x401008,)):
                raise ValueError('Unexpected EC texture header for '+key)
            tex = tex[:8]+pack('I',0x81007)+tex[12:108]+pack('I',0x1000)+tex[112:]
        if not tex.startswith(b'DDS '):
            raise ValueError('Invalid DDS for '+key)
        additions['ncg_'+key+'.dds'] = tex
    if set(additions) & set(files):
        raise ValueError('Original member collision')
    files.update(additions)
    result = write_pfs(files)
    if read_pfs(result) != files:
        raise ValueError('Unexpected EQG content')
    return result


def stage(client, output):
    if output.resolve().is_relative_to(client.resolve()):
        raise ValueError('Use a separate output folder')
    ec=build_tunnel((client/'ecommons_obj.s3d').read_bytes())
    hall=build((client/'somnium.eqg').read_bytes(),ec)
    output.mkdir(parents=True,exist_ok=False)
    for name,data in [('ecommons_obj.s3d',ec),('somnium.eqg',hall)]:
        (output/name).write_bytes(data)
        print(name,len(data),hashlib.sha256(data).hexdigest())


if __name__ == '__main__':
    if len(sys.argv)!=3:
        sys.exit('gilded_vault_assets.py <read-only RoF2 directory> <new output directory>')
    stage(*map(Path,sys.argv[1:]))
