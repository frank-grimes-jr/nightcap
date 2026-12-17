"""Apply to a copy of the exact previous public wiki. Input and output are separate."""
from pathlib import Path
from html import escape, unescape
import json,sys,csv,re,collections
source,w=map(Path,sys.argv[1:3])
root=Path(__file__).resolve().parents[3]
data=json.loads(Path(__file__).with_name('public.json').read_bytes())
dungeons=json.loads((root/'config/kunark-expeditions.json').read_bytes())
points=json.loads((root/'config/kunark-waypoints.json').read_bytes())
def article(k,fn):
 p=Path('articles')/(k+'.json')
 a=json.loads((source/p).read_bytes())
 a['body']=fn(a['body'])
 a['updated']='2026-12-17'
 (w/p).write_bytes((json.dumps(a,ensure_ascii=False,indent=2)+'\n').encode())
def loc(t):
 x,y,z=map(float,t)
 return f'<code>{y:g}, {x:g}, {z:.1f}</code>'
def link(k,t):return f'<a href="{k}.html">{escape(t)}</a>'
def add(k,s):article(k,lambda b:s+b)
classes='WAR CLR PAL RNG SHD DRU MNK BRD ROG SHM NEC WIZ MAG ENC BST BER'.split()
vendor=collections.defaultdict(list)
for v in data['vendors']:vendor[classes[int(v[0])-99300]].append(v)
catalog=list(csv.DictReader((root/'config/kunark-classes.csv').open(encoding='utf8')))
require='Complete <a href="personal-progression.html">The Road to Kunark</a> on this character. Reopen the class merchant in the East Commonlands tunnel.'
direction='Use <code>/loc</code> in the game. Coordinates below are in Y, X, Z order.'
vlist=''
for cls in classes:
 vs=vendor[cls]
 name=vs[0][1].replace('_',' ')
 title=vs[0][2].split(':')[0]
 slug='kunark-'+cls.lower()
 expected=[r for r in catalog if r['class']==cls and r['decision'] in ('allow','continuity') and 'vendor' in r['route']]
 assert [(r['id'],r['items'].split('|')[0]) for r in expected]==[(v[-1],v[-2]) for v in vs]
 vlist+=f'<li>{link(slug,title)} · {name} · {loc(vs[0][3:6])} · {len(vs)} additions</li>'
 def annotate(body):
  def note(m):
   marker=m.group(0)
   return marker+' · '+name+' (East Commonlands)'
  body,n=re.subn(' · Merchant(?= — |</li>)',note,body)
  assert n==len(vs),(cls,n,len(vs))
  return body.replace('<h2 id="epic">',f'<h2 id="vendor">Tunnel merchant</h2><p><strong>{name}</strong> sells {n} Kunark entries at {loc(vs[0][3:6])}. {require}</p><p>Buy before the listed level if you wish. You must meet the class and level requirements to learn the ability.</p><h2 id="epic">')
 article(slug,annotate)
shop=f'<h2 id="kunark-vendors">Kunark merchants in the tunnel</h2><p>{require}</p><p>The 16 merchants sell 210 additional class entries. Select a class to see its spells, songs and disciplines by level.</p><p>{direction}</p><ul>{vlist}</ul><p>Classic stock and prices are unchanged. You still obtain drops and exchange rewards from their original sources.</p>'
article('kunark-classes',lambda b:b.replace('<h2',shop+'<h2',1))
article('tunnel',lambda b:b.replace('</p>','</p>'+shop,1))
travel='<a href="kunark-travel.html#crystals">Crystal and Keeper locations</a>'
runs='<a href="dungeon-modes.html#kunark-runs">Kunark boss checklists</a>'
vendors='<a href="kunark-classes.html#kunark-vendors">Tunnel merchants</a>'
quick=f'<p class="k-lead">{vendors} · {runs} · {travel}</p>'
nav=f'<p>After the final hail, buy class abilities in the tunnel and start private runs in ten Kunark dungeons.</p>{quick}'
article('kunark',lambda b:b.replace('</p>','</p>'+nav,1))
article('index',lambda b:b.replace('</p>','</p>'+quick,1))
add('features','<h2 id="kunark-services">Kunark services</h2>'+nav)
add('recent-changes','<h2 id="kunark-services">December 17, 2026 · Kunark merchants, dungeons and crystals</h2>'+nav+'<p>Find 26 Kunark destinations to earn the Kunark Pathfinder title. The original 74 still earn the Explorer title.</p>')
article('travel',lambda b:quick+b.replace('all 21 dungeon Keepers','21 Classic and 10 Kunark dungeons').replace('Existing legacy runs keep their original behavior until expiry or reset.', 'For an old reservation, return to the public Keeper and confirm Reset before you choose a new mode.'))
encounters=''
for i,d in enumerate(dungeons):
 for mode in (0,1):
  task=9746+2*i+mode
  assert [r[3] for r in data['tasks'] if int(r[0])==task]==[t['name'] for t in d['bosses']]
 names=[escape(t['name']) for t in d['bosses']]
 encounters+=f'<h3 id="run-{d["short"]}"><a href="kunark-travel.html#loc-{d["short"]}">{escape(d["name"])}</a></h3><p>Defeat {", ".join(names[:-1])}. The final boss is <strong>{names[-1]}</strong>.</p>'
