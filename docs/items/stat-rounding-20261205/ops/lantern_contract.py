"""Original Lantern checks with explicit, authored before/after item catalogs."""
import json

from item_stat_rounding import apply

PUBLIC_TABLES = ('nightcap_lantern_control', 'nightcap_epic05_control')
STATE_TABLES = {
    'nightcap_epic05_state', 'nightcap_lantern_slots', 'nightcap_lantern_refits',
    'nightcap_lantern_runs', 'nightcap_lantern_members', 'nightcap_lantern_memorials',
    'completed_tasks', 'character_tasks', 'character_activities', 'inventory',
    'character_advloot_claims', 'instance_list', 'instance_list_player', 'sharedbank',
    'guild_bank', 'character_parcels', 'character_parcels_containers',
    'character_corpse_items', 'character_corpses', 'character_pet_inventory',
    'character_pet_armor', 'nightcap_bazaar_items', 'object_contents', 'trader',
}
SCOPES = {'items': 'id BETWEEN 964000 AND 964127', 'tasks': 'id BETWEEN 9500 AND 9515',
          'task_activities': 'taskid BETWEEN 9500 AND 9515', 'npc_types': 'id BETWEEN 998900 AND 998939'}


def validate_pair(before, after):
    expected = dict(before, items=[apply(row) for row in before['items']])
    assert after == expected, 'Lantern catalog changed outside the approved stat policy'
    assert len(before['items']) == 128 and {row['id'] for row in before['items']} == set(range(964000, 964128))


def check(sql, catalog, enabled=1):
    result = {}
    for table, key in (('items', 'id'), ('tasks', 'id'), ('task_activities', 'taskid'), ('npc_types', 'id')):
        rows = catalog[table]
        fields = list(rows[0])
        order = 'taskid,activityid' if table == 'task_activities' else key
        query = 'SELECT JSON_ARRAY(' + ','.join('`'+field+'`' for field in fields) + ') FROM `' + table + '` WHERE ' + SCOPES[table] + ' ORDER BY ' + order
        actual = [json.loads(line) for line in sql(query).splitlines()]
        expected = [[row[field] for field in fields] for row in sorted(rows, key=lambda row: (row[key], row.get('activityid', 0)))]
        if table == 'tasks':
            for row in expected:
                row[fields.index('enabled')] = enabled
        assert actual == expected, 'Lantern content afterimage: ' + table
        result[table] = len(actual)
    tables = sorted(set(PUBLIC_TABLES) | {
        'nightcap_epic05_state','nightcap_lantern_slots','nightcap_lantern_refits','nightcap_lantern_runs',
        'nightcap_lantern_members','nightcap_lantern_memorials','tasks','task_activities','completed_tasks',
        'character_tasks','character_activities','inventory','character_advloot_claims','instance_list','instance_list_player'})
    assert len(tables) == 17
    refit = sorted({'inventory','nightcap_lantern_control','nightcap_lantern_slots','nightcap_lantern_refits','completed_tasks',
        'sharedbank','guild_bank','character_parcels','character_parcels_containers','character_corpse_items','character_corpses',
        'character_pet_inventory','character_pet_armor','nightcap_bazaar_items','object_contents','trader'})
    for names, count in ((tables,17),(refit,16)):
        quoted = ','.join(repr(name) for name in names)
        assert sql("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema=DATABASE() AND engine='InnoDB' AND table_name IN ("+quoted+');') == str(count)
        assert sql('SELECT COUNT(*) FROM information_schema.triggers WHERE trigger_schema=DATABASE() AND event_object_table IN ('+quoted+');') == '0'
    assert sql('SELECT COUNT(*) FROM spells_new WHERE id BETWEEN 42800 AND 42805 AND typedescnum=0 AND effectdescnum=0;') == '6'
    assert sql('SELECT COUNT(*) FROM spawn2 WHERE id BETWEEN 9113000 AND 9113005;') == '6'
    assert sql('SELECT enabled FROM nightcap_lantern_control WHERE id=1 AND revision=2026110701;') == str(enabled)
    assert sql('SELECT enabled FROM nightcap_epic05_control WHERE id=1 AND native_contract=1 AND catalog_version=1;') == str(enabled)
    assert sql("SELECT COUNT(*) FROM information_schema.triggers WHERE trigger_schema=DATABASE() AND event_object_table IN ('inventory','completed_tasks','character_tasks','character_activities','instance_list','instance_list_player','character_advloot_claims','character_corpses');") == '0'
    return result
