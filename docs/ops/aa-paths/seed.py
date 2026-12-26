"""Content-only seed for a new, stopped NightcapSingle. Execute on the private host."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess as sp

ORIGINAL = 'nightcap-production-db-1'
DEST = 'nightcap-single-db-single-1'
CONTENT = """
aa_ability aa_rank_effects aa_rank_prereqs aa_ranks
adventure_template adventure_template_entry adventure_template_entry_flavor alternate_currency auras
base_data blocked_spells books char_create_combinations char_create_point_allocations
chatchannel_reserved_names command_settings command_subsettings content_flags damageshieldtypes db_str db_version
doors dynamic_zone_templates faction_association faction_base_data faction_list faction_list_mod fishing forage
global_loot graveyard grid grid_entries ground_spawns horses items items_evolving_details ldon_trap_entries
ldon_trap_templates level_exp_mods logsys_categories lootdrop lootdrop_entries loottable loottable_entries
merchantlist name_filter nightcap_archaeology_manifest nightcap_ashen_state nightcap_bazaar_state
nightcap_cooldown_schema nightcap_dungeon_spawns nightcap_dungeon_state nightcap_epic05_control
nightcap_highkeep_state nightcap_item_upgrade_state nightcap_lantern_control nightcap_market_actors
nightcap_market_catalog nightcap_ornament_design nightcap_ornament_source nightcap_title_settings
nightcap_treasure_config nightcap_vigil_state nightcap_waypoints nightcap_zone_hunt_sources
nightcap_zone_hunt_state nightcap_zone_hunt_zones npc_emotes npc_faction npc_faction_entries
npc_scale_global_base npc_spells npc_spells_effects npc_spells_effects_entries npc_spells_entries
npc_types npc_types_tint object perl_event_export_settings pets pets_beastlord_data pets_equipmentset
pets_equipmentset_entries player_event_log_settings profanity_list rule_sets rule_values skill_caps
spawn2 spawn_conditions spawn_events spawnentry spawngroup spell_buckets spell_globals spells_new
start_zones starting_items task_activities tasks tasksets tradeskill_recipe tradeskill_recipe_entries
traps tribute_levels tributes variables veteran_reward_templates zone zone_points
""".split()
FILTERED = {
    'titles': 'char_id <= 0',
    'chatchannels': "owner='*System*' AND password=''",
    'spawn2_disabled': 'instance_id=0 AND spawn2_id=151562 AND disabled=1',
    'quest_globals': "charid=0 AND npcid=0 AND name IN ('nexus_dreadlands','amote','bmote')"
}
SPECIAL = 'nightcap_market_state'


def sql(db, query):
    assert db in (ORIGINAL, DEST)
    secret = 'db_backup_config' if db == ORIGINAL else 'single_backup'
    cmd = ['docker', 'exec', '-i', db, 'mariadb', '--defaults-extra-file=/run/secrets/'+secret,
           '--batch', '--skip-column-names', 'peq']
    result = sp.run(cmd, input=query.encode() if isinstance(query, str) else query,
                    capture_output=True, timeout=720)
    if result.returncode:
        errors = re.findall(rb'ERROR [0-9]+ [^:]+:', result.stderr)
        raise RuntimeError('MariaDB operation failed. Check the destination before any further action', errors[:1])
    return result.stdout.decode().strip()


def dump(*options):
    return sp.check_output(['docker','exec', ORIGINAL, 'mariadb-dump',
        '--defaults-extra-file=/run/secrets/db_backup_config','--single-transaction','--skip-lock-tables',
        '--skip-triggers','--hex-blob','--no-tablespaces','--skip-add-drop-table','--skip-add-locks',
        '--skip-comments', *options], timeout=360)


def counts(db, names, filtered=False):
    statements = []
    for name in names:
        assert re.fullmatch('[a-z0-9_]+', name)
        condition = FILTERED.get(name) if filtered else None
        statements.append(f"SELECT '{name}',COUNT(*) FROM `{name}`" +
                          (' WHERE '+condition if condition else '')+';')
    return {line.split()[0]:int(line.split()[1]) for line in sql(db,'\n'.join(statements)).splitlines()}


def checksums(db):
    query = 'CHECKSUM TABLE '+','.join('`'+name+'`' for name in CONTENT)+' EXTENDED;'
    result = dict(line.split() for line in sql(db, query).splitlines())
    assert len(result)==len(CONTENT) and 'NULL' not in result.values()
    return result


def verify():
    tables = set(sql(ORIGINAL, 'SHOW TABLES;').splitlines())
    assert len(tables)==298 and tables==set(sql(DEST,'SHOW TABLES;').splitlines())
    allowed = set(CONTENT) | set(FILTERED) | {SPECIAL}
    assert allowed <= tables and len(allowed)==len(CONTENT)+len(FILTERED)+1
    forbidden = tables-allowed
    totals = counts(DEST, sorted(tables))
    assert not any(totals[t] for t in forbidden), [t for t in forbidden if totals[t]]
    assert counts(ORIGINAL, sorted(allowed), True)=={t:totals[t] for t in allowed}
    original, target = checksums(ORIGINAL), checksums(DEST)
    assert original==target,[k for k in original if original[k]!=target.get(k)]
    assert sql(DEST,'SELECT epoch,rotated_at IS NULL FROM nightcap_market_state;')=='0\t1'
    assert sql(DEST,"SELECT COUNT(*) FROM information_schema.routines WHERE routine_schema='peq' AND routine_name IN ('nightcap_market_rotate','nightcap_market_refresh');")=='2'
    schema = sql(DEST,'SHOW CREATE TABLE character_multiclass;')
    assert all(x in schema for x in ['chk_nightcap_aa_paths','UNIQUE KEY `uq_character_id`','aa_class2','aa_class3'])
    return dict(tables=len(tables),empty_required=len(forbidden),full_checksums=len(original),
                content_rows=sum(totals.values()),filtered={t:totals[t] for t in FILTERED},
                checksum_sha256=hashlib.sha256(json.dumps(target, sort_keys=True).encode()).hexdigest())


def seed(migration):
    assert __debug__ and ORIGINAL != DEST
    assert not sql(DEST,'SHOW TABLES;')
    assert len(sql(ORIGINAL,'SHOW TABLES;').splitlines())==298
    assert sql(ORIGINAL,"SELECT COUNT(*) FROM information_schema.triggers WHERE trigger_schema='peq';")=='0'
    assert sql(ORIGINAL,"SELECT COUNT(*) FROM information_schema.routines WHERE routine_schema='peq';")=='2'
    ddl = re.sub(rb' AUTO_INCREMENT=[0-9]+',b'',dump('--no-data','--routines','peq'))
    assert b'INSERT INTO `character_data`' not in ddl and b'CREATE TABLE `character_multiclass`' in ddl
    sql(DEST,ddl)
    sql(DEST,migration)
    for start in range(0,len(CONTENT),12):
        batch = CONTENT[start:start+12]
        print('Content',start,batch[0],flush=True)
        sql(DEST,dump('--no-create-info','peq',*batch))
    for name,where in FILTERED.items():
        sql(DEST,dump('--no-create-info','--where='+where,'peq',name))
    policy = sql(ORIGINAL,'SELECT id,enabled,expansion,loot_multiplier,buy_cost_mod FROM nightcap_market_state;')
    assert re.fullmatch(r'1\t1\t\d+\t\d+\t\d+\.\d+',policy)
    sql(DEST,'INSERT INTO nightcap_market_state(id,enabled,expansion,loot_multiplier,buy_cost_mod) VALUES ('+
        policy.replace('\t',',')+');')
    return verify()
