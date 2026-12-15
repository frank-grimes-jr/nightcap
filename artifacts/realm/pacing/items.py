import csv,collections
gear=list(csv.DictReader(open('rewards/Tier_inputs.csv',encoding='utf-8-sig')))
inputs={v for r in csv.DictReader(open('rewards/Scripts.csv',encoding='utf-8-sig')) for v in r['Possible_inputs'].split(',')}
odds=list(csv.DictReader(open('encounters/Odds.csv',encoding='utf-8-sig')))
from pathlib import Path
for f in ['client_packet.cpp','loot.cpp']:
 print(f,(Path('pacing')/f).read_text()==(Path('../../server-mods/code/zone')/f).read_text())
d={r[7]:r[:11] for r in (x.split('\t') for x in open('encounters/loot.tsv')) if r[7] in inputs and r[3]=='100' and r[9]=='100' and int(r[7]) not in (13073,22135,12982)}
print(' '.join('/'.join(r[j] for j in [0,1,2,7]) for k,r in d.items() if any(t['Item_ID']==k and float(t['Expected_count'])>=4 for t in odds))[:710])