section=f"""<h2 id="kunark-runs">Kunark boss checklists</h2>
<p>Hail the public Instance Keeper after you unlock Kunark. {travel} lists every entrance. Choose <strong>Raid</strong> or <strong>Grind</strong> to start. Use <strong>Enter</strong> to return or <strong>Join</strong> to follow your group leader.</p>
<p>For an old reservation, leave the instance and recover any corpse first. Choose <strong>Reset</strong> and then <strong>Confirm Reset</strong> within 30 seconds. This releases only your old access. Choose a mode again.</p>
<p>Open the Quest window to track your own kills. In Raid, defeat all listed enemies before the final boss, in any order. Defeated enemies stay dead. In Grind, all objectives are available from the start and enemies respawn.</p>
<p>Get personal credit for every objective to earn one item from the shared reward pool for that dungeon’s level range. Grind gives Normal quality. Raid gives Polished (90%) or Ascended (10%). Bosses keep their normal loot. The Classic exclusive designs do not drop here.</p>
<p>Use <strong>Status</strong> to check progress. If your inventory was full, make room and choose <strong>Claim Rewards</strong>.</p>
{encounters}<p>Veeshan’s Peak is a public raid. See <a href="kunark-raids.html">the five guardians and Phara Dar</a>.</p>"""
def dungeon(b):
 b=b.replace('21 Classic dungeons','21 Classic and 10 Kunark dungeons').replace('35% more HP, 15% more damage; defeated enemies do not return','Normal health and damage. Defeated enemies do not return')
 b=b.replace('<h2 id="credit">',section+'<h2 id="credit">',1)
 return b.replace('Shared rewards and exclusive drops','Shared rewards and Classic exclusive drops')
article('dungeon-modes',dungeon)
wp="""<p>Approach a glowing crystal in the public zone. Hail the Waypoint Master in the East Commonlands tunnel to return to an attuned destination.</p>
<p>Find the original 74 destinations to earn <strong>the Explorer</strong>. Find all 26 Kunark destinations to earn <strong>the Kunark Pathfinder</strong>. Each character tracks these titles separately.</p>
<p>Karnor’s Castle, Kurn’s Tower and City of Mist have two entrances with crystals. Either crystal unlocks the same destination. Recall takes you to the first location listed.</p>"""
locations=''
for point in sorted(points,key=lambda p:p['zone']):
 z=point['id']; matches=[r for r in data['points'] if int(r[0])==z]
 assert len(matches)==1+len(point['secondary'])+len(point['keepers'])
 assert all(abs(float(a)-b)<.02 for a,b in zip(matches[0][6:9],point['crystal']))
 label=escape(matches[0][1]); key=point['zone']
 markers=[loc(r[2:5]) for r in matches if r[5]=='999240']
 keepers=[loc(r[2:5]) for r in matches if r[5]!='999240']
 assert markers==list(map(loc,[point['crystal']]+point['secondary'])) and keepers==list(map(loc,point['keepers']))
 locations+=f'<h3 id="loc-{key}">{label}</h3><p>Crystal · {" or ".join(markers)}</p>'
 if keepers:locations+=f'<p>Instance Keeper · {" or ".join(keepers)} · <a href="dungeon-modes.html#run-{key}">Boss checklist</a></p>'
 if z==108:locations+='<p>Level 55 is required for entry and recall. The crystal is outside the sealed hall. No private runs.</p>'
article('kunark-travel',lambda b:b+f'<h2 id="crystals">Crystals and Instance Keepers</h2>{wp}<p>{direction} The two lists use the same entrance order. Only the ten dungeons with Keeper locations offer private runs.</p>'+locations)
article('waypoints',lambda b:wp+quick+b[b.index('<h2'):])
article('kunark-raids',lambda b:b.replace('</p>','</p><p>The public entrance crystal also requires level 55 for recall. It does not bypass the seal. '+travel+'</p>',1))
