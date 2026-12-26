"""Public projections for one coherent, locally searchable catalog."""
from collections import Counter, defaultdict
from datetime import datetime
import re
from loot_model import DRAGONS, TRIGGERS, content_passes
from library_capture import STATS
from craft_sources import farm_sources, gather_sources, spell_routes

# No public SQL surface. Only these kinds and their explicitly selected values leave this module.
SKILLS = {55:'Fishing', 56:'Poison', 57:'Tinkering', 58:'Research', 59:'Alchemy',
          60:'Baking', 61:'Tailoring', 63:'Smithing', 64:'Fletching', 65:'Brewing',
          68:'Jewelcraft', 69:'Pottery'}
STATIONS = {9:'Medicine Bag', 10:'Toolbox', 12:'Mortar', 14:'Mixing Bowl',
            15:'Oven', 16:'Sewing Kit', 17:'Forge', 18:'Fletching Kit', 19:'Brew Barrel',
            20:'Jeweler’s Kit', 21:'Pottery Wheel', 22:'Kiln', 46:'Tackle Box', 31:'Felwithe forge', 32:'Neriak forge',
            24:'Wizard’s Lexicon', 25:'Magician’s Lexicon', 26:'Necromancer’s Lexicon', 27:'Enchanter’s Lexicon',
            48:'Fier’Dal forge', 49:'Vale forge',
            33:'Oggok forge', 34:'Kaladim forge', 36:'Halas forge', 38:'Cabilis forge',
            39:'Freeport Forge', 40:'Royal Qeynos Forge', 47:'Grobb forge', 50:'Erudite forge'}
KINDS = ('item', 'recipe', 'npc', 'spell')
REVIEWED_ERAS = (0, 1, 2)
PRIVATE = re.compile(r'\b(?:GM|guide only|test|debug|unused|placeholder|invisible man|do not use)\b|^(\*|!|~|#?_)', re.I)


def public_name(row):
    value = (row.get('name') or '').strip().lstrip('#').replace('_', ' ').strip()
    return value if (1 <= len(value) <= 180 and not PRIVATE.search(value)
                     and not any(c in value for c in '<>\r\n') and any(c.isalpha() for c in value)) else ''


