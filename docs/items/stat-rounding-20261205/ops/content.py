"""Compact public-item preimages and typed native cache verification."""
import gzip
import hashlib
import json
import mmap
import re
import struct

from item_stat_rounding import FIELDS, PRIMARY, apply, eligible


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def read(path):
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix == '.gz' else raw)


class Policy:
    def __init__(self, path):
        self.data = read(path)
        self.columns = self.data['columns']
        assert self.columns == sorted(set(self.columns))
        assert all(re.fullmatch('[A-Za-z_][A-Za-z0-9_]*', c) for c in self.columns)
        assert FIELDS | {'id', 'Name', 'itemclass', 'slots', 'augtype'} <= set(self.columns)
        self.rows = {}
        self.deltas = {}
        for row in self.data['items']:
            ident = row['id']
            assert type(ident) is int and ident not in self.rows and eligible(row)
            assert all(type(row[field]) is int for field in FIELDS)
            assert all(re.fullmatch('[0-9a-f]{64}', row[key]) for key in ('before_hash', 'after_hash'))
            after = apply(row)
            delta = {field: (row[field], after[field]) for field in FIELDS if row[field] != after[field]}
            assert delta and row['before_hash'] != row['after_hash']
            self.rows[ident] = row
            self.deltas[ident] = delta
        self.ids = sorted(self.rows)
        assert self.ids

    def verify(self, sql, state, db='peq'):
        """One complete scan pins changed full rows AND all outside rows.

        Queries return only public item IDs and SHA-256 values, never player IDs.
        The complete primary-key scan avoids an enormous NOT IN list and also
        detects insertions/deletions outside the migration's changed definitions.
        """
        assert state in ('before', 'after', 'either')
        columns = sorted(line.split('\t')[0] for line in sql('SHOW COLUMNS FROM items;', db).splitlines())
        assert columns == self.columns, 'Item schema drift'
        expression = "SHA2(CONCAT_WS('|'," + ','.join(
            "IFNULL(HEX(CAST(`" + c + "` AS CHAR CHARACTER SET utf8mb4)),'NULL')"
            for c in self.columns) + '),256)'
        query = ('SET NAMES utf8mb4; SET SESSION max_session_mem_used=134217728; '
                 'SELECT id,' + expression + ' FROM items ORDER BY id;')
        seen = set()
        outside = hashlib.sha256()
        outside_count = total = 0
        previous = -1
        for line in sql(query, db).splitlines():
            key, pin = line.split('\t')
            ident = int(key)
            assert ident > previous and re.fullmatch('[0-9a-f]{64}', pin)
            previous = ident
            total += 1
            if ident in self.rows:
                row = self.rows[ident]
                allowed = {row['before_hash'], row['after_hash']} if state == 'either' else {row[state + '_hash']}
                assert pin in allowed, f'Full item {state} drift: {ident}'
                seen.add(ident)
            else:
                outside.update((line + '\n').encode())
                outside_count += 1
        assert seen == set(self.ids), 'Missing item definition'
        return dict(records=total, changed=len(seen), outside_records=outside_count, outside_sha256=outside.hexdigest())


def validate_layout(layout):
    size, ident = layout['size'], layout['ID']
    assert type(size) is int and size > 0 and type(ident) is int and 0 <= ident <= size - 4
    assert set(layout['fields']) == FIELDS
    occupied = set(range(ident, ident + 4))
    for field, value in layout['fields'].items():
        assert set(value) in ({'offset', 'format'}, {'offset', 'format', 'size', 'signed'})
        assert value['format'] == ('b' if field in PRIMARY else 'i'), field
        width = struct.calcsize('<' + value['format'])
        assert value.get('size', width) == width and value.get('signed', True) is True
        offset = value['offset']
        assert type(offset) is int and 0 <= offset <= size - width
        span = set(range(offset, offset + width))
        assert not span & occupied, f'Overlapping ItemData field {field}'
        occupied |= span


def cache_check(old, new, layout, policy, reverse=False):
    validate_layout(layout)
    size, ident = layout['size'], layout['ID']

    def info(buf):
        assert len(buf) >= 20
        payload, slots, capacity, used = struct.unpack_from('<IIII', buf)
        assert len(buf) == payload + 8 == 20 + slots * 4 + size * capacity
        assert used <= capacity and slots > 0
        return slots, used

    def row(buf, slots, used, key):
        index = struct.unpack_from('<I', buf, 16 + key * 4)[0]
        if index >= used:
            return None
        position = 16 + slots * 4 + size * index
        assert struct.unpack_from('<I', buf, position + ident)[0] == key
        return buf[position:position + size]

    with old.open('rb') as left_file, new.open('rb') as right_file, \
            mmap.mmap(left_file.fileno(), 0, access=mmap.ACCESS_READ) as left_cache, \
            mmap.mmap(right_file.fileno(), 0, access=mmap.ACCESS_READ) as right_cache:
        slots, count = info(left_cache)
        assert (slots, count) == info(right_cache)
        present = 0
        seen = set()
        for key in range(slots):
            left, right = (row(buf, slots, count, key) for buf in (left_cache, right_cache))
            if left is not None:
                present += 1
            if key not in policy.rows:
                assert left == right, f'Unrelated cache item {key}'
                continue
            assert left is not None and right is not None, f'Missing cache item {key}'
            expected = bytearray(left)
            # Only actual deltas are decoded. Existing invalid int8 source values
            # are intentionally untouched and their existing native bytes pinned.
            for field, pair in policy.deltas[key].items():
                before, after = reversed(pair) if reverse else pair
                offset = layout['fields'][field]['offset']
                fmt = '<' + layout['fields'][field]['format']
                assert struct.unpack_from(fmt, left, offset)[0] == before, f'Cache preimage {key}/{field}'
                struct.pack_into(fmt, expected, offset, after)
            assert right == expected, f'Unexpected cache byte in item {key}'
            seen.add(key)
        assert seen == set(policy.ids) and present == count
    return dict(records=count, changed=len(seen), unchanged=count-len(seen), items_sha256=sha(new))
