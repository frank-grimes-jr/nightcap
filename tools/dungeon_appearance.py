"""RoF2 stock graphics for the all-class dungeon rewards. No stat or access edits."""

# Existing vertical A_DragItem plate sets, in Normal, Polished, Ascended order.
# The slots are helmet, cuirass, vambraces, bracer, gloves, greaves and boots.
PLATE = {
    4: (2116, 2114, 2113),
    131072: (2112, 2110, 2109),
    128: (2120, 2118, 2117),
    1536: (2124, 2122, 2121),
    4096: (2128, 2126, 2127),
    262144: (2132, 2129, 2131),
    524288: (2136, 2133, 2135),
}
# Pairs are fixed dungeon-exclusive IDs. Kedge uses Robe of the Kedge 1253.
EXCEPTIONS = {
    960308: (1607, 1), 960309: (1607, 1),  # Drelzna's Midnight Gloves
    960358: (633, 1), 960359: (633, 1),    # Reedwoven Watcher Boots
    960376: (940, 14), 960377: (940, 14),  # Kedge Deepcurrent Robe
}
# These have no separate player armor mesh.
ACCESSORY = {64: 798, 256: 658, 1048576: 549}
# Stock matching icon and IDFile pairs. Keep unrelated equipment intact.
HELD = {1: (1363, 'IT10651'), 35: (1328, 'IT10612'),
        45: (1287, 'IT10516'), 5: (597, 'IT10614')}


def dress(item, quality):
    slot, kind, ident = item['slots'], item['itemtype'], item['id']
    if kind == 10 and slot in PLATE:
        icon = PLATE[slot][('Normal', 'Polished', 'Ascended').index(quality)]
        item['icon'], item['material'] = EXCEPTIONS.get(ident, (icon, 3))
    elif kind == 10 and slot in ACCESSORY:
        item['icon'] = ACCESSORY[slot]
    elif kind in HELD:
        item['icon'], item['idfile'] = HELD[kind]
        if ident in (960372, 960373):  # Phinigel's Tidebound Trident
            item.update(icon=1401, idfile='IT10683')
