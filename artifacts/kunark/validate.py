import sys, pathlib, csv,re
sys.path.insert(0,'../../artifacts/kunark-coverage-20261212')
from base import db
a=list(csv.DictReader(open('config/kunark-classes.csv')))
items={int(i) for x in a if x['items'] for i in x['items'].split('|')}|{59902}
ids=','.join(map(str,sorted(items)))
result=db(f"""select i.id,i.scrolleffect,i.classes,i.name,s.IsDiscipline,s.id,i.slots,i.bagslots from items i join spells_new s on s.id=i.scrolleffect where i.id in ({ids}) and i.itemclass=0 and i.itemtype=20 and i.minstatus=0 and i.reqlevel<=60""",False)
defs={int(r[0]):r for r in [s.split('\t') for s in result.splitlines()]}
assert set(defs)==items
for x in a:
 if not x['items']:continue
 for i in x['items'].split('|'):
  r=defs[int(i)]
  assert r[1]==x['id'] and (int(r[4])!=0)==(x['kind']=='Combat') and (x['kind']!='Combat' or r[3].startswith(('Tome of ','Skill: '))),r
  assert int(r[2])&(1<<'WAR CLR PAL RNG SHD DRU MNK BRD ROG SHM NEC WIZ MAG ENC BST BER'.split().index(x['class']))
print(len(defs),'matched')
print(db("""select n.id,n.loottable_id,group_concat(distinct s.id order by s.id) from npc_types n join spawnentry e on e.npcID=n.id join spawn2 s on s.spawngroupID=e.spawngroupID join zone z on z.short_name=s.zone and z.version=0 where s.version=0 and z.expansion=1 and n.id in (87034,103055,103080,103212,90000,90010,90012,90199,102112,89000,89154) and e.chance>0 group by 1,2;select rule_name,rule_value from rule_values where ruleset_id=1 and rule_name in ('Expansion:CurrentExpansion','Character:MaxLevel','Character:MaxExpLevel')""",False))
