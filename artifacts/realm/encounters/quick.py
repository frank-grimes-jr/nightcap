exec(open('view.py').read().split('print(')[0])
routes=read('spawns')
loot=read('loot')
print('raid',sum(r[23]=='1' for r in npcs),'levels',Counter((r[4],r[36]) for r in npcs).most_common(4))
print('duplicates',len(loot)-len(set((r[0],r[2],r[7]) for r in loot)))
print('limits',Counter((r[5],r[6],r[10]) for r in loot).most_common(12))
print('times',Counter((r[11],r[12]) for r in routes).most_common(4))
print('boss ID  level HP max_dmg AC slow% spell melee-delay respawn variance weight')
for r in npcs:
 if r[23]=='1' or r[1] in ('103200','89000','88047','90000','104038'):
  print(r[1],r[2],*[r[i] for i in (3,7,12,15,22,26,14)],[(a[1],a[4],a[5],a[10]) for a in routes if a[13]==r[1]][:3])
print('VP loot',[(r[8],r[3],r[5],r[6],r[9]) for r in loot if r[0]=='108510'][:15])
