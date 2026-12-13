"""Validate the reviewed 51-60 roster and generate class-specific use permissions."""
import csv
import hashlib
import io
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMMON = ROOT / 'server-mods/code/common'
ROSTER = ROOT / 'config/kunark-classes.csv'
HEADER = COMMON / 'kunark_classes.h'
CLASSES = 'WAR CLR PAL RNG SHD DRU MNK BRD ROG SHM NEC WIZ MAG ENC BST BER'.split()
REVIEWED = 'd71a1623c327a9c85035582d5acc8f2f1bd6d7e39188da92f66c3288bc07dfb4'


def generate(path=ROSTER):
    text = path.read_text(encoding='utf8')
    if hashlib.sha256(text.encode()).hexdigest() != REVIEWED:
        raise ValueError('Kunark decisions require an explicit roster review')
    catalog = (COMMON / 'spell_class_catalog.h').read_text(encoding='utf8')
    expected = {(int(s), c): int(level) for s, levels in re.findall(r'\{(\d+), \{([\d,]+)\}\}', catalog)
                for c, level in enumerate(levels.split(','), 1) if 51 <= int(level) <= 60}
    approved = []
    for row in csv.DictReader(io.StringIO(text)):
        key = int(row['id']), CLASSES.index(row['class']) + 1
        level = int(row['level'])
        if expected.pop(key, None) != level:
            raise ValueError(f'Duplicate or incorrect class level {key}')
        if row['decision'] in ('allow', 'continuity'):
            if not row['route'] or not all(int(i) > 0 for i in row['items'].split('|')):
                raise ValueError(f'No acquisition evidence for {key}')
            approved.append((*key, level))
        elif row['decision'] not in ('hold', 'defer-shared'):
            raise ValueError(f'Unknown decision {key}')
    if expected:
        raise ValueError('Missing class assignments')
    entries = ''.join(f'\t{{{sid}, {cls}, {level}}},\n' for sid, cls, level in sorted(approved))
    return """// Generated from config/kunark-classes.csv via tools/personal_era_policy.py
#pragma once
#include <algorithm>
#include <cstdint>
#include <iterator>

namespace NightcapKunark {
struct Assignment { uint32_t spell; uint8_t class_id; uint8_t level; };
inline constexpr Assignment Classes[] = {
""" + entries + """};

template <typename Held>
inline bool Allows(uint32_t spell, const Held &held, int cap)
{
	auto it = std::lower_bound(std::begin(Classes), std::end(Classes), spell,
		[](const Assignment &a, uint32_t id) { return a.spell < id; });
	for (; it != std::end(Classes) && it->spell == spell; ++it) {
		if (cap >= it->level && std::find(held.begin(), held.end(), it->class_id) != held.end()) {
			return true;
		}
	}
	return false;
}
}
"""
