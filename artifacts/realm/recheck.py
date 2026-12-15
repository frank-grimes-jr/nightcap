exec(open('artifacts/realm/pick.py').read().split('for i in sorted(kt)')[0])
groups={'class':[*range(4515,4578),*range(5460,5467),*range(55494,55501)],'crescent':[1610,1611,1612,1614,1615,1616],'silk':[1414,1608,1629,5819,62227],'raid':[1606,1624,1626,1627,4132,4133,4138,4582,5624,5708,5840,5841,6478,6606,*range(6674,6680),7276,9206,10383,*range(11584,11589),11668,14709,62233,62238,62241]}
ids=','.join(str(i) for group in groups.values() for i in group)
for role,group in groups.items():
 for i in group:
  if i in c or any(z=='veeshan' for l,z,n,s in k[i]) or any(i+t not in kt for t in range(0,800000,200000)): print('exclude',i)
print(sql(f"""select distinct m.item from merchantlist m join npc_types n on n.merchant_id=m.merchantid join spawnentry e on e.npcID=n.id join spawn2 s on s.spawngroupID=e.spawngroupID join zone z on z.short_name=s.zone where z.expansion=0 and m.item in ({ids});
select id,name,slots from items where id in (1613,201613,401613,601613);
select count(*) from items where id in ({ids});"""))
print(run(g,'sh','-c','cd quests; grep -rhE "(summonitem|summon_item|SummonItem).{0,10}[^0-9]('+ids.replace(',','|')+')[^0-9]" '+' '.join({z for v in c.values() for l,z,n,s in v}|{'global'})+' 2>/dev/null|head -12').decode())
print(run(b,'sh','-c',f'cd {w}; grep -inE "Trakanon Idol|Key to Charasis|20884|69311|KeyRingCheck" source/zone/*.cpp|head -12').decode())

