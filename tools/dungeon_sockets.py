"""Match the socket order of Classic equipment. Called only for dungeon loot."""
FIELDS = tuple(f'augslot{i}{k}' for i in (1, 2, 3) for k in ('type', 'visible'))
MINIBOSSES = (961010, 961011, 961012, 961030, 961031, 961032)


def add_sockets(item):
    if item['itemclass'] or item['augtype'] or not item['slots']:
        return
    if item['itemtype'] in (0, 1, 2, 3, 4, 5, 35, 45):
        sockets = (4, 20)
    elif item['itemtype'] == 10:
        if item['slots'] in (4, 128, 4096, 131072, 262144, 524288):
            sockets = (7, 21, 22)
        elif item['slots'] == 1536:
            sockets = (7, 21)
        else:
            sockets = (7,)
    else:
        raise ValueError(f"Unreviewed dungeon item {item['id']}")
    for i, kind in enumerate(sockets, 1):
        if item[f'augslot{i}type'] not in (0, kind):
            raise ValueError(f"Conflicting socket {i} on {item['id']}")
        item[f'augslot{i}type'] = kind
        item[f'augslot{i}visible'] = 1
