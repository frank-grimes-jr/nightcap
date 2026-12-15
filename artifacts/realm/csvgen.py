exec(open('artifacts/realm/check.py').read().split('ids=')[0])
with open('docs/qa/kunark/progression.csv','w',newline='',encoding='utf8') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['id','name','classes','slots','group','hp','mana','healamt','attack'])
 for role,group in groups.items():
  for i in group:
   x=kt[i];mask=x['classes'];slot=x['slots']
   rank={131072:2,262144:1}.get(slot,0)
   if role=='crescent':stats=[(15,25,35)[rank],0,0,5 if rank else 0]
   elif role=='silk':stats=[(35,55,65)[rank],(50,75,90)[rank],0,0]
   elif role=='class':
    if mask & 546:stats=[(45,85,100)[rank],(60,105,135)[rank],(10,25,30)[rank],0]
    elif mask & 16540:stats=[(55,95,115)[rank],(40,70,90)[rank],(5,15,20)[rank] if mask&16396 else 0,(5,10,10)[rank]]
    else:stats=[(60,105,130)[rank],0,0,(5,10,15)[rank]]
   elif i in (1606,1624,4582,6674,6675,6676,6677,9206):stats=[90 if rank else 55,135 if rank else 95,0,0]
   elif i in (1627,6678,6679,10383,11668):stats=[75,100,25,0]
   elif i in (11585,11586,11587,11588):stats=[100,60,15,5]
   elif i in (6606,14709,62241):stats=[65,60,15,5]
   else:stats=[120 if rank==2 else 80,50 if mask & ~33089 else 0,0,10]
   w.writerow([i,x['name'],mask,slot,role,*stats])
