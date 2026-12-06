"""Verify canonical fast-heal acquisition through the existing class merchants."""
import argparse
import hashlib
import json
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]
CLASSES='WAR CLR PAL RNG SHD DRU MNK BRD ROG SHM NEC WIZ MAG ENC BST BER'.split()

def ungated(row, expansion=0):
    return (row['min_expansion'] in (-1, expansion) or 0<=row['min_expansion']<=expansion) and (row['max_expansion']==-1 or row['max_expansion']>=expansion) and not row.get('content_flags') and not row.get('content_flags_disabled')

def verify(data, catalog):
    levels={int(i):list(map(int,v.split(','))) for i,v in re.findall(r'\{(\d+), \{([\d,]+)\}\}',catalog)}
    assert len(levels)>10000, 'Incomplete original class catalog'
    spells={s['id']:s for s in data['spells']}
    scrolls={s['id']:s for s in data['scrolls']}
    result=[]
    for ident, ranks in levels.items():
        spell=spells.get(ident)
        if not spell or spell['IsDiscipline'] or not spell['goodEffect'] or spell['buffduration']!=0 or spell['buffdurationformula']!=0 or not 0<spell['cast_time']<=2500:
            continue
        if spell['targettype']!=5 or not any(spell[f'effectid{n}']==0 and spell[f'effect_base_value{n}']>0 for n in range(1,13)):
            continue
        for c,level in enumerate(ranks,1):
            if not 1<=level<=50:continue
            merchant=99299+c
            listings=[m for m in data['merchants'] if m['merchantid']==merchant and m['item'] in scrolls and scrolls[m['item']]['itemtype']==20 and scrolls[m['item']]['classes']&(1<<(c-1)) and scrolls[m['item']]['scrolleffect']==ident and ungated(m) and m['min_status']==0 and m['max_status']>=0 and m['probability']==100 and not m['bucket_name'] and m['level_required']<=level and m['faction_required']<=-100 and m['classes_required']&(1<<(c-1))]
            npcs=[n for n in data['npcs'] if n['merchant_id']==merchant]
            entries=[e for e in data['spawnentry'] if e['npcID'] in {n['id'] for n in npcs} and ungated(e) and e['chance']==100 and e['min_time']==0 and e['max_time']==0]
            spawns=[s for s in data['spawn2'] if s['spawngroupID'] in {e['spawngroupID'] for e in entries} and ungated(s) and s['version']==0 and s['_condition']==0 and s['zone']=='ecommons']
            assert listings and spawns, (CLASSES[c-1],ident,spell['name'],'no unconditional ecommons class-vendor path')
            result.append(dict(class_name=CLASSES[c-1],spell=ident,name=spell['name'],level=level,cast_ms=spell['cast_time'],scrolls=sorted({m['item'] for m in listings}),merchant=merchant,spawn_ids=sorted(s['id'] for s in spawns)))
    assert result, 'No fast-heal rows checked'
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--local',type=Path,required=True);p.add_argument('--production',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();local=json.loads(a.local.read_bytes());production=json.loads(a.production.read_bytes())
    catalog=(ROOT/'server-mods/code/common/spell_class_catalog.h').read_text()
    result=verify(production['data'],catalog)
    assert verify(local['data'],catalog)==result, 'Fast-heal acquisition differs between environments'
    differences=[]
    for table in local['data']:
        assert len(local['data'][table])==len(production['data'][table]), table
        for left,right in zip(local['data'][table],production['data'][table]):
            if left!=right:differences.append(dict(table=table,local=left,production=right))
    report=dict(status='PASS',scope='Static canonical class and live acquisition-path verification, not in-game purchase/casting acceptance',local_sha256=hashlib.sha256(a.local.read_bytes()).hexdigest(),production_sha256=hashlib.sha256(a.production.read_bytes()).hexdigest(),catalog_sha256=hashlib.sha256((ROOT/'server-mods/code/common/spell_class_catalog.h').read_bytes()).hexdigest(),rows=result,environment_differences=differences,gameplay_mutations=0)
    a.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(dict(status='PASS',class_spell_pairs=len(result),unique_spells=sorted({r['spell'] for r in result}))))

if __name__=='__main__':main()
