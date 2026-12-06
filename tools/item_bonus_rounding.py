"""Round only added resource/output stats on verified upgrades and augments.

The December 5 broad policy remains immutable historical evidence. Corrections
start from its saved preimages, never by guessing an inverse of rounding.
"""
from copy import deepcopy

import item_stat_rounding as historical
from item_bonus_scope import classify

FIELDS = frozenset({'hp', 'mana', 'healamt', 'spelldmg'})
RESTORED_FIELDS = historical.FIELDS - FIELDS
SCOPES = frozenset({'augment', 'stock-tier', 'authored-tier', 'outside'})


def apply(row, bases=None):
    """Project an unrounded definition; ordinary Normal equipment stays exact."""
    result = deepcopy(row)
    scope = classify(row, bases)
    if scope not in SCOPES:
        raise ValueError('Unknown item rounding scope')
    if scope != 'outside':
        for field in FIELDS & row.keys():
            result[field] = historical.rounded(row[field], field)
    return result


def correction(original, current, bases=None):
    """Plan the exact correction; the migration also requires full-row hashes.

    Accept only the complete historical broad vector or complete corrected
    vector. A mixture or subsequent stat edit requires a separate review.
    Non-stat fields remain as supplied by the current definition.
    """
    identity = ('id', 'Name', 'itemclass', 'slots', 'augtype')
    if any(original[key] != current[key] for key in identity):
        raise ValueError('Item identity drift')
    if not historical.FIELDS <= original.keys() or not historical.FIELDS <= current.keys():
        raise ValueError('Incomplete saved stat vector')
    broad = historical.apply(original)
    target = apply(original, bases)
    actual = tuple(current[field] for field in sorted(historical.FIELDS))
    allowed = {tuple(row[field] for field in sorted(historical.FIELDS)) for row in (broad, target)}
    if actual not in allowed:
        raise ValueError('Current stats differ from both reviewed complete vectors')
    result = deepcopy(current)
    for field in historical.FIELDS:
        result[field] = target[field]
    return result
