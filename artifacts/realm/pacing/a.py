from pathlib import Path
import csv,collections
o=Path('artifacts/realm/encounters')
def rows(file):return list(csv.DictReader(open(file,encoding='utf-8-sig')))
rs=rows(o/'Raids.csv')
defs=collections.defaultdict(set)
for r in rows('config/kunark-classes.csv'):defs[r['id']].add(r['decision'])
for n in rs:
 print(n['NPC'],[e['Spell'] for e in rows(o/'Spells.csv') if e['NPC_ID']==n['ID'] and defs[e['Spell_ID']] and 'allow' not in defs[e['Spell_ID']]])
