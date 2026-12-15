from pathlib import Path
p=Path('docs/qa/kunark/earned_quests.py')
s=p.read_text()
s=s[:s.index("    s = change(s, 'sub EVENT_ITEM")] + r'''    s = re.sub(r'sub EVENT_ITEM\s*\{', lambda m: m[0] + '\n  ' + find, s)
    pattern = r'(plugin::check_handin\(\\%itemcount,[^)]*?)\b' + str(item) + r'(?=\s*=>)'
    s, count = re.subn(pattern, r'defined($returned) && \g<1>$returned', s)
    if count != 1:
        raise ValueError(item)
''' + s[s.index('    first, last'):]
p.write_text(s)
from earned_quests import *
for name,data in build(Path('artifacts/realm/rewards/scripts')).items():
 print(name,len(data),*[line.strip()[:96] for line in data.decode('latin1').splitlines() if 'defined($returned)' in line])
