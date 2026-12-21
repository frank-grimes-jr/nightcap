"""Compare distinct Ascended items once per source group and by slot."""
import csv
import json
import statistics
import sys
from pathlib import Path

def summarize(rows):
    fields = ('ac','hp','mana','healamt','spelldmg','mr')
    def metrics(group):
        return dict(count=len(group),mean={k:round(statistics.mean(int(r[k]) for r in group),1) for k in fields})
    return dict(all=metrics(rows),slots={i:metrics([r for r in rows if int(r['slots'])==i])
                                       for i in sorted({int(r['slots']) for r in rows})})

def report(compares, stats):
    with open(compares, encoding='utf-8-sig') as handle:
        data=list(csv.DictReader(handle,delimiter='\t'))
    out={}
    for key in ('ordinary','deep','entry','peak'):
        out[key]=summarize(list({r['id']:r for r in data if r['tier']==key}.values()))
    items=json.loads(Path(stats).read_bytes())
    for k in ('basic','imbued','mastercrafted'):
        out[k]=summarize([dict(row['after'],slots=row['slots']) for row in items if row['grade']==k])
    out['upgraded']=summarize([dict(row['after'],slots=row['slots'],hp=row['after']['hp']+25,
                                   ac=row['after']['ac']+2,mana=row['after']['mana']+20 if row['after']['mana'] else 0)
                               for row in items if row['grade']=='mastercrafted'])
    return out

if __name__=='__main__':
    print(json.dumps(report(*sys.argv[1:]),indent=2))
