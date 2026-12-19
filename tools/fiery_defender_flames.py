"""Build the two edges of IT160's fire blade in the pinned RoF2 archive."""
import hashlib
import struct

from classic_model_archives import crypt, read_pfs, wld_parts, write_pfs
from classic_model_materials import _Wld


SOURCE_SHA256 = 'e0d2ea58addb93e8170b299301adfb9f39feb6e36e73af991cefc3fb5e5a0c43'


def _second_edge(wld):
    w = _Wld(wld)
    skeleton, reference, actor = 4067, 4807, 4808
    if (w.names[skeleton - 1] != 'IT160_HS_DEF' or w.kind(reference) != 0x11
            or w.names[actor - 1] != 'IT160_ACTORDEF'):
        raise ValueError('Unexpected Defender actor chain')

    # Rebuild only the three private records above. Use their slots first,
    # then append. This preserves every unrelated ID and keeps all references
    # backward, as required by the sequential WLD loader.
    fragments = w.fragments.copy()
    slots = iter((skeleton, reference, actor))
    strings = bytearray(w.strings)
    # The stock string block ends in a decoded padding byte.
    strings.append(0)

    def put(raw):
        index = next(slots, None)
        if index is None:
            fragments.append(raw)
            return len(fragments)
        fragments[index - 1] = raw
        return index

    def name(text):
        ref = -len(strings)
        strings.extend(text.encode('ascii') + b'\0')
        return ref

    tree = bytearray(w.fragments[skeleton - 1])
    # Header, radius, root, 25 child indices, mesh leaf, 24 particle leaves.
    if (len(tree) != 648 or struct.unpack_from('<II', tree, 12) != (2, 26)
            or struct.unpack_from('<26I', tree, 44) != (25, *range(1, 26))):
        raise ValueError('Unexpected Defender hierarchy')
    # All leaves share the root. The hilt's long axis is X at Y=0, Z=1
    # in native 1/256 units, from IT160MAIN_TRACKDEF's bind translation.
    _, cy, cz = struct.unpack_from('<3h', w.fragments[4016 - 1], 28)
    leaves = bytearray()
    for offset in range(168, len(tree), 20):
        old_name, flags, track, cloud, children = struct.unpack_from('<i4I', tree, offset)
        if cloud != 815 or children or w.kind(track) != 0x13:
            raise ValueError('Unexpected Defender flame attachment')
        # The original P11 is out of sequence and uses a different rotation.
        number = int(w.string(old_name).removeprefix('IT160_P').removesuffix('_DAG'))
        base = f'IT160_P{number + 24}'
        track_ref = bytearray(w.fragments[track - 1])
        source, = struct.unpack_from('<I', track_ref, 12)
        key = bytearray(w.fragments[source - 1])
        if w.kind(source) != 0x12 or struct.unpack_from('<II', key, 12) != (8, 1):
            raise ValueError('Expected a single static flame transform')
        qw, qx, qy, qz, x, y, z, size = struct.unpack_from('<8h', key, 20)
        # A half turn about the hilt maps both the origin and the emitter's
        # local axes to the opposite edge. Keep the same guard-to-tip spacing.
        struct.pack_into('<8h', key, 20, qx, -qw, qz, -qy, x, 2 * cy - y, 2 * cz - z, size)
        struct.pack_into('<i', key, 8, name(base + '_TRACKDEF'))
        struct.pack_into('<iI', track_ref, 8, name(base + '_TRACK'), put(key))
        leaves.extend(struct.pack('<i4I', name(base + '_DAG'), flags, put(track_ref), cloud, 0))

    tree[148:148] = struct.pack('<24I', *range(26, 50))
    tree.extend(leaves)
    for offset, value in ((0, len(tree) - 8), (16, 50), (44, 49)):
        struct.pack_into('<I', tree, offset, value)
    link = bytearray(w.fragments[reference - 1])
    model = bytearray(w.fragments[actor - 1])
    struct.pack_into('<I', link, 12, put(tree))
    struct.pack_into('<I', model, 44, put(link))
    put(model)
    strings.extend(bytes(-len(strings) % 4))
    header = bytearray(w.header)
    struct.pack_into('<I', header, 8, len(fragments))
    struct.pack_into('<I', header, 20, len(strings))
    return bytes(header) + crypt(strings) + b''.join(fragments) + w.trailer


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

    # Keep the Avenger timing and scale from 2026121901. The original
    # 24 IT160 attachments now have a second row on the opposite edge.
    delay = field(187, 0x04, b'TFIRE2_SPRITE', 8)
    scale = field(815, 0x34, b'TFIRE2_PCD', 72)
    avenger_delay = field(45, 0x04, b'TFIRE_SPRITE', 8)
    avenger_scale = field(792, 0x34, b'FSWORD_PCD', 72)
    wld[delay:delay + 4] = wld[avenger_delay:avenger_delay + 4]
    wld[scale:scale + 4] = wld[avenger_scale:avenger_scale + 4]
    files['gequip.wld'] = _second_edge(wld)
    packed = write_pfs(files)
    if read_pfs(packed) != files:
        raise ValueError('Equipment archive did not round-trip')
    return packed, {
        'source_sha256': SOURCE_SHA256,
        'actor': 'IT160',
        'paired_flame_positions': 24,
        'frame_delay_ms': struct.unpack_from('<I', wld, delay)[0],
        'particle_scale': struct.unpack_from('<f', wld, scale)[0],
    }
