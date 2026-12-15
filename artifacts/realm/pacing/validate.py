from pathlib import Path
p=Path('docs/qa/kunark/check_pacing.py')
s=p.read_text().replace('import csv','import csv\nimport re')
s=s.replace("    active = lambda root: {r['Spawn'] for r in rows(root/'Spawns.csv')}", """    def active(root):
        return {r['Spawn'] for r in rows(root/'Spawns.csv')}
""")
s=s.replace('    catalog = defaultdict(set)',r'''    pool_header = ROOT.parents[2]/'server-mods/code/common/kunark_single_roll.h'
    limited = {(n,t,p) for z,n,t,p in re.findall(
        r'\{(\d+), (\d+), (\d+), (\d+)\}', pool_header.read_text())}
    assert len(limited)==25
    # Triggered Skargus is absent from the static spawn graph.
    unseen = limited.copy()
    items = {}
    for line in records(new,'loot.tsv'):
        npc,table,pool,prob,mult,cap,minimum,item,_,chance,copies,*_ = line.split('\t')
        if (npc,table,pool) in limited:
            unseen.remove((npc,table,pool))
            assert chance=='100' and copies==mult=='1'
            assert prob==('20' if 963220<=int(item)<=963228 else '100')
            items[npc,item]=float(prob)
    assert unseen=={('81126','13492','22260')}
    def odds(root):
        return {(r['NPC_ID'],r['Item_ID']):r for r in rows(root/'Odds.csv')}
    baseline=odds(old)
    for key,row in odds(new).items():
        if key in items:
            assert float(row['Any_pct'])==items[key]
            assert float(row['Expected_count'])==items[key]/100
        else:
            assert row==baseline[key],key
    catalog = defaultdict(set)''')
p.write_text(s)
