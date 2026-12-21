"""Fixed production queries. No player state, login rows, quest scripts or search input."""
from loot_capture import BASE, CTE, FIELDS, GATES, SCOPES, capture

# The effective Loot Finder snapshot supplies equipment that drops. These extra
# definitions cover tradeskills, merchant items, scrolls and learned spells.
STATS = 'astr asta aagi adex awis aint acha heroic_str heroic_sta heroic_agi heroic_dex heroic_wis heroic_int heroic_cha haste regen manaregen spelldmg healamt attack accuracy mr fr cr dr pr'
EXTRA = {
    'npcs': ('npc_types', 'id name level maxlevel class merchant_id untargetable'),
    'recipes': ('tradeskill_recipe', 'id name tradeskill skillneeded trivial must_learn quest '+GATES),
    'parts': ('tradeskill_recipe_entries', 'recipe_id item_id componentcount successcount iscontainer'),
    'merchants': ('merchantlist', 'merchantid item level_required faction_required probability classes_required '+GATES),
    'spells': ('spells_new', 'id name mana cast_time recast_time range'),
    'items': ('items', 'id Name classes slots deity reqlevel minstatus ac hp mana damage delay itemtype scrolleffect '+STATS+' '+
              ' '.join(f'augslot{i}type augslot{i}visible' for i in range(1, 7))),
}
SCOPE = {
    'recipes': 'enabled=1 AND quest=0 AND tradeskill>0',
    'parts': '(componentcount>0 OR successcount>0 OR iscontainer=1) AND recipe_id IN (SELECT id FROM tradeskill_recipe WHERE enabled=1 AND quest=0 AND tradeskill>0)',
    'merchants': 'min_status<=0 AND level_required<=60 AND probability>0 AND merchantid>0 AND merchantid IN (SELECT merchant_id FROM npc_types WHERE id IN (SELECT id FROM n))',
    'spells': 'id>0 AND id<=65535',
}
TABLES = {k: FIELDS[k] for k in ['zones','spawns','disabled_spawns','spawn_entries','flags']}
TABLES.update(EXTRA)
# Fetch only public craft inputs/results and stock. The projection rechecks
# expansion gates, spawn links and status before exposing item identities.
WANTED = """(SELECT DISTINCT item_id id FROM tradeskill_recipe_entries JOIN tradeskill_recipe r
 ON r.id=recipe_id WHERE r.enabled=1 AND r.quest=0 AND r.tradeskill>0
 AND (componentcount>0 OR successcount>0 OR (iscontainer=1 AND item_id>100))
 UNION SELECT item FROM merchantlist WHERE min_status<=0 AND level_required<=60 AND probability>0)"""


def statements(default_name):
    if not default_name or not all(c.isalnum() or c in '_+-' for c in default_name):
        raise ValueError('Unsupported ruleset')
    parts = ['SET SESSION max_statement_time=60;', 'SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;',
             'START TRANSACTION WITH CONSISTENT SNAPSHOT, READ ONLY;',
             f"SET @ruleset=(SELECT ruleset_id FROM rule_sets WHERE name='{default_name}');",
             "SET @era=(SELECT CAST(rule_value AS SIGNED) FROM rule_values WHERE ruleset_id=@ruleset AND rule_name='Expansion:CurrentExpansion');",
             "SELECT JSON_ARRAY('meta',JSON_OBJECT('default_ruleset',@ruleset,'era',@era));"]
    for key, (table, fields) in TABLES.items():
        pairs = ','.join(f"'{('name' if field == 'Name' else field)}',`{field}`" for field in fields.split())
        if key == 'items':
            selection = f'{WANTED} wanted JOIN items USING(id) WHERE minstatus=0 AND id BETWEEN 1 AND 1048575'
        else:
            selection = f'`{table}` WHERE '+(SCOPE[key] if key in SCOPE else SCOPES[key])
        parts.append(CTE+f"SELECT JSON_ARRAY('{key}',JSON_OBJECT({pairs})) FROM {selection};")
    return '\n'.join(parts+['ROLLBACK;'])


def read():
    return capture(BASE, query=statements, tables=TABLES)
