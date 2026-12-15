from pathlib import Path
p=Path('audit.py')
s=p.read_text().replace('  if not ids:unresolved', '''  if not ids and any(key in s for key in ('$itemGiven','$spellnum','$Tome')):
   values=re.search(r'(?:@randomGivenItems|\\$spellnum|\\$Tome)\\s*=\\s*(?:quest::ChooseRandom)?\\(([0-9, ]+)\\)',txt)
   ids=re.findall('[0-9]+',values[1])
  if not ids:unresolved''')
p.write_text(s)