def project(raw, loot, seed):
    """Do not import the broad spell columns, raw rows, internal flags or coordinates."""
    era = raw['era']
    if seed.get('schema') != 1 or era != loot.get('era') or era not in REVIEWED_ERAS or loot.get('schema') != 1:
        raise ValueError('Review expansion or input schema before indexing')
    cap = int(loot['max_level'])
    if not 1 <= cap <= 60:
        raise ValueError('Unsupported level cap')
    active = {f['flag_name'] for f in raw['flags'] if f['enabled']}
    inactive = {f['flag_name'] for f in raw['flags'] if not f['enabled']}

    def allowed(row, sql=True):
        return content_passes(row, era, active, inactive, sql=sql)

    zones = {z['short_name']:z['long_name'] for z in raw['zones']
             if not z['min_status'] and z['expansion'] <= era and allowed(z)}
    disabled = {s['spawn2_id'] for s in raw['disabled_spawns'] if s['disabled']}
    zone_names = {z['zoneidnumber']:z['short_name'] for z in raw['zones']
                  if z['short_name'] in zones and 'zoneidnumber' in z}
    conditions = {(r['zone'],r['id']):r['value'] for key in ('conditions','saved') for r in raw.get(key,())}
    groups = defaultdict(set)
    for s in raw['spawns']:
        if s['zone'] in zones and s['version'] in (0,-1) and s['id'] not in disabled and allowed(s):
            flag = s.get('_condition',0)
            value = conditions.get((s['zone'],flag),0)
            if not flag or value >= s['cond_value']:
                groups[s['spawngroupID']].add((s['zone'], value if flag else None))
    areas = defaultdict(set)
    for r in raw['spawn_entries']:
        if r['chance'] > 0 and allowed(r):
            for zone, value in groups.get(r['spawngroupID'], ()):
                if value is None or not r.get('condition_value_filter') or value == r['condition_value_filter']:
                    areas[r['npcID']].add(zone)
    # Include only scripted dragons already resolved by the public loot model.
    dragons = {int(k):v for k,v in loot.get('dragons',{}).items() if int(k) in DRAGONS}
    for ident in dragons.keys() & TRIGGERS.keys():
        areas[ident].update(z['short_name'] for z in raw['zones']
                            if z['short_name'] in zones and z['zoneidnumber']==DRAGONS[ident][0])
    npcs, vendors = [], defaultdict(set)
    for n in raw['npcs']:
        ident = n['id']
        if not areas.get(ident) or n['untargetable'] or not public_name(n):
            continue
        if re.search(r'trigger$|^safetynet$|^controller$', public_name(n), re.I):
            continue
        npcs.append(dict(id=ident, name=public_name(n), level=n['level'],
                         high=max(n['level'],n['maxlevel']), zones=sorted(areas[ident])))
        if ident in dragons:
            npcs[-1]['dragon'] = True
            npcs[-1]['name'] = public_name({'name':dragons[ident]}) or npcs[-1]['name']
        if n['merchant_id']:
            vendors[n['merchant_id']].add(ident)

    spells = {}
    for s in raw['spells']:
        pairs = [[c, level] for c, level in seed['levels'].get(str(s['id']), []) if level <= cap]
        if pairs and public_name(s):
            spells[s['id']] = dict(id=s['id'], name=public_name(s), levels=pairs,
                                   mana=s['mana'], cast=s['cast_time'], reuse=s['recast_time'], distance=s['range'])

    definitions = {r['id']:r for r in raw['items'] if not r['minstatus'] and public_name(r)}
    stock = defaultdict(set)
    for m in raw['merchants']:
        if (m['item'] in definitions and m['level_required'] <= cap and m['probability'] > 0
                and allowed(m) and m['merchantid'] in vendors):
            stock[m['item']].update(vendors[m['merchantid']])
    places = defaultdict(set)
    for obj in raw.get('stations',()):
        if obj['zoneid'] in zone_names and allowed(obj):
            places[obj['type']].add(zone_names[obj['zoneid']])
    materials = set()
    parts = defaultdict(list)
    for row in raw['parts']:
        parts[row['recipe_id']].append(row)
    recipes, used, grades = [], set(stock), {}
    cultural = seed['cultural']
    for r in raw['recipes']:
        if r['quest'] or not allowed(r) or not public_name(r) or r['tradeskill'] not in SKILLS:
            continue
        rows = parts[r['id']]
        inputs = [[x['item_id'],x['componentcount']] for x in rows if x['componentcount']]
        products = [[x['item_id'],x['successcount']] for x in rows if x['successcount'] and not x['componentcount']]
        containers = [x['item_id'] for x in rows if x['iscontainer']]
        ids = {k for k,_ in inputs+products} | {i for i in containers if i > 100}
        if not inputs or not products or not ids <= definitions.keys():
            continue
        stations = [public_name(definitions[i]) if i > 100 else STATIONS.get(i, 'Container type '+str(i))
                    for i in containers]
        expected = cultural.get(str(r['id']))
        if expected:
            if [expected,1] not in products:
                raise ValueError('Cultural output differs from release')
            grades[expected] = min(grades.get(expected, r['trivial']), r['trivial'])
        used.update(ids)
        recipes.append(dict(id=r['id'], name=public_name(r), skill=SKILLS[r['tradeskill']],
                            trivial=r['trivial'], inputs=inputs, outputs=products, stations=stations,
                            required=r['skillneeded'], learn=bool(r['must_learn'])))
        materials.update(k for k,_ in inputs)
        returns = [[x['item_id'],min(x['successcount'],x['componentcount'])] for x in rows
                   if x['componentcount'] and x['successcount']]
        if returns:
            recipes[-1]['returns'] = returns
        if any(k > 100 for k in containers):
            recipes[-1]['kits'] = [k for k in containers if k > 100]
            materials.update(recipes[-1]['kits'])
        locations = {str(i):sorted(places[k]) for i,k in enumerate(containers) if k in places}
        if locations:
            recipes[-1]['places'] = locations

    casts = spell_routes(raw, spells, definitions, materials)
    for paths in casts.values():
        for _, reagents in paths:
            materials.update(k for k,_ in reagents)
    used.update(materials)
    farm = farm_sources(raw, allowed, zones, npcs, materials, definitions, cap)
    gather = gather_sources(raw, allowed, zone_names, materials)
    drop_items = {r['id']:r for r in loot['items'] if public_name(r)}
    fits = {v['id']:v for v in raw.get('fits',())}
    rewards = {}
    for key in seed.get('rewards',()):
        v = fits.get(key)
        if v is None:
            raise ValueError('Missing reviewed reward '+str(key))
        # Zero masks withhold incompatible or level-gated definitions.
        mask = v['augtype'] if v['augrestrict'] in (0,1) and v['reqlevel'] <= cap else 0
        rewards[str(key)] = [mask, v['slots'], v['classes']]
    items = []
    for key in sorted(used | drop_items.keys()):
        x = definitions.get(key) or drop_items[key]
        item = dict(id=key, name=public_name(x))
        for field in ['classes','slots','reqlevel','hp','mana','ac','damage','delay']:
            if x.get(field):
                item[field] = x[field]
        extra = {k:x[k] for k in STATS.split() if x.get(k)}
        if extra:
            item['stats'] = extra
        if key in drop_items:
            item['drops'] = True
            item['zones'] = drop_items[key]['zones']
        if key in farm:
            item['farm'] = sorted(farm[key])
        if key in gather:
            item['gather'] = sorted(gather[key])
        if key in casts:
            item['casts'] = casts[key]
        fit = fits.get(key, x)
        if fit.get('augtype') and fit['augrestrict'] in (0,1) and fit.get('reqlevel',0) <= cap:
            item['augment'] = fit['augtype']
            item['slots'] = fit['slots']
            item['classes'] = fit['classes']
        if key in stock:
            item['vendors'] = sorted(stock[key])
        if x.get('scrolleffect') in spells:
            item['spell'] = x['scrolleffect']
        if key in definitions:
            item['sockets'] = [x[f'augslot{i}type'] for i in range(1,7)
                               if x[f'augslot{i}visible'] and x[f'augslot{i}type']]
        if key in grades:
            item['grade'] = ('Mastercrafted' if grades[key] >= 275 else
                             'Imbued' if x['deity'] or 621191 <= key <= 621202 else 'Basic')
            item['faith'] = seed['deities'][str(x['deity'])] if x['deity'] else 'Unrestricted'
        items.append(item)

    looks = [[v['id'],public_name(v),v['slots']] for v in raw.get('ornaments',())
             if v['slots'] and public_name(v)]
    return dict(schema=1, rewardFits=rewards, ornaments=looks, captured=raw['captured_at'], lootCaptured=loot['captured_at'], era=era,
                zones=zones, item=items, recipe=recipes, npc=npcs, spell=list(spells.values()))


