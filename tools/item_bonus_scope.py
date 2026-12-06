"""Identify approved bonus-rounding targets without trusting numeric ID bands.

Normal equipment is outside this policy. Its pre-December-5 values, including
earlier intentional Classic balance improvements, remain authoritative.
"""
from functools import lru_cache
import json
from pathlib import Path


# Exact quest-only list in tiered_loot_setup.sql's CREATE TEMPORARY TABLE tge.
EPIC_BASES = frozenset((5532, 10099, 10650, 10651, 10652, 10908, 11057,
                        11566, 14341, 14383, 20487, 20488, 20490, 20542, 20544))
NORMAL_TIER_EXCLUSIONS = EPIC_BASES | {36223, 36224, 66175}
TIER_SUFFIXES = ((200000, 'Polished'), (400000, 'Exalted'),
                 (600000, 'Ascended'), (800000, 'Ascended'))


@lru_cache(maxsize=1)
def _authored_pairs():
    from dungeon_catalog import items
    from chapterhouse_content import compile_rows as chapterhouse
    from warhelm_content import compile_rows as warhelm
    from last_lantern_content import compile_items, FIRST_ARMOR
    from zone_hunt import items as hunt_items

    selected = [r['values'] for r in items()
                if r['quality'] in ('Polished', 'Ascended')]
    hunt = json.loads((Path(__file__).resolve().parents[1] /
                       'docs/releases/zone-loot-20261009/approved-catalog.json').read_text())
    selected.extend(r['values'] for r in hunt_items(hunt)
                    if r['kind'] != 'Augment' and r['tier'] > 0)
    # These six compiler-authored rewards copy Polished templates and rename
    # them, deliberately dropping any quality label from the displayed name.
    for compiler, identities in ((chapterhouse, (961010, 961011, 961012)),
                                 (warhelm, (961030, 961031, 961032))):
        rows = {r['id']: r for r in compiler()['items']}
        selected.extend(rows[i] for i in identities)
    # Compiler identity is fit*32 + grade*8 + slot; only upgraded grades.
    lantern = {r['id']: r for r in compile_items()}
    selected.extend(lantern[FIRST_ARMOR + fit * 32 + grade * 8 + slot]
                    for fit in range(4) for grade in (1, 2, 3)
                    for slot in range(8))
    selected = [r for r in selected
                if r.get('itemclass', 0) == 0 and r.get('slots', 0) > 0]
    result = [(r['id'], r['Name']) for r in selected]
    if len(dict(result)) != len(result):
        raise ValueError('Duplicate authored scaled item identity')
    return tuple(sorted(result))


def authored_scaled():
    """Return a fresh exact identity map from raw authored reward compilers."""
    return dict(_authored_pairs())


def classify(row, bases=None):
    """Return augment, stock-tier, authored-tier or outside; never mutate rows.

    A claimed authored identity with a wrong name is drift, not permission to
    round it. Stock tiers need a real Normal base and exact case-sensitive name.
    """
    ident = row.get('id', 0)
    if (not isinstance(ident, int) or isinstance(ident, bool)
            or not 0 < ident <= 1048575 or row.get('itemclass') != 0
            or not (row.get('slots', 0) > 0 or row.get('augtype', 0) > 0)):
        return 'outside'
    expected = authored_scaled().get(ident)
    if expected is not None and row.get('Name') != expected:
        raise ValueError(f'Authored tier identity drift: {ident}')
    if row.get('augtype', 0) > 0:
        return 'augment'
    if expected is not None:
        return 'authored-tier'
    for offset, quality in TIER_SUFFIXES:
        base_id = ident - offset
        if not 0 < base_id < 200000:
            continue
        if offset == 800000 and base_id not in EPIC_BASES:
            continue
        if offset != 800000 and base_id in NORMAL_TIER_EXCLUSIONS:
            continue
        base = (bases or {}).get(base_id)
        if (base is None or not isinstance(base.get('Name'), str)
                or base.get('id') != base_id or base.get('itemclass') != 0
                or base.get('slots', 0) <= 0):
            continue
        if row.get('Name') == base['Name'] + f' ({quality})':
            return 'stock-tier'
    return 'outside'
