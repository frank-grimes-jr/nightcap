"""Export auditable matched cases. All gaps are cultural minus peer, before caps."""
import csv
from cultural_tuning import *

SLOTS=dict(zip([4,8,32,64,128,256,1536,4096,131072,262144,524288,1048576],
               'Head Face Neck Shoulders Arms Back Wrist Hands Chest Legs Feet Waist'.split()))


def report():
    d=load()
    cases=[]
    catalog=[]
    for x,groups in comparisons(d):
        y=tune(x,groups)
        base={f:x[f] for f in FIELDS}
        k=x['id']
        grade=x['grade']
        inline=dict(id=k,item=x['name'],grade=grade,armor=x['armor'],slot=SLOTS[x['slots']],
                    deity=d['gods'][str(x['deity'])],changed=base!=y)
        counts={t:len({p['id'] for (name,_),g in groups.items() if name==t for p,_,_ in g})
                for t in (TARGET[grade],'Trakanon','Peak')}
        catalog.append(dict(**inline,**{'before_'+f:v for f,v in base.items()},**y,
                            peers=counts[TARGET[grade]],Trakanon=counts['Trakanon'],Peak=counts['Peak'],
                            gated_robe=k in ROBES))
        for (t,job),rows in sorted(groups.items()):
            peak=t in ('Trakanon','Peak')
            old=base.copy()
            new=y.copy()
            if peak:
                for stats in (old,new):
                    stats['hp']+=25
                    stats['ac']+=2
                    stats['mana']+=20 if x['mana'] else 0
                if k in ROBES:
                    new['hp']+=100
                    new['mana']+=110
            for p,race,faith in rows:
                row=dict(**inline,target=t,wearer=job,race=race,faith_mask=faith,peer=p['id'],
                         drop=p['name'],source=p['source'],npc=p['npc'],lootdrop=p['pool'],
                         effects=p['effects'],sustain=p['sustain'],sockets=' '.join(map(str,p['sockets'])))
                for f in FIELDS:
                    row['old_'+f]=old[f]
                    row['new_'+f]=new[f]
                    row['drop_'+f]=p[f]
                cases.append(row)
    for f,rows in [('catalog',catalog),('pairs',cases)]:
        with (DOC/(f+'.csv')).open('w',encoding='utf-8',newline='') as file:
            w=csv.DictWriter(file,fieldnames=rows[0],lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
    summaries={}
    for t in ('Ordinary','Elite','Raid','Trakanon','Peak'):
        target=defaultdict(list)
        for r in cases:
            if r['target']==t:
                target[r['id'],r['wearer']].append(r)
        summary=dict(items=len({i for i,_ in target}),cases=len(target),
                     drops=len({p['peer'] for g in target.values() for p in g}),
                     pairs=sum(map(len,target.values())))
        for f in FIELDS:
            for side in ('old','new'):
                gaps=[g[0][side+'_'+f]-median(r['drop_'+f] for r in g)
                      for (_,job),g in target.items() if f!='mana' or job not in NONCASTER]
                summary[side+'_'+f]=median(gaps)
        summaries[t]=summary
    dump(DOC/'summary.json',summaries)
    print(summaries)


if __name__=='__main__':
    report()