def validate(doc, previous=None):
    if doc.get('era') not in REVIEWED_ERAS:
        raise ValueError('Review expansion before publication')
    if doc.get('schema') != 1:
        raise ValueError('Unknown library schema')
    at = datetime.fromisoformat(doc['captured'])
    loot = datetime.fromisoformat(doc['lootCaptured'])
    if not at.tzinfo or not loot.tzinfo or abs((at-loot).total_seconds()) > 7200:
        raise ValueError('Stale or undated Loot Finder index')
    if previous and at <= datetime.fromisoformat(previous['captured']):
        raise ValueError('Refusing an older capture')
    for key, minimum in zip(KINDS, (5000, 1000, 1000, 500)):
        rows = doc[key]
        if (not minimum <= len(rows) <= 120000 or
                previous and len(rows) < .8*len(previous[key]) or
                len(rows) != len({v['id'] for v in rows}) or
                any(type(v['id']) is not int or v['id'] <= 0 or not v['name'] for v in rows)):
            raise ValueError('Incomplete '+key+' projection')
    if doc['era'] in (1, 2):
        # Protect useful coverage across upgrades, including the first reader
        # upgrade from a library without ingredient links.
        keys = {x['id']:x for x in doc['item']}
        for field,minimum in [('farm',800),('gather',100),('casts',20),('augment',10)]:
            if sum(bool(v.get(field)) for v in keys.values()) < minimum:
                raise ValueError('Missing material or augment links: '+field)
        if len(doc.get('rewardFits',{})) != 500:
            raise ValueError('Incomplete augment compatibility list')
        if len(doc.get('ornaments',()))<9000:
            raise ValueError('Incomplete armor ornament list')
        if not all(keys.get(k,{}).get(field) for k,field in
                   [(22519,'farm'),(10440,'casts'),(22549,'casts'),(10489,'vendors')]):
            raise ValueError('Missing cultural supplies')
        armor = [v for v in doc['item'] if v.get('grade')]
        if Counter(x['grade'] for x in armor) != dict(Basic=223, Imbued=236, Mastercrafted=485):
            raise ValueError('Unexpected cultural grade coverage')
        armor_ids = {v['id'] for v in armor}
        crafts = [r for r in doc['recipe'] if any(k in armor_ids for k,n in r['outputs'])]
        if len(crafts) != 1041 or any(v.get('reqlevel') for v in armor):
            raise ValueError('Review cultural recipe coverage or level guidance')
        if sum(22 in x.get('sockets',[]) for x in armor if x['grade']=='Mastercrafted')!=41:
            raise ValueError('Missing released cultural armor or trophy sockets')
        if not set(range(31500,31514)) <= {r['id'] for r in doc['recipe']}:
            raise ValueError('Missing Kunark supplies')
