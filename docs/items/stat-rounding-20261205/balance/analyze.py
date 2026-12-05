"""Aggregate native results without exporting observed inventory or character data."""
import collections,gzip,hashlib,json,statistics
from pathlib import Path
HERE=Path(__file__).resolve().parent
ART=Path('E:/EQ_Local_Dev/artifacts/stat-rounding-20261205/balance')
def read(p):
    return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_bytes())
def median(values):return round(statistics.median(values),3)
def main():
    arms={a:read(ART/('results-'+a)/'summary.json.gz') for a in ('before','after')}
    keyed={a:{(r['kind'],r['id']):r['result'] for r in rows} for a,rows in arms.items()}
    assert keyed['before'].keys()==keyed['after'].keys() and len(keyed['before'])==210
    groups=collections.defaultdict(list)
    for key in keyed['before']:
        kind,ident=key;group=ident.rsplit('-seed',1)[0]
        groups[kind,group].append(key)
    output=[]
    for (kind,group),keys in sorted(groups.items()):
        row=dict(kind=kind,group=group,seeds=len(keys))
        for arm in arms:
            rs=[keyed[arm][k] for k in keys]
            if kind=='pressure':
                row[arm]=dict(outcomes=dict(collections.Counter(r['result'] for r in rs)),
                    metrics=rs[0]['metrics'],spent=rs[0]['spent_points'],
                    median_damage=median([r['damage'] for r in rs]),
                    median_hp_end=median([r['hp_end'] for r in rs]),
                    median_mana_end=median([r['mana_end'] for r in rs]),
                    median_failed_casts=median([r['failed_started_casts'] for r in rs]))
            elif kind=='melee':
                row[arm]=dict(median_dps=median([r['damage']*1000/r['duration_ms'] for r in rs]),
                    heroic_str=rs[0]['heroic_str'],heroic_dex=rs[0]['heroic_dex'],spent=rs[0]['spent_points'],
                    median_weapon_dps=median([sum(c['damage'] for c in r['channels'].values() if c['kind']=='weapon')*1000/r['duration_ms'] for r in rs]))
            else:
                raw=read(ART/('results-'+arm)/('full-'+keys[0][1]+'.json.gz'))['builds'][0]
                row[arm]=dict(outcomes=dict(collections.Counter(r['result'] for r in rs)),
                    median_seconds=median([r['elapsed_ms']/1000 for r in rs]),
                    median_boss_hp=median([r['trace'][-1]['npc_hp'] for r in rs]),
                    median_player_hp=median([r['trace'][-1]['player_hp'] for r in rs]),
                    median_mana=median([r['trace'][-1]['player_mana'] for r in rs]),
                    stats={f:raw[f] for f in ('hp','mana','ac_sum','str','sta','agi','dex','wis','int','heal_amount','spell_damage','heroic_wis','heroic_int','aa_spent')})
        output.append(row)
    receipts={a:read(ART/('results-'+a)/'receipt.json') for a in arms}
    assert receipts['before']['binaries']==receipts['after']['binaries']
    assert receipts['before']['input_sha256']==receipts['after']['input_sha256']
    report=dict(scope=read(HERE/'scope.json'),native_cases=420,groups=output,
        receipts={a:{k:v for k,v in r.items() if k!='cases'} for a,r in receipts.items()},
        raw_summary_sha256={a:hashlib.sha256((ART/('results-'+a)/'summary.json.gz').read_bytes()).hexdigest() for a in arms})
    (HERE/'results.json').write_text(json.dumps(report,indent=2)+'\n')
    for row in output:
        if row['kind']!='pressure':print(json.dumps(row))
if __name__=='__main__':main()
