import csv
n=list(csv.DictReader(open('NPCs.csv',encoding='utf-8-sig')))
print('rare',sum(r['Rare']=='1' for r in n))
print([(r['NPC'],r['Base_h'],r['Slot_pct']) for r in sorted(n,key=lambda r:-float(r['Base_h'])) if r['Raid']=='0' and int(r['Table']) and r['Untargetable']=='0'][:16])
print([(r['NPC'],r['Zone'],r['HP'],r['Max']) for r in sorted(n,key=lambda r:-int(r['Max'])) if r['Raid']=='0' and int(r['Table']) and r['Untargetable']=='0'][:12])
print([(r['NPC'],r['Zone'],r['HP'],r['Max']) for r in sorted(n,key=lambda r:-int(r['HP'])) if r['Raid']=='0' and int(r['Table']) and r['Untargetable']=='0'][:10])
