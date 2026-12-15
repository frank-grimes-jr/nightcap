from pathlib import Path
import csv,re
o=Path(__file__).parent
dest=Path('docs/qa/kunark')
data={int(r[0]):r for r in csv.reader((o/'items.tsv').open(encoding='utf8'),delimiter='\t') if int(r[0])<100000 or 200000<int(r[0])<700000}
classic={int(r[-1]) for r in csv.reader((o.parent/'progression/routes0.tsv').open(),delimiter='\t')}
prior={int(r['id']) for r in csv.DictReader((dest/'progression.csv').open())}
out=[]
def add(group,ids,stats):
 for i in ids:
  assert i not in classic|prior,i
  r=data[i]
  for tier,suf in enumerate(['',' (Polished)',' (Exalted)',' (Ascended)']):
   assert data[i+200000*tier][1]==r[1]+suf,i
  out.append([i,r[1],r[2],r[3],group,*stats])
for i in range(4968,4992):
 rank={131072:2,262144:1}.get(int(data[i][3]),0)
 if i<4976:v=(35+20*rank,20+15*rank,0,5+5*rank,5 if rank or i==4972 else 0)
 elif i<4984:v=(40+20*rank,0,0,0,10 if rank==2 else 5)
 else:v=(25+15*rank,35+20*rank,5+5*rank,5 if rank else 0,0)
 add('armor',[i],v)
for i,v in {4199:(70,0,0,0,10),5127:(110,75,0,20,15),5128:(65,45,0,15,5),5148:(60,85,15,10,0),5149:(110,150,35,25,0),5723:(200,100,25,20,15),5727:(170,100,15,15,10)}.items():add('chain',[i],v)
add('dalnir',[1613],(15,0,0,0,0))
add('dalnir',[1256,1263],(25,40,0,10,0))
add('citymist',[10345],(35,40,10,10,0))
add('citymist',[1284,1286,1288,1290],(15,0,0,0,0))
add('citymist',[1287],(25,0,0,0,5))
add('kaesora',[2731],(35,45,10,10,0))
add('kaesora',[2732,3250],(40,20,5,0,5))
add('kaesora',[10869,10873],(45,15,5,0,5))
add('frontier',[1912,14715,1194,14758],(45,0,0,0,5))
add('frontier',[10078,14713,14732,14735],(40,55,15,10,0))
add('frontier',[3263,3269,3270],(30,0,0,0,5))
add('frontier',[14712,14714],(40,40,10,5,0))
add('chardok',[5724,5743,5781,5809,5753,5794,67056],(60,0,0,0,10))
add('chardok',[5773,5802,5812,5813],(50,65,15,10,0))
with (dest/'earned.csv').open('w',newline='',encoding='utf8') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow('id name classes slots group hp mana healamt spelldmg attack'.split());w.writerows(out)
print(len(out))

