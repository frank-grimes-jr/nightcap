"""Supply links for the player library. Keep raw spawn and loot data private."""
from collections import defaultdict
from loot_model import matching_globals, quality_outputs, rules_for


def spell_routes(raw, spells, definitions, materials):
    """Attach single-output casts only when all components have a public name."""
    casts = defaultdict(list)
    for row in raw.get('craft_spells', ()):
        key = row['effect_base_value1']
        if key not in materials or row['id'] not in spells:
            continue
        inputs = [[row[f'components{i}'], max(1, row[f'component_counts{i}'])] for i in range(1,5)
                  if row[f'components{i}'] > 0]
        if inputs and all(k in definitions and k != key for k, _ in inputs):
            casts[key].append([row['id'], inputs])
    return casts


def gather_sources(raw, allowed, names, wanted):
    result = defaultdict(set)
    for name, field, action in [('ground','item','Pick up'), ('forage','Itemid','Forage'),
                                ('fishing','Itemid','Fish')]:
        for row in raw.get(name, ()):
            zone = names.get(row['zoneid'], '' if row['zoneid'] == 0 else None)
            if zone is not None and row[field] in wanted and allowed(row):
                result[row[field]].add((action, zone))
    return result


def farm_sources(raw, allowed, zones, npcs, wanted, definitions, cap):
    """Possible NPC / zone pairs, without estimating drop rates or player eligibility.

    Loot Finder intentionally focuses on equipment. Check direct and global
    material drops here under the same native era, level and multiplier gates.
    """
    results = defaultdict(set)
    if not raw.get('entries'):
        return results
    drops = {r['id'] for r in raw['drops'] if allowed(r, False)}
    tables = {r['id'] for r in raw['tables'] if allowed(r, False)}
    pools, links = defaultdict(list), defaultdict(list)
    for e in raw['entries']:
        if (e['item_id'] in wanted and e['lootdrop_id'] in drops and e['chance'] > 0 and
                e['trivial_min_level'] <= cap and allowed(e, False)):
            pools[e['lootdrop_id']].append(e)
    for link in raw['links']:
        if (link['loottable_id'] in tables and link['lootdrop_id'] in pools and
                link['probability'] > 0 and link['multiplier'] > 0):
            links[link['loottable_id']].append(link)
    blocked = {x['id'] for x in raw['no_combat']}
    actors = {a['id']:a for a in raw['npcs']}
    regions = {z['short_name']:z for z in raw['zones'] if z['short_name'] in zones}
    rules = {k:rules_for(raw,z) for k,z in regions.items()}
    for npc in npcs:
        ident = npc['id']
        if ident in blocked:
            continue
        actor = actors[ident]
        for zone in npc['zones']:
            if rules[zone]['Zone:GlobalLootMultiplier'] <= 0:
                continue
            tiers = [rules[zone]['Zone:LootTier'+k+'Chance'] for k in ('Rare','Epic','Legendary')]
            for level in range(npc['level'],npc['high']+1):
                globals_ = matching_globals(raw['global_loot'], actor, regions[zone], allowed, level)
                for table in [actor['loottable_id'], *globals_]:
                    for link in links.get(table, ()):
                        for e in pools[link['lootdrop_id']]:
                            if (e['npc_min_level'] > level or (e['npc_max_level'] and level > e['npc_max_level'])
                                    or (e['trivial_max_level'] and level > e['trivial_max_level'])
                                    or not (link['droplimit'] or link['mindrop'] or e['multiplier'] > 0)):
                                continue
                            key = e['item_id']
                            if key in quality_outputs(definitions[key],definitions,tiers):
                                results[key].add((ident,zone))
    return results
