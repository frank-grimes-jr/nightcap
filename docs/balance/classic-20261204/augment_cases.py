"""Current raid hosts with existing augments; no reward definition changes."""
import copy,gzip,json
from pathlib import Path
HERE=Path(__file__).resolve().parent

def main():
    baseline=json.loads((HERE/'baseline-input.json').read_bytes())
    profiles=json.loads((HERE/'profiles.json').read_bytes())
    items={r['id']:r for r in json.loads(gzip.decompress((HERE/'production.json.gz').read_bytes()))['items']}
    augs={r['id']:r for r in map(json.loads,(HERE/'augments.jsonl').read_text().splitlines())}
    assert dict(baseline['rules'])['Items:DisableLore']=='true'
    out={**baseline,'cases':[],'offense_cases':[],'defense_cases':[]}
    out['scope']='Current stock raid hosts with unchanged previously released Classic augments. Live DisableLore permits repeated ordinary augments; chest raid reward remains one. Native socket/restriction gates are mandatory.'
    receipts=[]
    for p in profiles:
        if p['stage']!='raid' or p['role']!='healer':continue
        for variant in ('plain','healing','dodging'):
            slots=copy.deepcopy(p['slots']);assigned=[]
            if variant!='plain':
                for slot,ident,sockets in slots:
                    host=items[ident]
                    sockets.extend([0]*6)
                    for index in range(6):
                        kind=host[f'augslot{index+1}type']
                        if kind not in (7,22):continue
                        candidates=[a for a in augs.values() if a['augtype']&(1<<(kind-1)) and a['slots']&(1<<slot)
                            and a['reqlevel']<=p['level'] and not a['deity']
                            and a['races']&1 and a['classes']&sum(1<<(c-1) for c in p['classes'])]
                        if kind==22:
                            candidates=[a for a in candidates if a['id']==963200 and slot==17 and host['slots']==1<<17]
                        else:
                            special=609607 if variant=='healing' else 609602
                            chosen=[a for a in candidates if a['id']==special]
                            candidates=chosen or [a for a in candidates if a['augrestrict']==0]
                        candidates=[a for a in candidates if a['id'] not in sockets]
                        if not candidates:continue
                        chosen=max(candidates,key=lambda a:(a['healamt'],a['mana'],a['hp'],-a['id']))
                        sockets[index]=chosen['id'];assigned.append(dict(slot=slot,host=ident,socket=index,augment=chosen['id']))
                    while sockets and not sockets[-1]:sockets.pop()
            raw={f:sum(augs[a][f] for _,_,ss in slots for a in ss if a) for f in ('hp','mana','healamt','spelldmg','heroic_str','heroic_wis')}
            receipts.append(dict(profile=p['id'],variant=variant,assigned=assigned,augment_totals=raw))
            for c in baseline['cases']:
                if c['character_id']!=p['character_id']:continue
                for pressure in (1,3):
                    out['cases'].append({**c,'id':f'aug-{variant}-{pressure}-'+c['id'],'slots':slots,'attackers':pressure,'exact_sockets':True})
    (HERE/'augment-input.json').write_text(json.dumps(out,indent=2)+'\n')
    (HERE/'augment-loadouts.json').write_text(json.dumps(receipts,indent=2)+'\n')
    print(json.dumps({'cases':len(out['cases']),'loadouts':len(receipts),'palwar':receipts[:3]}))

if __name__=='__main__':main()
