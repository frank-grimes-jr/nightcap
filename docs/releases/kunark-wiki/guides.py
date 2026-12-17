"""Build player guides from the reviewed Kunark class roster and public item projection."""
from pathlib import Path
import json, re, csv, collections, sys
from html import escape as e
base=Path(__file__).resolve().parent
repo=base.parents[2]
w=Path(sys.argv[1]).resolve()
a=w/'articles'
def read(p):return json.loads(p.read_bytes())
v=read(base/'catalog.json')
items={int(i['id']):i for i in v['items']}
day='2026-12-17'
sources=['docs/qa/kunark/release.md','docs/qa/kunark/earned.md','docs/qa/kunark/pacing.md','docs/qa/kunark/continuity.md','docs/quests/kunark-epics/README.md','config/kunark-classes.csv','docs/releases/kunark-wiki/catalog.json','server-mods/code/common/kunark_sustain.h','server-mods/code/common/kunark_roles.h']
def save(d):
 d['updated']=day
 (a/(d['slug']+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def page(slug,title,summary,body,cat='World'):
 save(dict(slug=slug,title=title,summary=summary,body=body,category=cat,status='Live testing',sources=sources))
def h(anchor,title):return f'<h2 id="{anchor}">{title}</h2>'
def link(k,label):return f'<a href="{k}.html">{label}</a>'
def listing(entries):return '<ul>'+''.join('<li>'+x+'</li>' for x in entries)+'</ul>'
def grid(rows):return '<div class="k-grid">'+''.join('<section class="k-panel">'+s+'</section>' for s in rows)+'</div>'
def name(t):return e(t.lstrip('#').replace('_',' ').replace(chr(96),'’'))
classes='Warrior|Cleric|Paladin|Ranger|Shadow Knight|Druid|Monk|Bard|Rogue|Shaman|Necromancer|Wizard|Magician|Enchanter|Beastlord|Berserker'.split('|')
codes='WAR CLR PAL RNG SHD DRU MNK BRD ROG SHM NEC WIZ MAG ENC BST BER'.split()
def classlinks():return '<div class="k-links">'+''.join(link('kunark-'+k.lower(),c) for k,c in zip(codes,classes))+'</div>'
unlock=link('personal-progression','The Road to Kunark')
home=link('kunark','Kunark guide')
gear=link('kunark-equipment','Kunark equipment')
peak=link('kunark-raids','Raid targets and Veeshan’s Peak')
epics=link('kunark-epics','Epic quests')
learn=link('kunark-classes','Spells and disciplines')
travel=link('kunark-travel','Travel and zones')
parts=[(unlock,'Start at 50. Check the four objectives and the final hail.'),(travel,'Find the Dreadlands ring and keyless dungeon entrances.'),(learn,'Look up your level, class and learning route.'),(epics,'Track rewards and exchange an original epic for free.'),(gear,'Compare four qualities and find raid bonuses.'),(peak,'Choose a chest trophy and break the inner seal.')]
page('kunark','The Ruins of Kunark','From the East Commonlands tunnel to Phara Dar.',f"""<p class="k-lead">At <strong>level 50</strong>, hail the <strong>Ancient Chronicler</strong> in East Commonlands. Accept {unlock} before you hunt. Complete the quest on each character to enter Kunark and raise that character’s level cap to <strong>60</strong>.</p>"""+grid(f'<h3>{x}</h3><p>{y}</p>' for x,y in parts)+h('first','Your first trip')+f"""<p>After your final hail, ask Khalure in the tunnel for the Dreadlands ring. If your experience bar is standing still, check the AA window. Set some experience aside for regular levels. Your existing class choices, spellbook and AA ranks carry over.</p><p>Start with a class below. Each page lists its epic, eligible spells or combat abilities and the levels at which you can learn them. Check all three held classes.</p>"""+classlinks()+h('path','Planning an upgrade')+"""<p>For a healer, compare Healing Amount and mana on armor, then look for a casting focus. For melee, check ATK, weapon damage and delay alongside HP and resists. At 55, you can use the first three chest trophies and enter the original Veeshan’s Peak. Its six dragon trophies require 60.</p>""")
page('personal-progression','The Road to Kunark','Level 50 • Ancient Chronicler • East Commonlands',"""<p class="k-lead"><strong>Accept the quest before killing any bosses.</strong> Hail the Ancient Chronicler in the East Commonlands tunnel and choose The Road to Kunark. Open the Quest window and confirm that the four objectives are active.</p>"""+h('road-to-kunark','Four objectives')+"""<ol class="k-steps"><li><strong>Lord Nagafen</strong> in Nagafen’s Lair (Solusek B).</li><li><strong>Lady Vox</strong> in Permafrost.</li><li><strong>Master Yael</strong> in the public version of The Hole.</li><li><strong>Innoruuk</strong> in the Plane of Hate <strong>or Cazic-Thule</strong> in the Plane of Fear. Choose either one.</li></ol><p>Stay alive and within 200 units at the kill. Eligible public kills and personally credited Raid objectives count. Master Yael is public only. Pet-assisted kills count. Grind kills do not. Phinigel is optional.</p>"""+h('personal-and-server','Return for the final hail')+f"""<p>When all four counters are complete, return to the Ancient Chronicler and hail again. Check for completion before leaving. If the record fails, keep the quest and hail again.</p><p>Kunark access is per character. Completion unlocks the zones, raises the cap from 50 to 60 and opens eligible class abilities as you level. It awards no immediate levels, items or AA ranks. Other characters still need their own quest.</p>"""+h('preserved','If the route is still locked')+f"""<p>Check the journal for an unfinished objective or a missing final hail. Veeshan’s Peak also requires level 55. If your quest is recorded as complete and a route is still blocked, report the zone and message. Existing Classic spell and AA requirements still apply.</p><p>Continue to {travel} or the {home}.</p>""",'Quests')
page('kunark-travel','Travel in Kunark','Druid rings, keyless entrances and the zones you can visit.',f"""<p>Finish {unlock} first. In East Commonlands, speak to <strong>Khalure Ser’Tiras</strong> in the tunnel travel area and select <strong>Dreadlands</strong> from the Druid Rings. Merrin handles city travel.</p>"""+h('doors','Which keys do I need?')+"""<ul><li><strong>Old Sebilis</strong> — Enter from Trakanon’s Teeth without a key.</li><li><strong>Charasis (Howling Stones)</strong> — Enter from The Overthere. The six wing doors stay unlocked.</li><li><strong>Veeshan’s Peak</strong> — Enter from Skyfire Mountains at level 55 or above. Neither Ganak’s key nor a Cipher is needed. The inner hall still has a dragon seal.</li></ul><p>You can still pursue the old key quests. A key cannot replace personal access.</p>"""+h('directory','Zone directory')+listing(e(z)+(' · level 55' if m=='55' else '') for _,z,m in v['zones'])+f'<p>{peak} · {home}</p>')
routes=[
'Kargek Redblade in East Freeport. Complete the four-component Red Scabbard combine. Rejoin split blades before exchanging an original.',
'Avatar of Water in Timorous Deep. The Water Sprinkler offers resurrection. Accept the resurrection offer once. Experience recovery uses the listed percentage of recoverable XP and rounds down only the fraction. Declining leaves the corpse available for another offer.',
'Irak Altil in the Plane of Fear. The Fiery Defender route also works in Classic. Keep your saved grip when exchanging an original.',
'Faelin Bloodbriar in Burning Wood and Xanuusus in North Karana. Check the journal for both blades.',
'Marl Kastane in the City of Mist after Lhranc. Watch your faction before handing anything over.',
'Xanuusus in North Karana. Complete the three spirits and scimitar hand-in.',
'Find both Kaiarens in Trakanon’s Teeth. You must be at least 46 for the hand-in.',
'Baldric Slezaf in the Dreadlands.',
'Follow the East Karana or Kithicor trail into Highpass Hold. Find Anson and summon Stanos.',
'Seek the Spirit Sentinel in the Emerald Jungle. Check your faction before the hand-in.',
'Bring Gkzzallk to Kazen Fecae in Lake Rathetear.',
'Solomen in the Temple of Solusek Ro.',
'Bring the four elements to the Master of Elements in the Plane of Sky. Receive the scroll and the Ascended Orb. A summoned orb cannot be exchanged.',
'Bring the final bundle to the sarnak imitator in Burning Wood.',
'Find Elder Animist Dumul near Scout Vyrak in the Emerald Jungle. Track both claws.',
'Visit Keras in the Lake of Ill Omen at level 46 or higher. Complete the medals and the Goblinmaster encounter.']
weapons=[[10908],[5532],[10099],[20487,20488],[14383],[20490],[10652],[20542],[11057],[10651],[20544],[14341],[28034],[10650],[8495,8496],[68299]]
phrases=re.findall(r"'([^']+)' => \[(?:\d+), (\d+)\]",(repo/'server-mods/quests/ecommons/Epic_Forgemaster.pl').read_text())
words={int(n):word for word,n in phrases}
assert len(words)==18
def stats(i):
 return ' · '.join(f'{i[k]} {label}' for k,label in zip('hp mana ac healamt spelldmg attack mr fr cr pr dr'.split(),['HP','mana','AC','healing','spell damage','ATK','MR','FR','CR','PR','DR']) if int(i[k])) or 'No listed bonuses'
def epic(j):
 return '<h3>'+e(classes[j])+'</h3><p><strong>'+ ' and '.join(e(items[800000+x]['name']) for x in weapons[j])+'</strong></p><p>'+routes[j]+'</p><p>Say <code>track '+words[weapons[j][0]]+'</code>'+('' if j==12 else '. For exchanges, say '+ ' or '.join('<code>ascend '+words[n]+'</code>' for n in weapons[j]))+'.</p>'
epicintro="""<p>Hail the <strong>Epic Forgemaster</strong> in the East Commonlands tradeskill workshop. Any held class can qualify. Complete The Road to Kunark first, except for the Paladin path. Choose the tracking phrase before finishing the quest to record new rewards in your Quest window.</p><p>Quest completions award Ascended epics directly. For an existing original, put a single matching item in a top-level inventory slot, outside a bag. Unequip it and leave combat. Say the exchange phrase to the Forgemaster. <strong>No payment or trade window is needed.</strong> If refused, check duplicates, sockets and lore conflicts. Check inventory before retrying.</p><p>For eligible epic clicks, the matching class can be in your second or third slot. Race, level and equipment requirements still apply. Keeping an epic after releasing its class does not preserve access to that class’s click.</p>"""
page('kunark-epics','Kunark epic quests','Final encounters, reward names and exact Forgemaster phrases for all 16 classes.',epicintro+h('rewards','Class rewards')+grid(epic(j) for j in range(16))+f'<p>{learn} · {home}</p>','Quests')
page('ascension','Epic Ascension','How to exchange an original epic and track a new reward.',epicintro+h('thj-behavior-candidate','Find your class')+f'<p>{epics} lists all 16 final encounters and the exact words to use. Magicians earn their Orb from the Master of Elements.</p>'+h('paladin-grip-preview','Fiery Defender')+'<p>Paladins can say <code>ascend fiery defender</code> for the free exchange. Existing Defender grips carry over. No automatic conversion occurs.</p>','Quests')
roster=[r for r in csv.DictReader((repo/'config/kunark-classes.csv').open(encoding='utf8')) if r['decision'] in ('allow','continuity')]
assert len(roster)==361
def locations(k,nums):
 return sorted(set((z,name(n)) for i,z,n in v[k] if int(i) in nums))
def sample(rows):
 return ' / '.join(f'{n} ({e(z)})' for z,n in rows[:2])
page('kunark-classes','Kunark spells and disciplines','Find level 51–60 abilities for your three classes.',"""<p>Choose a class for its level list. You can learn a spell or discipline when a class you hold qualifies and you reach its level. Scribe the scroll or learn the tome. A level alone does not put it in your book.</p>"""+classlinks()+h('sources','Finding a scroll or tome')+"""<p>Some abilities are sold, others come from drops or a spell exchange. A vendor may require faction or class access. The listed sellers and enemies are examples from active-era records. Stock and spawns can vary. A spell may appear under more than one class at different levels.</p>"""+h('aa','Alternate advancement')+f"""<p>Kunark adds no new AA ranks to the existing pool. Keep class and prerequisite requirements in mind. Turn off Recommended in the AA window to see more choices. If all experience goes to AAs, lower that percentage to earn levels.</p><p>{epics} · {home}</p>""",'Character')
for j,k in enumerate(codes):
 rows=[r for r in roster if r['class']==k]
 b=f'<p>{learn} · {epics}</p>'+h('epic','Epic reward')+epic(j)
 if not rows:b+='<p>No additional class assignments in this level range. Check your other held classes.</p>'
 for lvl in range(51,61):
  group=[r for r in rows if int(r['level'])==lvl]
  if not group:continue
  b+=h('level-'+str(lvl),'Level '+str(lvl))
  lines=[]
  for r in group:
   method=r['route'];nums=set(map(int,re.findall(r'\d+',r['items'])))
   vendor='vendor' in method.lower()
   src=sample(locations('shops' if vendor else 'drops',nums)) if method!='Exchange' else ''
   detail=('Merchant' if vendor else 'Spell exchange' if method=='Exchange' else method)
   lines.append('<strong>'+e(r['name'])+'</strong> · '+('combat tome' if r['kind']=='Combat' else 'spell')+' · '+detail+(' — '+src if src else ''))
  b+=listing(lines)
 page('kunark-'+k.lower(),classes[j]+' in Kunark',f'Class epic and level 51–60 learning routes for {classes[j]} characters.',b,'Character')
s=(repo/'server-mods/code/common/kunark_sustain.h').read_text()
eligible=set(map(int,re.findall(r'\d+',s.split('Families[] = {')[1].split('};')[0])))
groups=collections.defaultdict(list)
for n in sorted([n for n in items if n<200000],key=lambda k:items[k]['name'].lower()):
 c=items[n]['name'][0].upper()
 group=next(pair for pair in ['A–C','D–F','G–I','J–M','N–R','S–T','U–Z'] if pair[0]<=c<=pair[-1])
 groups[group].append(n)
def glinks():return '<div class="k-links">'+''.join(link('kunark-gear-'+g[0].lower(),g) for g in groups)+'</div>'
for g,nums in groups.items():
 b=f'<p>{gear} · {peak} · '+link('loot-finder','Loot Finder')+'</p>'+glinks()+'<p>Selected bonuses before caps and augments. Listed sources are examples for the base item. Item quality is rolled separately. A raid bonus applies only to qualifying upgraded pieces in the listed encounters.</p>'
 for n in nums:
  i=items[n];family=[items[n+k*200000] for k in range(4)]
  b+='<section class="k-item"><h3 id="gear-'+str(n)+'">'+e(i['name'])+'</h3>'
  src=sample(locations('drops',{n}))
  if src:b+='<p>'+src+'</p>'
  elif any(i['name'].startswith(x) for x in ('Trooper Scale','Dreadscale','Scaled Mystic')):b+='<p>Iksar armor quest · Ascended reward</p>'
  if n in eligible:b+='<p class="k-tag">Raid bonus at Polished or higher</p>'
  for field,label in [('focuseffect','Focus'),('worneffect','Worn'),('clickeffect','Click'),('proceffect','Proc')]:
   effects=[v['spells'].get(r[field]) for r in family]
   if effects[0] and len(set(effects))==1:b+=f'<p>{label} · {e(effects[0])}</p>'
  if all(r['augslot3type']=='22' for r in family):b+='<p>Third socket · Type 22</p>'
  b+='<dl>'
  for q,r in zip(['Normal','Polished','Exalted','Ascended'],family):
   value=stats(r)
   if int(r['damage']) and int(r['delay']):value+=f" · {r['damage']} damage / {r['delay']} delay"
   for field,label in [('focuseffect','Focus'),('worneffect','Worn'),('clickeffect','Click'),('proceffect','Proc')]:
    if len(set(x[field] for x in family))>1 and r[field] in v['spells']:value+=' · '+label+' '+e(v['spells'][r[field]])
   b+='<dt>'+q+'</dt><dd>'+value+'</dd>'
  b+='</dl></section>'
 page('kunark-gear-'+g[0].lower(),'Kunark gear '+g,f'{len(nums)} equipment families, from '+items[nums[0]]['name']+' to '+items[nums[-1]]['name']+'.',b,'Equipment')
page('kunark-equipment','Kunark equipment and faction','Compare four qualities across 215 item families and plan your next upgrade.',"""<p>Choose the first letter of an item name to see its HP, mana, Healing Amount, Spell Damage, ATK, resists and effects. For a drop search by class, use the <a href="loot-finder.html">Loot Finder</a>.</p>"""+glinks()+h('armor','Armor and effects')+"""<p>Look for class armor as you level. Check Venril Sathir for legs, Trakanon for chest pieces and the outdoor dragons for shields. Some upgraded pieces count toward a combat bonus even when their raw stats look similar.</p><ul><li><strong>Healing and mana</strong> — Deepwater Helm and Donal’s Helm of Mourning offer mana preservation. Jaundiced Bone Helm and Elder Spiritist’s Helm offer spell haste.</li><li><strong>Melee and recovery</strong> — Coif of Wrath and Wrapped Leggings of the Berserker carry Vengeance I. Crescent Gi and Incarnadine Breastplate provide regeneration.</li><li><strong>Augments</strong> — Look for a visible Type 22 third socket on selected armor. Chest trophies still require the chest slot. Check the item’s level and slot restrictions before inserting it.</li></ul>"""+h('quests','Guaranteed Ascended rewards')+"""<p>All eight pieces in each of the Dreadscale, Trooper Scale and Scaled Mystic quest lines come Ascended. Veltar’s Shackle of Tynnonium, Rile’s final Skyiron Cudgel, Telcha’s Regal Band of Bathezid and the Queen’s Spirit Wracked Cord do too. A Cord looted directly still rolls its quality.</p><h3>Trooper Scale Pauldron</h3><ol><li>Say <code>pauldron</code> to Xlixinar Arcut in The Overthere to receive a note.</li><li>Bring the note, a Diseased Tongue from Pit Fighter Dob, a Sapphire and an Opal to Prime Hierophant Vek in East Cabilis.</li><li>Return Vek’s reference and a Banded Mantle to Xlixinar for the Ascended pauldron.</li></ol><p><strong>Making Greenmist?</strong> Keep a Normal Lord of Pain’s Khukri for the recipe. For Crescent Wrist Wraps, hunt Kly believers in Dalnir. Each ordinary roll has a 2% chance.</p>"""+h('faction','Brood of Di’Zok standing')+"""<p>Eligible Kunark goblin kills grant 5 Brood standing and cost 5 goblin standing. Herald Telcha grants 15 each with the Brood and Sarnak Collective for a skin or a pair of salts. Her completion bonus remains 500. Warmly begins at 750 and Ally at 1,100, before personal modifiers.</p>"""+f'<p>{peak} · {epics} · {home}</p>','Equipment')
trophies=[]
for row,boss in zip(v['augs'],['Venril Sathir','Trakanon','Talendor','Silverwing','Phara Dar','Xygoz','Druushk','Nexona','Hoshkar']):
 trophies.append(f'<h3>{e(row[1])}</h3><p>{boss} · level {row[5]}</p><p><strong>{stats(items[int(row[0])])}</strong></p>')
page('kunark-raids','Kunark raids and Veeshan’s Peak','Prepare for the original Peak, choose a trophy and open Phara Dar’s hall.',f"""<p class="k-lead">Finish {unlock} and reach <strong>level 55</strong>. Use the entrance in the Skyfire Mountains. The entrance is keyless. The inner hall requires a clear.</p>"""+h('seal','Opening the inner hall')+"""<p>Defeat <strong>Silverwing, Xygoz, Druushk, Nexona and Hoshkar</strong> in the same zone. All five must be down together. Click either inner door to open the pair and reach Phara Dar. If the seal holds, check for a surviving or respawned guardian. The doors check again on every click.</p>"""+h('trophies','Nine chest trophies')+"""<p>Each named boss below has a single 20% chance to drop its own lore trophy in the public zone. The four ordinary loot rolls do not multiply that chance. Equip one in a compatible Type 22 chest socket.</p>"""+grid(trophies)+h('combat','How equipped gear helps')+f"""<p>At levels 51–60, up to five eligible equipped pieces count while you are on a listed boss’s hate list. Check the label in {gear}. Normal pieces do not count. Polished, Exalted and Ascended each count as one piece.</p><ul><li>Each piece adds 5 mana per tick and up to 2 percentage points of channeling chance. Five pieces give 25 mana and up to 10 points. This bonus stops at 95% and preserves a better chance. Movement can still interrupt you.</li><li>Each piece saves 3% of the mana cost of self-cast Light Healing, Greater Healing, Superior Healing, Remedy, Divine Light, Counteract Poison and Counteract Disease. For selected damage spells the saving is 5% per piece. Self-cast Remedy below 35% HP also saves one fifth of its mana cost during these encounters.</li><li>Eligible melee attacks, spells, pets and the Defensive and Evasive disciplines receive encounter-specific benefits. Characters without Monk get additional bonuses on selected attacks, spells and pets. These effects do not apply to ordinary leveling fights.</li></ul>"""+h('targets','Where the bonus applies')+listing(f'<strong>{name(n)}</strong> · {e(z)}' for _,n,z in v['boss'])+h('dragons','Choosing fire or cold')+"""<p>Each original dragon has its own regeneration and resists. Lower resistance makes that element a useful starting point. The numbers below are resistance values, not percentages.</p>"""+grid(f'<h3>{boss}</h3><p>Fire {fr} · Cold {cr}</p><p>{regen} HP regenerated per tick</p>' for boss,fr,cr,regen in [('Silverwing',110,105,380),('Xygoz',110,100,470),('Druushk',115,100,450),('Nexona',100,110,500),('Hoshkar',105,110,480),('Phara Dar',120,120,700)])+h('timers','Planning a return')+"""<p>These are base respawn times. Actual returns vary.</p><ul><li>1 hour — the angry goblin in Droga.</li><li>2 hours — Chardok royalty and most regular Peak enemies.</li><li>3 hours — Drusella Sathir.</li><li>6 hours — Gorenaire, Talendor, Severilous, Faydedar, Venril Sathir and Trakanon.</li><li>12 hours — all six original Peak dragons.</li></ul><p>Selected guaranteed quest drops such as Trakanon’s Tooth and the Head of Skargus give one copy per eligible kill. Ordinary gear keeps its usual rolls.</p>"""+f'<p>{gear} · {travel} · {home}</p>')
# Only the public predecessor uses this overlay.
if len(sys.argv)<3:sys.exit()
def insert(slug,addition,swaps=()):
 d=read(a/(slug+'.json'))
 for old,new in swaps:
  assert old in d['body'],old
  d['body']=d['body'].replace(old,new)
 d['body']=addition+d['body']
 d['sources']+=['docs/qa/kunark/release.md']
 save(d)
insert('index','',[('The current era is Classic. The level limit is 50.',f'Begin in Classic. At level 50, complete {unlock} to enter Kunark and progress to level 60.</p><p class="k-lead"><strong>{home}</strong> · {learn} · {epics} · {gear} · {peak}</p><p>')])
insert('features',h('earned-kunark','Earned Kunark access')+f'<p>At level 50, accept {unlock} from the Ancient Chronicler. Complete four objectives and return for the final hail. Your character can then progress to level 60. The {home} covers all 16 class paths, gear bonuses, keyless travel and the original Veeshan’s Peak.</p>')
insert('getting-started',h('progression','From Classic to Kunark')+f'<p>Your first level cap is 50. For levels 51–60, complete {unlock} on each character. See the {home}.</p>')
insert('multiclass',h('kunark','Levels 51–60')+f'<p>After {unlock}, look up {learn} for each of your held classes. Your existing AA ranks carry over.</p>')
insert('combat',f'<p>{peak} explains how armor affects mana, channeling, pets and combat against Kunark raid targets.</p>',[('The current Classic level cap is 50.','The Classic cap is 50. Earned Kunark access raises it to 60.')])
insert('equipment',f'<p>{gear} lists upgraded armor, effects and faction rewards. See {peak} for Type 22 chest trophies.</p>')
insert('travel',f'<p>{travel} covers the Dreadlands ring, Sebilis, Charasis and Veeshan’s Peak.</p>',[('Classic remains the global era.','earned Kunark access is separate.'),('currently available Classic Druid Rings','available Druid Rings, including Dreadlands for characters who have earned Kunark')])
insert('tunnel',f'<p>Visit the Ancient Chronicler for {unlock}. Visit the Epic Forgemaster to track {epics} or exchange a supported original for free.</p>',[('This item/spell release keeps Classic level 50 and the current travel and vendor gates.','The Kunark level cap is 60 for characters who have earned access.')])
insert('pets',f'<p>The eight Magician Vocarate and Greater Vocaration elementals gain about 25% HP and 20% melee damage. Classic pets and the Orb of Mastery pet are unchanged. See {learn} for class routes and {peak} for encounter bonuses.</p>')
insert('recent-changes',h('earned-kunark','December 17, 2026 · The Ruins of Kunark')+f'<p>Complete {unlock} at level 50 to unlock levels 51–60 on that character. See the {home} for keyless routes, all 16 class epics, spells, disciplines, armor, Brood faction, trophy drops and the original Veeshan’s Peak.</p>')
insert('features','',[('Improve an earned class epic with Essence of Ascension and platinum.','Track a class quest and exchange a supported original epic for free.')])
insert('item-upgrades','',[('uses its own quest and materials.', 'uses class quests and free exchanges with the Epic Forgemaster.')])
insert('camil-vigil','',[('Chapterhouse uses a access exception while Classic and level 50 remain global.', 'Chapterhouse keeps its separate level-50 access exception.')])
p=w/'build.py'
s=p.read_text(encoding='utf8').replace("('index','Main page'),","('index','Main page'),('kunark','Kunark'),")
s=s.replace('    articles += catalog_articles()',"""    articles += catalog_articles()
    for row in articles:
        if row['slug'] in ('items','zones','zone-ecommons'):
            row['body']='<p><a href="kunark.html">Kunark guide</a> · <a href="kunark-travel.html">Zones and keys</a> · <a href="kunark-equipment.html">Gear comparisons</a></p>'+row['body']""")
s=s.replace("section = page if page in", "section = 'kunark' if page.startswith('kunark') or page == 'personal-progression' else page if page in")
p.write_text(s,encoding='utf8')
with (w/'assets/simple.css').open('a',encoding='utf8') as f:f.write((base/'kunark.css').read_text(encoding='utf8')+'\n')
