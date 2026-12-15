from pathlib import Path
import csv, re, statistics as st
from collections import defaultdict,Counter
o=Path(__file__).parent
def rows(name):
 return [x.split('\t') for x in (o/name).read_text(encoding='utf8').splitlines()]
def save(file,head,data):
 with (o/(file+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(head.split());w.writerows(data)
items={int(i):[n,*map(int,v)] for i,n,*v in rows('items.tsv')}
npc=rows('npc.tsv')
fac={i:n for i,n,b in rows('fac.tsv')}
hits=defaultdict(list)
for h,i,v,t in rows('hits.tsv'):hits[h].append((i,int(v),t))
names=defaultdict(list)
def norm(s):return re.sub('[^a-z0-9]','',s.lower())
changes=[]
for z,i,n,l,h,a,f,b in npc:
 for key in [norm(n),i]:names[z,key].append((i,n,a,f,b))
 for target,v,temp in hits[h]:
  changes.append([z,i,n,l,target,fac.get(target,'?'),v,temp])
save('Standing','Zone NPC_ID NPC Level Faction_ID Faction Base_change Temp',changes)
for target in ['451','440','441','442','307']:
 print(target,Counter((z,v) for z,i,n,l,a,f,v,t in changes if a==target and v>0).most_common(7))
allgates=[];reward=[];unresolved=[];scripts=[];fh=[]
for p in sorted([p for p in (o/'scripts').rglob('*') if p.is_file() and (p.parent.name=='v0' or p.parent.parent.name=='scripts')]):
 z=p.relative_to(o/"scripts").parts[0];match=names[z,norm(p.stem)]
 txt=p.read_text(errors='replace')
 ident=[z,p.relative_to(o/"scripts"/z).as_posix(),','.join(r[0] for r in match),','.join(set(r[3] for r in match))]
 gate=[];awards=set();needs=set()
 for line,s in enumerate(txt.splitlines(),1):
  s=s.strip()
  if s.startswith(('#','--')):continue
  if re.search(r'\$faction\b|Get(?:Mod)?(?:Character)?Faction(?:Level)?\(',s,re.I):
   allgates.append(ident+[line,s[:180]]);gate.append(line)
  for a,v in re.findall(r'(?:quest::|other:)faction\(\s*(\d+)\s*,\s*(-?\d+)',s,re.I):
   fh.append(ident+[line,a,fac.get(a,'?'),v])
  if 'check_handin' in s or 'check_turn_in' in s:
   needs.update(re.findall(r'(\d{3,})\s*=>|item\d+\s*=\s*(\d+)',s))
  if not re.search(r'(?:quest::?|other:)(?:SummonItem|QuestReward)\(',s,re.I):continue
  ids=re.findall(r'(?:summonitem\(\s*["\x27]?|itemid\s*=\s*|QuestReward\(e.self,\s*(?:\d+\s*,\s*){4})(\d+)',s,re.I)
  for g in re.findall(r'(?:ChooseRandom\(|items\s*=\s*\{)([\d, ]+)',s,re.I):ids.extend(re.findall('[0-9]+',g))
  if not ids and any(key in s for key in ('$itemGiven','$spellnum','$Tome')):
   values=re.search(r'(?:@randomGivenItems|\$spellnum|\$Tome)\s*=\s*(?:quest::ChooseRandom)?\(([0-9, ]+)\)',txt)
   ids=re.findall('[0-9]+',values[1])
  if not ids:unresolved.append(ident+[line,s[:110]])
  for j in set(map(int,ids))-{0}:
   awards.add(j);x=items.get(j,['missing',0,0,0])
   gear=x[1] and x[2] and x[3] not in (27,54)
   reward.append(ident+[line,j,x[0],int(bool(gear)),sum(j+k in items for k in [200000,400000,600000]),'malformed' if 'quest:summonitem' in s else 'candidate'])
 scripts.append(ident+[len(gate),','.join(sorted(a or b for a,b in needs)),','.join(map(str,sorted(awards)))])
head='Zone Script Candidate_NPCs Primary_faction '
for name,header,data in [('Rewards','Line Item_ID Item Equip_candidate Higher_tiers Call',reward),('Gates','Line Expression',allgates),('Scripts','Checks Possible_inputs Possible_outputs',scripts),('Faction_rewards','Line ID Faction Delta',fh),('Unresolved','Line Call',unresolved)]:
 save(name,head+header,data);print(name,len(data),len(set(tuple(r[:2]) for r in data)))
print('distinct',len(set(r[5] for r in reward)),'missing',set(r[5] for r in reward if r[6]=='missing'))
print('gear',Counter(r[8] for r in {r[5]:r for r in reward if r[7]}.values()))
print('unmatched',[(s[1],s[-1][:20]) for s in scripts if not s[2] and s[-1]][:16])
print('unresolved',[r[-1][:42] for r in unresolved[:8]])

c={int(r[-1]) for r in rows('../progression/routes0.tsv')}
routes=defaultdict(set)
for z,n,name,l,i in rows('../progression/routes1.tsv'):routes[z].add(int(i))
metrics=[]
for z,ids in sorted(routes.items()):
 for tier in (0,600000):
  xs=[items[i+tier] for i in ids-c if i+tier in items and items[i][3] in (10,29)]
  if not xs:continue
  vals=[sum(x[k]>0 for x in xs) for k in [6,7,8,9,10,14,15,16,18]]
  metrics.append([z,tier,len(ids),len(ids&c),len(xs),*vals])
  if tier and z in ('kurn','dalnir','kaesora','citymist','droga','nurga','chardok','karnor','sebilis','charasis','veeshan'):print(z,len(xs),*vals[:5])
save('Dungeon','Zone Offset All_families Shared_Classic Unshared_armor_accessories HP Mana Healing Spell_damage ATK Focus Worn Click Haste',metrics)
drops=defaultdict(set)
for z,n,name,l,i,*_ in rows('drops.tsv'):drops[int(i)].add(z)
risks=[]
for z,file,match,f,gates,needs,awards in scripts:
 for i in filter(None,needs.split(',')):
  j=int(i)
  if j in drops and j+600000 in items and items[j][2]:
   risks.append([z,file,match,i,items[j][0],','.join(sorted(drops[j]))])
save('Tier_inputs','Zone Script NPCs Input Name Drops',risks)
print('risks',len(risks),[r[4] for r in risks[:12]])
print('doval',[r for r in scripts if 'Doval' in r[1]])
print('matched',len(set((r[0],r[1]) for r in reward if r[2])))
for z in ['citymist','kaesora','droga','karnor','sebilis','chardok']:
 print(z, Counter(items[i][3] for i in routes[z]-c if i+600000 in items and items[i][2] & 0x1f1ffe))
 if z in ['citymist','kaesora']:print(', '.join(items[i][0] for i in routes[z]-c if i+600000 in items and items[i][3] in (10,29)))
print('inputs',len(set(r[3] for r in risks if r[2])),len([r for r in risks if r[2]]))
print('qslots',Counter(items[i][3] for i in {r[5] for r in reward if r[7]}))
for j in [6478,5723,1613,12448,5149]:print(j,items[j][0],drops[j])
print('doval chain',[(r[1],r[2],r[5],r[6]) for r in scripts if re.search('1824[0-9]|18250',r[5])][:14])
print('quest normal',len({r[5] for r in reward if r[2] and r[7]}),len({r[5] for r in reward if r[2] and r[7] and r[8]==3}))
print('tier mismatch',[(r[4],t) for r in risks for t,name in enumerate(['Polished','Exalted','Ascended'],1) if items.get(int(r[3])+200000*t,[''])[0]!=r[4]+' ('+name+')'][:9])
print('active',[(r[1],r[2]) for r in scripts if r[0]=='droga'])
print('rewards',[(r[1],r[6]) for r in reward if r[2] and r[7] and items[r[5]][6]>=30][:12])
print('summon',[(r[1],r[6]) for r in reward if r[2] and r[7] and items[r[5]][8]>0][:8])
summary=[]
for j in sorted({r[5] for r in reward if r[2] and r[7]}):
 x=items[j];y=items.get(j+600000)
 summary.append([j,x[0],','.join(sorted({r[1] for r in reward if r[5]==j})),','.join(sorted(drops[j])),*x[6:12],*(y[6:12] if y else ['-']*6)])
save('Quest_gear','ID Name Scripts Direct_drops HP Mana Heal Spell ATK AC Asc_HP Asc_mana Asc_heal Asc_spell Asc_ATK Asc_AC',summary)
for fam in ['Dreadscale','Scaled Mystic','Trooper','Legionnaire','Cudgel','']:
 famrows=[r for r in summary if fam.lower() in r[1].lower()]
 print(fam,len(famrows),*[sum(type(r[i])==int and r[i]>0 for r in famrows) for i in range(4,16)])
print('quest/drop',len([r for r in summary if r[3]]))
print('hits',len(changes))
assert all(i in items for i in {r[5] for r in reward})
assert all(items[int(r[3])+t*200000][0]==r[4]+' ('+name+')' for r in risks for t,name in enumerate(['Polished','Exalted','Ascended'],1))
assert not any(r[6] for r in summary)
assert len({r[5] for r in reward})==487
assert len(scripts)==466 and len(npc)==3231
assert len([r for r in scripts if re.search('1824[0-9]|18250',r[5])])==11
