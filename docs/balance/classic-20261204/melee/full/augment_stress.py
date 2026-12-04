"""Later-progression sustain stress: current augments, no tested boss rewards."""
import copy
import gzip
import hashlib
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent;BASE=HERE.parents[1];ROOT=BASE.parents[2]
sys.path.insert(0,str(BASE))
import item_policy as policy
from equipment_paths_review import query

def main():
    data=json.loads(gzip.decompress((BASE/'production.json.gz').read_bytes()))
    captured=json.loads(gzip.decompress((HERE/'augment-routes.json.gz').read_bytes()))
    zones={r['short_name']:r for r in captured['zones'] if r['version']==0}
    enabled={r['flag_name'] for r in captured['content_flags'] if r['enabled']}
    routes=captured['routes']
    exclusions=[{'item':r['item'],'npc':r['npc'],'reason':policy.route_reason(r,zones,enabled)} for r in routes]
    routes=[r for r in routes if policy.route_reason(r,zones,enabled) is None]
    assert {r['item'] for r in routes}=={51904,80382,11602},exclusions
    assert not any(r['npc']==32040 for r in routes),'Tested boss reward in stress input'
    recipes=query('SELECT JSON_OBJECT(\'recipe\',r.id,\'enabled\',r.enabled,\'item\',e.item_id,\'component\',e.componentcount,\'success\',e.successcount) FROM tradeskill_recipe r JOIN tradeskill_recipe_entries e ON e.recipe_id=r.id WHERE r.id IN (SELECT recipe_id FROM tradeskill_recipe_entries WHERE item_id=9607 AND successcount>0)')
    assert any(r['item']==11602 and r['component']>0 and r['enabled'] for r in recipes)
    assert any(r['item']==9607 and r['success']>0 and r['enabled'] for r in recipes)
    raid=json.loads((ROOT/'config/classic-raid-augments.json').read_bytes())
    pearl=next(r for r in raid if r['id']==963200);assert all(s[1]!=32040 for s in pearl['sources'])
    augs={r['id']:r for r in map(json.loads,(BASE/'augments.jsonl').read_text().splitlines())}
    items={r['id']:r for r in data['items']}
    items.update({r['id']:r for r in json.loads(gzip.decompress((BASE/'equipment-paths.json.gz').read_bytes()))['items']})
    cases=json.loads(gzip.decompress((HERE/'cases.json.gz').read_bytes()))
    cases=[copy.deepcopy(c) for c in cases if c['id'].startswith('war-pal-mnk-npc32040-') and c['aa_requested_budget']==200]
    assert len(cases)==20
    for c in cases:
        assert dict(c['input']['rules'])['Items:DisableLore']=='true'
        c['id']='later-augment-stress-'+c['id'];c['scope']='Later progression: Vox-derived healing augments and existing Classic stock augments; excludes Nagafen rewards'
        for host in c['input']['builds'][0]['equipment']:
            row=items[host['id']];slot=host['slot'];used=set()
            for socket in range(6):
                kind=row[f'augslot{socket+1}type']
                options=[augs[i] for i in (609607,651904,680382,963200) if augs[i]['slots']&(1<<slot) and augs[i]['augtype']&(1<<(kind-1))] if kind in (7,22) else []
                if kind==22:options=[a for a in options if a['id']==963200 and slot==17 and row['slots']==1<<17]
                elif kind==7:
                    preferred=[a for a in options if a['id']==609607]
                    options=preferred or [a for a in options if not a['augrestrict']]
                options=[a for a in options if a['id'] not in used]
                if not options:continue
                chosen=max(options,key=lambda a:(a['healamt'],a['mana'],a['hp'],-a['id']))
                assert chosen['races']&1 and chosen['classes']&sum(1<<(cl-1) for cl in (1,3,7)) and chosen['reqlevel']<=50 and not chosen['deity']
                host['augments'].append(dict(socket=socket,id=chosen['id']));used.add(chosen['id'])
    (HERE/'augment-stress-cases.json.gz').write_bytes(gzip.compress(json.dumps(cases,separators=(',',':')).encode(),mtime=0))
    proof=dict(route_capture_utc=captured['captured_utc'],scope=cases[0]['scope'],routes=routes,healing_recipe=recipes,pearl=pearl,
               current_augment_sha256=hashlib.sha256((BASE/'augments.jsonl').read_bytes()).hexdigest(),cases=len(cases))
    (HERE/'augment-stress-provenance.json').write_text(json.dumps(proof,indent=2)+'\n')
    print(json.dumps({'cases':len(cases),'augments_per_case':len([a for h in cases[0]['input']['builds'][0]['equipment'] for a in h['augments']])}))

if __name__=='__main__':main()
