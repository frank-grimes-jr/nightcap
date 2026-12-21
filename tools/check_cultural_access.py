"""Build a compact route witness from the frozen Kunark acquisition audit.

Pass the private audit directory containing base, supply and the raw capture.
Replay does not require private data or a connection. The full graph, including
unrelated recipes, is checked before extracting a single route per ingredient.
"""
import sys
from contextlib import chdir
from cultural_access import *


def verify(data,p):
    source = {int(k) for k in data['sources']}
    crafts = {int(k):v[2] for k,v in data['intermediates'].items()}
    recipes = data['finals']
    require(len(recipes)==1041,'finals')
    require({(x['recipe_id'],x['ascended_item_id']) for x in CATALOG}==
            {(r,i) for r,i,_,_ in recipes},'catalog')
    stations=set(map(int,data['stations']))
    require(not source.intersection({KIT,92873,22566,22568,22095,22096,23964}),'later supply')
    require(data['sources'][str(BLOOD)][0]=='drop' and 'burningwood' in data['sources'][str(BLOOD)][1],'blood')
    require(not source.intersection(k for _,k,*_ in definitions()),'unearned component')
    for r in p['recipes']:
        key=r[0]
        sub=[row for row in p['entries'] if row[1]==key]
        inputs=[v[2] for v in sub if v[5]]
        tools=[v[2] for v in sub if v[7]]
        results=[v[2] for v in sub if v[3] and not v[5]]
        require(r[11:14]==[1,1,-1] and set(tools)<=stations and tools,'forge or era')
        require(BLOOD in inputs and len(inputs)==len(set(inputs))==5 and len(results)==1,'subcombine')
        require(results[0] not in crafts,'duplicate output')
        crafts[results[0]]=inputs
    def reach(banned):
        seen=source-set(banned)
        while True:
            last=len(seen)
            seen.update(k for k,deps in crafts.items() if k not in banned and set(deps)<=seen)
            if len(seen)==last:break
        return {(r,i) for r,i,st,inputs in recipes if st in stations|seen and set(inputs)<=seen}
    all_items=reach(set())
    require(len(all_items)==1041 and len({k for r,k in all_items})==944,'incomplete')
    # Sarnak Blood also occurs in existing cultural inputs. Only removing the
    # fourteen new products recovers the old graph exactly.
    before=reach({k for _,k,*_ in definitions()})
    old={k for _,k in before}
    require(len(before)==542 and len(old)==467 and 623414 in old and 623884 not in old,'prior reach')
    require(not ({623884,623887}&{k for _,k in reach({BLOOD})}),'blood bypass')
    require(len({i for _,i in reach({KIT})})==847,'kit control')
    require(len({i for _,i in reach({23964})})==933,'scales control')
    require(len({i for _,i in reach({23853})})==836,'rings control')
    return old


def capture(path,live=False):
    sys.path.insert(0,str(path.resolve()))
    with chdir(path):
        import supply as a
    p=json.loads((DOC/'plan.json').read_bytes())
    prior=set(a.src)
    def catalog():
        return {(r['recipe_id'],r['ascended_item_id']) for r in CATALOG if a.ok(r['recipe_id'])}
    before=catalog()
    if not live:
        for row in p['recipes']:
            rid=row[0]
            require(rid not in a.recipes,'replay')
            a.recipes[rid]=dict(zip(p['columns'][RECIPE],row))
        for _,rid,k,ok,fail,qty,salvage,tool in p['entries']:
            if qty:a.parts[rid].append(k)
            if tool:a.tools[rid].append(k)
            if ok:a.made[rid].append(k);a.ways[k].append(rid)
        a.fill()
        require(set(a.src)-prior==((set(a.c)-prior)|{k for _,k,*_ in definitions()}|{22092,24272}),'unrelated unlock')
    require(len(catalog())==1041 and sum(bool(a.available_routes(i)) for i in a.c)==944,'failed access')
    if live:
        require(len(before)==1041,'new recipe path unavailable')
        require({k for k in a.c if a.m[k]['augslot3type']==22}==set(map(int,p['chests'])),'live sockets')
        print('Verified 1041 successful paths, 944 outputs and 41 sockets')
        return
    sources={}
    intermediate={}
    stations={}
    finals=[]
    def visit(k):
        if k in sources or k in intermediate:return
        kind,how,parts=a.src[k]
        if not parts:
            require(kind in ('drop','merchant','ground','fishing','forage','spell hub'),'unexpected leaf')
            sources[k]=[kind,how]
        else:
            intermediate[k]=[kind,how,list(parts)]
            for i in parts:visit(i)
    for rid,k,trivial,forges,inputs,hammer in definitions():
        require(a.ok(rid) and k in a.made[rid],'missing subcombine')
        for t in forges:stations[t]=a.available[t]
        for i in inputs:visit(i)
    for row in sorted(CATALOG,key=lambda r:r['recipe_id']):
        rid=row['recipe_id']
        tool,kit=next(a.stations(rid))
        if kit:visit(kit[0])
        else:stations[tool]=a.available[tool]
        for i in a.parts[rid]:visit(i)
        finals.append([rid,row['ascended_item_id'],tool,a.parts[rid]])
    for _,k,*_ in definitions():intermediate.pop(k,None)
    data=dict(captured=a.d['captured_at'],inputs={s:digest((path/s).read_bytes()) for s in
              ['raw.json.gz','routes.json','supplies.json','base.py','routes.py','supply.py','loot_model.py']},
              stations=stations,sources=sources,intermediates=intermediate,finals=finals)
    data=json.loads(json.dumps(data))
    require(verify(data,p)=={k for r,k in before},'graph does not replay')
    # Use one short row per witness. Counts are available from the unchanged
    # recipe entries. Only presence of each material matters to reachability.
    text=json.dumps(data,sort_keys=True,separators=(',',':')).replace('],[','],\n[').replace('],"','],\n"')
    (DOC/'routes.json').write_bytes((text+'\n').encode())
    print('Full graph and compact witness agree',len(before),len(catalog()),len(sources),len(intermediate))


if __name__=='__main__':
    capture(Path(sys.argv[1]),'--live' in sys.argv)
