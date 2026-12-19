"""Tune only IT160's classic particle scale and sprite timing in the RoF2 archive."""
import hashlib
import struct

from classic_model_archives import read_pfs, wld_parts, write_pfs


SOURCE_SHA256 = 'e0d2ea58addb93e8170b299301adfb9f39feb6e36e73af991cefc3fb5e5a0c43'


def defender_archive(source):
    # The fragment identities and their exclusive use by IT160 were reviewed
    # for this archive. A different generation needs a fresh reference audit.
    if hashlib.sha256(source).hexdigest() != SOURCE_SHA256:
        raise ValueError('Unreviewed gequip.s3d. Use the original RoF2 source archive.')
    files = read_pfs(source)
    wld = bytearray(files['gequip.wld'])
    strings, fragments = wld_parts(wld)

    def field(index, kind, name, offset):
        start, size, actual, ref = fragments[index - 1]
        if (actual != kind or ref >= 0 or strings[-ref:].split(b'\0', 1)[0] != name
                or offset + 4 > size - 4):
            raise ValueError(f'Unexpected equipment fragment {index}')
        return start + 12 + offset

    # Use the Avenger's parameters without assigning its stream emitter to
    # Defender. Keep IT160's 24 separate attachment points along the blade.
    delay = field(187, 0x04, b'TFIRE2_SPRITE', 8)
    scale = field(815, 0x34, b'TFIRE2_PCD', 72)
    avenger_delay = field(45, 0x04, b'TFIRE_SPRITE', 8)
    avenger_scale = field(792, 0x34, b'FSWORD_PCD', 72)
    wld[delay:delay + 4] = wld[avenger_delay:avenger_delay + 4]
    wld[scale:scale + 4] = wld[avenger_scale:avenger_scale + 4]
    files['gequip.wld'] = bytes(wld)
    packed = write_pfs(files)
    if read_pfs(packed) != files:
        raise ValueError('Equipment archive did not round-trip')
    return packed, {
        'source_sha256': SOURCE_SHA256,
        'actor': 'IT160',
        'frame_delay_ms': struct.unpack_from('<I', wld, delay)[0],
        'particle_scale': struct.unpack_from('<f', wld, scale)[0],
    }
