exec(open('model.py').read().split("save('NPCs'")[0])
print([(n[0],n[1],n[2]) for n in npcs if Counter(t[1] for t in npcs)[n[1]]>1])
print([(r[2],r[3:9]) for r in read('loot') if r[0]=='89154' and r[7] in ('7276','4516')])
for i in ['103200','105153','108510','102112','89154','88073','104038','90000','103080','89000','89001','89144','92067','81205']:
 if i in names:print(names[i],[(a[1],timer(a),pct(share(a)),a[3],a[15]) for a in rts[i]][:3])
print('raids',[(r[2],r[13],r[28]) for r in boss.values() if r[13]!='-1'])
print('triv',sum(r[15]!='0' or r[16]!='0' for r in read('loot')))
print('flags',[(r[2],r[26],r[27],r[32]) for r in boss.values()])
