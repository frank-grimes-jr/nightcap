"""Project authored sparse item contracts through the approved rounding policy.

Preserve absent fields and all non-policy values; never learn expected content
from mutable runtime rows or accept both old and new definitions at runtime.
"""
from item_stat_rounding import FIELDS, eligible, rounded


def rounded_contract_item(row):
    result = dict(row)
    identity = dict(id=row['id'], itemclass=row.get('itemclass', 0),
                    slots=row.get('slots', 0), augtype=row.get('augtype', 0))
    if eligible(identity):
        for field in FIELDS & row.keys():
            result[field] = rounded(row[field], field)
    return result
