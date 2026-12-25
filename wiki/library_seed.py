"""Create private, revision-paired lookups for the read-only wiki service."""
import argparse
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def seed(root=ROOT):
    common = root/'server-mods/code/common'
    source = (common/'spell_class_catalog.h').read_text(encoding='utf-8')
    levels = {}
    for spell, row in re.findall(r'\{(\d+), \{([\d,]+)\}\}', source):
        values = list(map(int, row.split(',')))
        if len(values) != 16:
            raise ValueError('Unknown canonical spell schema')
        # 254 and 255 are not trainable levels. Class numbers start at one.
        pairs = [[i, n] for i, n in enumerate(values, 1) if 0 < n <= 60]
        if pairs:
            levels[spell] = pairs
    custom = (common/'cairnwright.h').read_text(encoding='utf-8')
    for name in ['StrikeCairn', 'SoundTheSeam']:
        levels[re.search(rf'\b{name} = (\d+);', custom)[1]] = [[17, 1]]
    catalog = json.loads((root/'docs/items/cultural-armor-catalog.json').read_bytes())
    outputs = {str(row['recipe_id']): row['ascended_item_id'] for row in catalog}
    deity = dict(re.findall(r'^\s*\{(\d+), "([^"]+)", ', (root/'server-mods/code/zone/cultural_sets.h').read_text('utf-8'), re.M))
    if len(levels) < 500 or len(outputs) != 1041 or len(set(outputs.values())) != 944 or len(deity) != 15:
        raise ValueError('Review the release lookups before changing scope')
    # Only item identities already on the public reward pages can enter
    # the special-family lookup. Re-read their fit fields on every capture.
    from build import load_articles
    rewards = sorted(int(a['slug'][5:]) for a in load_articles() if a.get('reward') or a.get('hunt'))
    if len(set(rewards)) != 500 or len(rewards) != 500:
        raise ValueError('Review the public augment family roster')
    return dict(schema=1, levels=levels, cultural=outputs, deities=deity, rewards=rewards)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('output', type=Path)
    target = p.parse_args().output
    if 'dist' in target.resolve().parts:
        p.error('Keep the service seed outside the static site')
    target.write_text(json.dumps(seed(), separators=(',', ':')), encoding='utf-8')
