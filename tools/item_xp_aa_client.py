"""Prepare Item Attunement text from current signed dbstr; never publish or edit a client."""
import argparse
import hashlib
import json
from pathlib import Path

STRING_ID = 50001
LEGACY_DESCRIPTION = ('Consumes 1 unspent AA point to train the item in your Power Source slot. '
               'Applies the normal experience needed to earn one AA point at your current level '
               'with 100 percent AA allocation. Free to unlock; no reuse time. '
               'Requires an eligible item below Ascended quality. Failed training spends no points. '
               'This permanently spends the point, including any excess progress at Ascended quality.')
DESCRIPTION = ('Consumes all unspent AA points in one click to train the item in your Power Source slot. '
               'No confirmation. Each point applies the normal experience needed to earn one AA point '
               'at your current level with 100 percent AA allocation. Free to unlock; no reuse time. '
               'Requires an eligible item below its final quality. Failed training spends no points. '
               'All points are permanently spent, including experience beyond the final item quality.')
VALUES = {1: 'Item Attunement', 2: 'Item', 3: 'Attunement', 4: DESCRIPTION}


def strings(raw):
    seen = set()
    lines = []
    for line in raw.splitlines(keepends=True):
        fields = line.rstrip(b'\r\n').split(b'^', 2)
        if len(fields) >= 3 and fields[0] == str(STRING_ID).encode() and fields[1] in (b'1', b'2', b'3', b'4'):
            kind = int(fields[1])
            value = fields[2].removesuffix(b'^0')
            if kind in seen:
                raise ValueError('Item Attunement client string allocation collides with existing text')
            if kind == 4 and value == LEGACY_DESCRIPTION.encode('ascii'):
                line = line.replace(value, DESCRIPTION.encode('ascii'), 1)
            elif value != VALUES[kind].encode('ascii'):
                raise ValueError('Item Attunement client string allocation collides with existing text')
            seen.add(kind)
        lines.append(line)
    out = b''.join(lines)
    for kind in VALUES:
        if kind in seen:
            continue
        if out and not out.endswith(b'\n'):
            out += b'\r\n'
        out += f'{STRING_ID}^{kind}^{VALUES[kind]}\r\n'.encode('ascii')
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', required=True, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    raw = args.base.read_bytes()
    updated = strings(raw)
    with args.out.open('xb') as handle:
        handle.write(updated)
    print(json.dumps({'status': 'unsigned_not_published',
                      'base_sha256': hashlib.sha256(raw).hexdigest(),
                      'sha256': hashlib.sha256(updated).hexdigest()}))


if __name__ == '__main__':
    main()
