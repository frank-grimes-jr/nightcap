from lib import *
p=q/'progression'
exec((q/'survey.py').read_text().split('print(sql')[0])
print(run(g,'sh','-c','cd quests; grep -niE "keyring|2088[34]|6931[12]|locked|20601|20602|key to charasis" '+' '.join(z+'/player.*' for z in {z for v in k.values() for l,z,n,s in v}-{'skyfire','charasis'})+' global/global_player.* 2>/dev/null|cut -c1-100; true').decode())
print([(n,name) for (n,name),cnt in Counter((n,s) for i in k for l,z,n,s in k[i] if l>=55 and z!='veeshan').most_common(18)])
for i in sorted(set(k)-set(c)):
 if any(z=='veeshan' for l,z,n,s in k[i]) or i+600000 not in kt: continue
 x=kt[i+600000]
 if 4516<=i<=4578 or 5461<=i<=5467 or 55494<=i<=55500:continue
 if x['classes'].bit_count()==1 or min(k[i])[0]>=55:
  print(i,kt[i]['name'],x['classes'],x['slots'])
