"""Project authored sparse item contracts through the approved rounding policy.

Preserve absent fields and all non-policy values; never learn expected content
from mutable runtime rows or accept both old and new definitions at runtime.
"""
from item_bonus_rounding import apply


def rounded_contract_item(row, bases=None):
    """Use original authored values and verified scope; preserve sparse keys."""
    return apply(row, bases)
