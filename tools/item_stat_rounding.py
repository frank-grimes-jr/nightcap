"""Authored upward rounding for equippable stock/custom items and augments.

This is an item-definition policy, never an inventory rewrite. Live application
requires a fresh full-row capture and the guarded migration compiler.
"""
from copy import deepcopy

PRIMARY = frozenset('astr asta aagi adex awis aint acha'.split())
HEROICS = frozenset(('heroic_str heroic_sta heroic_agi heroic_dex heroic_wis heroic_int heroic_cha '
                     'heroic_mr heroic_fr heroic_cr heroic_dr heroic_pr').split())
FIELDS = frozenset({'ac', 'hp', 'mana', 'healamt', 'spelldmg'}) | PRIMARY | HEROICS


def eligible(row):
    return (0 < int(row['id']) <= 1048575 and int(row['itemclass']) == 0
            and (int(row['slots']) > 0 or int(row['augtype']) > 0))


def rounded(value, field):
    if field not in FIELDS or type(value) is not int:
        raise ValueError('Unsupported rounding field or non-integer value')
    limit = 127 if field in PRIMARY else 2147483647
    minimum = -128 if field in PRIMARY else -2147483648
    if not minimum <= value <= limit:
        # Existing invalid definitions are a separately reported defect. This
        # pass must neither amplify them nor silently repair them by reduction.
        return value
    if value <= 0:
        return value
    target = ((value + 4) // 5) * 5
    # Do not wrap signed native attributes or reduce an existing 126/127.
    return target if target <= limit else value


def apply(row):
    result = deepcopy(row)
    if eligible(row):
        for field in FIELDS:
            result[field] = rounded(row[field], field)
    return result


def expression(field):
    if field not in FIELDS:
        raise ValueError('Unsupported field')
    limit = 125 if field in PRIMARY else 2147483645
    return (f'CASE WHEN `{field}` BETWEEN 1 AND {limit} '
            f'THEN ((`{field}`+4) DIV 5)*5 ELSE `{field}` END')


def bootstrap_sql():
    """Final fresh-bootstrap pass after every authored item generator.

    Not a live migration: live releases must pin all complete item preimages.
    Reapplying this integer-only normalization is idempotent.
    """
    assignments = []
    for field in sorted(FIELDS):
        assignments.append(f'`{field}`='+expression(field))
    return ('-- Final approved stock/custom gear rounding; fresh bootstrap only.\n'
            'UPDATE items SET ' + ','.join(assignments) +
            ' WHERE id BETWEEN 1 AND 1048575 AND itemclass=0 AND (slots>0 OR augtype>0);')
