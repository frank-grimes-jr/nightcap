"""Verify the old and staged Nightcap caches before installing either one."""
import hashlib
import mmap
from pathlib import Path
import struct


# Clang emitted sizeof/offsetof from the final candidate's common/item_data.h
# and common/spdat.h, from the same Linux x86_64 source used for shared_memory.
ITEM_SIZE, ITEM_ID = 1332, 440
SPELL_SIZE, DURATION_FORMULA, DURATION = 1088, 512, 516
RING = 990055
BLAZES = (11069, 11070)
MISSING = 0xffffffff
WORD = struct.Struct('<I')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def text_at(record, offset, size):
    return record[offset:offset+size].split(b'\0', 1)[0]


def identical(left, left_at, right, right_at, length, label):
    for pos in range(0, length, 1024*1024):
        span = min(length-pos, 1024*1024)
        require(left[left_at+pos:left_at+pos+span] == right[right_at+pos:right_at+pos+span], label)


class ItemIndex:
    def __init__(self, data):
        self.data = data
        require(len(data) >= 20, 'Truncated item header')
        size, self.keys, self.capacity, self.used = struct.unpack_from('<4I', data)
        self.start = 16 + 4*self.keys
        require(self.used <= self.capacity and len(data) == size+8 ==
                self.start + self.capacity*ITEM_SIZE+4, 'Unexpected ItemData layout')

    def record(self, key):
        if key >= self.keys:
            return None
        slot, = WORD.unpack_from(self.data, 16+4*key)
        if slot == MISSING:
            return None
        require(slot < self.used, f'Bad item offset for {key}')
        pos = self.start + slot*ITEM_SIZE
        require(WORD.unpack_from(self.data, pos+ITEM_ID)[0] == key, f'Item index/record mismatch for {key}')
        return self.data[pos:pos+ITEM_SIZE]


def verify_ring(row):
    require(row is not None and text_at(row, 265, 64) == b'Dimensional Armory Ring' and
            text_at(row, 329, 80) == b"A key to your Magician pet's equipment", 'Wrong ring name or lore')
    require(row[594] == 29 and WORD.unpack_from(row, 452)[0] == 98304 and
            WORD.unpack_from(row, 584)[0] == 4096 and WORD.unpack_from(row, 588)[0] == 65535 and
            WORD.unpack_from(row, 460)[0] == 615, 'Wrong ring equipment fields')
    require(struct.unpack_from('<iBBB', row, 808) == (305, 1, 50, 50) and
            text_at(row, 1004, 65) == b'Open Dimensional Armory', 'Wrong ring click')


def verify_items(left, right):
    old, new = ItemIndex(left), ItemIndex(right)
    require(new.keys == max(old.keys, RING+1) and new.capacity == old.capacity+1 and
            new.used == old.used+1, 'Expected exactly one additional item')
    old_count = 0
    for key in range(new.keys):
        a, b = old.record(key), new.record(key)
        if key == RING:
            require(a is None, 'Ring existed in the previous cache')
            verify_ring(b)
        else:
            require(a == b, f'Unrelated item change at {key}')
            if a is not None:
                old_count += 1
    require(old_count == old.used, 'Item index omitted a used record')
    # FixedMemoryHashSet sometimes reserves more records than the loader uses.
    # Verify any such unused records and the four-byte mapping trailer as well.
    identical(left, old.start+old.used*ITEM_SIZE, right, new.start+new.used*ITEM_SIZE,
              (old.capacity-old.used)*ITEM_SIZE+4, 'Unexpected item padding or trailer change')
    return dict(before_records=old.used, after_records=new.used, added=[RING], unchanged=old_count)


def verify_spells(left, right):
    require(len(left) >= 12 and len(left) == len(right) and left[:8] == right[:8], 'Unexpected spell header')
    size, count = struct.unpack_from('<II', left)
    require(count > max(BLAZES) and len(left) == size+8 == 12+count*SPELL_SIZE, 'Unexpected spell ABI')
    previous = 0
    for spell in BLAZES:
        record = 8 + spell*SPELL_SIZE
        for buf, formula in ((left, 3), (right, 4)):
            require(WORD.unpack_from(buf, record)[0] == spell and
                    text_at(buf, record+4, 64) == b'Volatile Mana Blaze' and
                    WORD.unpack_from(buf, record+DURATION)[0] == 10, f'Unexpected spell identity/duration {spell}')
            require(WORD.unpack_from(buf, record+DURATION_FORMULA)[0] == formula, f'Wrong duration formula {spell}')
        at = record+DURATION_FORMULA
        identical(left, previous, right, previous, at-previous, f'Unrelated spell bytes before {spell}')
        previous = at+4
    identical(left, previous, right, previous, len(left)-previous, 'Unrelated spell bytes after Blaze')
    return dict(records=count, changed=list(BLAZES), changed_field='buff_duration_formula',
                before_formula=3, after_formula=4, duration_ticks=10, unchanged=count-len(BLAZES))


def compare(old_dir, new_dir):
    report = {}
    for name, check in [('items', verify_items), ('spells', verify_spells)]:
        with (Path(old_dir)/name).open('rb') as left_file, (Path(new_dir)/name).open('rb') as right_file:
            with mmap.mmap(left_file.fileno(), 0, access=mmap.ACCESS_READ) as left, \
                    mmap.mmap(right_file.fileno(), 0, access=mmap.ACCESS_READ) as right:
                report[name] = check(left, right)
                report[name].update(before=hashlib.sha256(left).hexdigest(), after=hashlib.sha256(right).hexdigest())
    return report


if __name__ == '__main__':
    import argparse
    import json

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('old_dir', type=Path)
    parser.add_argument('new_dir', type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(args.old_dir, args.new_dir), indent=2))
