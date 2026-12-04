"""Reviewed current boot/market preservation math; DB/save are injected by local operator."""

import datetime,hashlib,re

EXTRA_STATE = {'account','inventory','sharedbank','guild_bank','keyring','quest_globals',
               'timers','completed_tasks','instance_list','instance_list_player',
               'respawn_times','zone_state_spawns','guilds','guild_members','pets',
               'dynamic_zones','dynamic_zone_members','dynamic_zone_lockouts','data_buckets','spawn_condition_values','spawn2_disabled'}

def hashes(tables,database='peq'):
    assert all(re.fullmatch('[a-zA-Z_][a-zA-Z_0-9]*',t) for t in tables)
    result={t:sql('CHECKSUM TABLE `'+t+'` EXTENDED;',database).strip().split('\t')[-1] for t in sorted(tables)}
    assert all(v.isdigit() for v in result.values())
    return result

def state_tables():
    tables=sql('SHOW TABLES;').splitlines()
    return sorted(t for t in tables if (t.startswith(('character_','nightcap_','shared_task','completed_shared_task')) or t in EXTRA_STATE)
                  and t not in {'nightcap_market_state','nightcap_market_offers','nightcap_dungeon_state','nightcap_dungeon_spawns'})

def zone_rows(where=''):
    columns=[line.split('\t')[0] for line in sql('SHOW COLUMNS FROM zone_state_spawns;').splitlines()]
    assert all(re.fullmatch('[a-z_][a-z_0-9]*',c) for c in columns)
    expression='JSON_ARRAY('+','.join('`'+c+'`' for c in columns)+')'
    return sorted(sql('SELECT SHA2('+expression+',256) FROM zone_state_spawns '+where+';').splitlines())

def row_fingerprint(rows):
    return {'rows':len(rows),'sha256':hashlib.sha256('\n'.join(rows).encode()).hexdigest()}

def saved_state():
    return {**hashes(set(state_tables())-{'zone_state_spawns'}),'zone_state_spawns':row_fingerprint(zone_rows())}

def boot_state(before):
    # Model the exact retained world TTL deletion. Reject other cleanup candidates
    # and near-boundary timestamps rather than broadly ignoring cache/instance drift.
    assert sql("SELECT rule_value FROM rule_values WHERE ruleset_id=1 AND rule_name='Zone:StateSaveClearDays';").strip()=='7'
    invalid=sql("SELECT zone_id,instance_id FROM zone_state_spawns GROUP BY zone_id,instance_id HAVING COUNT(*)=SUM(CASE WHEN hp=0 AND mana=0 AND endurance=0 AND (loot_data IS NULL OR loot_data='') AND (entity_variables IS NULL OR entity_variables='') AND (buffs IS NULL OR buffs='') THEN 1 ELSE 0 END);")
    assert not invalid.strip(),'Invalid saved-state groups require explicit audit before boot'
    cutoff=int(sql('SELECT UNIX_TIMESTAMP(NOW() - INTERVAL 7 DAY);'))
    assert sql(f'SELECT COUNT(*) FROM zone_state_spawns WHERE UNIX_TIMESTAMP(created_at) BETWEEN {cutoff} AND {cutoff+600};').strip()=='0'
    where=f'WHERE UNIX_TIMESTAMP(created_at)<{cutoff}'
    assert sql('SELECT COUNT(*) FROM zone_state_spawns '+where+' AND is_corpse<>0;').strip()=='0','Expired corpse cache requires explicit audit'
    expired=zone_rows(where)
    retained=zone_rows(f'WHERE UNIX_TIMESTAMP(created_at)>={cutoff} OR created_at IS NULL')
    assert row_fingerprint(sorted(expired+retained))==before['zone_state_spawns']
    expected={**before,'zone_state_spawns':row_fingerprint(retained)}
    save('native-expiry.json',{'cutoff_epoch':cutoff,'expired_noncorpse_rows':len(expired),
         'expired_hashes':expired,'native_rule_days':7,'boundary_window_seconds':600})
    save('expected-boot-state.json',expected)
    return expected

def market():
    return sql('SELECT id,enabled,epoch,expansion,loot_multiplier,buy_cost_mod,rotated_at FROM nightcap_market_state;').strip().split('\t')

def verify_market(before, started):
    after = market()
    assert len(before) == len(after) == 7 and before[:2] == after[:2] == ['1', '1']
    assert int(after[2]) == int(before[2]) + 1 and before[3:6] == after[3:6]
    stamp = datetime.datetime.fromisoformat(after[6]).replace(tzinfo=datetime.timezone.utc)
    start = datetime.datetime.fromisoformat(started.replace('Z', '+00:00'))
    assert 0 <= (stamp - start).total_seconds() <= 60
    epoch = int(after[2])
    capacity = int(sql("SELECT COALESCE(SUM(IF(kind='find',1,2)),0) FROM nightcap_market_actors;"))
    count = int(sql('SELECT COUNT(*) FROM nightcap_market_offers;'))
    assert 0 <= count <= capacity
    assert sql('SELECT epoch,COUNT(*) FROM nightcap_market_offers GROUP BY epoch;').strip() == (f'{epoch}\t{count}' if count else '')
    invalid = sql(f"""SELECT COUNT(*) FROM nightcap_market_offers o
LEFT JOIN nightcap_market_actors a ON a.npc_id=o.npc_id LEFT JOIN nightcap_market_catalog c ON c.item_id=o.item_id LEFT JOIN items i ON i.id=o.item_id
WHERE a.npc_id IS NULL OR c.item_id IS NULL OR i.id IS NULL OR o.epoch<>{epoch} OR o.remaining<>1
OR o.zone_id<>a.zone_id OR o.kind<>a.kind OR o.price_cp<=0
OR o.price_cp<>CASE o.kind WHEN 'find' THEN c.find_cp WHEN 'sell' THEN c.sell_cp ELSE c.buy_cp END
OR c.pool<>IF(o.kind='find','find','tunnel') OR c.min_expansion>{int(after[3])} OR (c.max_expansion>=0 AND c.max_expansion<{int(after[3])})
OR i.nodrop=0 OR i.norent=0 OR i.stackable<>0 OR i.maxcharges<>0 OR i.itemclass<>0 OR i.questitemflag<>0 OR i.attuneable<>0
OR c.buy_cp>=c.sell_cp OR c.buy_cp>=c.find_cp
OR EXISTS(SELECT 1 FROM merchantlist m JOIN npc_types n ON n.merchant_id=m.merchantid WHERE m.item=o.item_id AND n.id=o.npc_id);
SELECT COUNT(*) FROM (SELECT npc_id,kind,COUNT(*) n FROM nightcap_market_offers GROUP BY npc_id,kind HAVING n>IF(kind='find',1,2)) x;
SELECT COUNT(*) FROM (SELECT item_id,kind,COUNT(*) n FROM nightcap_market_offers GROUP BY item_id,kind HAVING n>IF(kind='sell',3,2)) x;""").splitlines()
    assert invalid == ['0', '0', '0']
    # The retained procedure skips a slot when its eligible pool is exhausted.
    # Authenticate every present offer and enforce capacities, not mandatory fill.
    return {'before': before, 'after': after, 'offers': count, 'capacity': capacity}

IGNORED_NEW_TABLES={'nightcap_lantern_runs', 'nightcap_lantern_memorials', 'nightcap_epic05_state', 'nightcap_lantern_slots', 'nightcap_lantern_control', 'nightcap_lantern_refits', 'nightcap_lantern_members', 'nightcap_epic05_control'}

def saved():return {k:v for k,v in saved_state().items() if k not in IGNORED_NEW_TABLES}
