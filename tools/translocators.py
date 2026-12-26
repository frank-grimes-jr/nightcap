"""Print guarded MariaDB SQL. Never connects to a server or changes era rules."""
import argparse

from pok_hub_migration import insert, predicate

# Spawn and group IDs, PEQ NPC, name, zone, world X/Y/Z and heading.
DOCKS = (
    (9310101, 37066, 'Tradil', 37, 'oasis', -824, 884, -1.75, 128),
    (9310102, 93157, 'Breya', 93, 'overthere', 2732, 3449, -160, 256),
    (9310103, 84208, 'Drabilt', 84, 'firiona', 1389, -4395, -105, 128),
    (9310104, 96070, 'Jorbin', 96, 'timorous', 3420, 6050, 4.25, 384),
)
IDS = ','.join(str(d[0]) for d in DOCKS)
NPCS = ','.join(str(d[1]) for d in DOCKS)
SCOPES = {
    'spawngroup': f"id IN ({IDS}) OR name LIKE 'NightcapDock-%'",
    'spawnentry': f"spawngroupID IN ({IDS}) OR npcID IN ({NPCS})",
    'spawn2': f"id IN ({IDS}) OR spawngroupID IN ({IDS})",
}
STATE = f"spawn2_id IN ({IDS}) OR spawngroup_id IN ({IDS}) OR npc_id IN ({NPCS})"


def rows():
    result = {table: [] for table in SCOPES}
    for sid, npc, name, _, zone, x, y, z, heading in DOCKS:
        result['spawngroup'].append(dict(
            id=sid, name='NightcapDock-'+name, spawn_limit=0, dist=0, max_x=0, min_x=0,
            max_y=0, min_y=0, delay=0, mindelay=0, despawn=0, despawn_timer=0, wp_spawns=0))
        gates = dict(min_expansion=1, max_expansion=-1, content_flags=None, content_flags_disabled=None)
        result['spawnentry'].append(dict(
            spawngroupID=sid, npcID=npc, chance=100, condition_value_filter=1,
            min_time=0, max_time=0, **gates))
        # MariaDB casts FLOAT(14,6) to text with six decimal places.
        result['spawn2'].append(dict(
            id=sid, spawngroupID=sid, zone=zone, version=0, x=f'{x:.6f}', y=f'{y:.6f}',
            z=f'{z:.6f}', heading=f'{heading:.6f}', respawntime=640, variance=0,
            pathgrid=0, path_when_zone_idle=0, _condition=0, cond_value=1, animation=0, **gates))
    return result


def check(table, where, count, reason):
    return (f"SELECT COUNT(*) INTO n FROM {table} WHERE {where} FOR UPDATE;\n"
            f"IF n <> {count} THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Dock drift: {reason}'; END IF;")


def verify_present(data):
    for table, entries in data.items():
        yield check(table, SCOPES[table], len(entries), table)
        for row in entries:
            key = 'spawngroupID' if table == 'spawnentry' else 'id'
            yield check(table, f"{key}={row[key]} AND "+predicate(row), 1, table+' row')


def generate(rollback=False):
    data = rows()
    sql = ['''-- Back up PEQ and stop writers before running. See docs/ops/translocators.md.
DELIMITER //
BEGIN NOT ATOMIC
DECLARE n BIGINT;
DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;
START TRANSACTION;''']
    tables = "'spawn2','spawngroup','spawnentry','zone_state_spawns'"
    sql += [
        check('information_schema.TABLES', f"TABLE_SCHEMA=DATABASE() AND TABLE_NAME IN ({tables}) AND ENGINE='InnoDB'", 4, 'engine'),
        check('information_schema.TRIGGERS', f"TRIGGER_SCHEMA=DATABASE() AND EVENT_OBJECT_TABLE IN ({tables})", 0, 'trigger'),
        check('spawn2_disabled', f"spawn2_id IN ({IDS})", 0, 'disabled spawn'),
        check('respawn_times', f"id IN ({IDS})", 0, 'respawn timer'),
    ]
    for _, npc, name, zone_id, zone, *_ in DOCKS:
        sql.append(check('npc_types', f"id={npc} AND BINARY name='#Translocator_{name}'", 1, name))
        sql.append(check('zone', f"zoneidnumber={zone_id} AND version=0 AND BINARY short_name='{zone}' "
                         f"AND COALESCE(NULLIF(map_file_name,''),short_name)='{zone}'", 1, zone))

    if rollback:
        sql.extend(verify_present(data))
        # Only the matching public actors may be removed after a zone save.
        pairs = ' OR '.join(f'(zone_id={zone_id} AND spawn2_id={sid} AND spawngroup_id={sid} AND npc_id={npc})'
                            for sid, npc, _, zone_id, *_ in DOCKS)
        owned = f'instance_id=0 AND is_zone=0 AND is_corpse=0 AND ({pairs})'
        sql.append(check('zone_state_spawns', f'({STATE}) AND NOT COALESCE(({owned}),0)', 0, 'foreign state'))
        sql.append(f'DELETE FROM zone_state_spawns WHERE {owned};')
        for table in reversed(data):
            sql.append(f'DELETE FROM {table} WHERE {SCOPES[table]};')
            sql.append(check(table, SCOPES[table], 0, table))
    else:
        sql.append(check('zone_state_spawns', STATE, 0, 'saved state'))
        for table, scope in SCOPES.items():
            sql.append(check(table, scope, 0, table))
        for table, entries in data.items():
            sql.extend(insert(table, row) for row in entries)
        sql.extend(verify_present(data))
    return '\n'.join(sql + ['COMMIT;', 'END //', 'DELIMITER ;', ''])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rollback', action='store_true')
    print(generate(parser.parse_args().rollback), end='')
