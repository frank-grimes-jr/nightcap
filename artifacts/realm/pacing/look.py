import csv,collections
gear=list(csv.DictReader(open('rewards/Tier_inputs.csv',encoding='utf-8-sig')))
inputs={v for r in csv.DictReader(open('rewards/Scripts.csv',encoding='utf-8-sig')) for v in r['Possible_inputs'].split(',')}
odds=list(csv.DictReader(open('encounters/Odds.csv',encoding='utf-8-sig')))
print('guaranteed',collections.Counter((r['Item_ID'],r['Item']) for r in odds if float(r['Expected_count'])>=4 and r['Item_ID'] in inputs).most_common(28))
print('other',[(r['NPC'],r['Item_ID'],r['Item']) for r in odds if r['NPC_ID'] in {b['ID'] for b in csv.DictReader(open('encounters/Raids.csv',encoding='utf-8-sig'))} and float(r['Expected_count'])>=4][:15])
from pathlib import Path
for f in ['client_packet.cpp','loot.cpp']:
 print(f,(Path('pacing')/f).read_text()==(Path('../../server-mods/code/zone')/f).read_text())
