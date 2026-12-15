exec(open('artifacts/realm/pick.py').read().split('for i in sorted(kt)')[0])
print(sql("select zone,doorid,keyitem,lockpick from doors where zone='charasis' and doorid in (8,10,11,35,40,46);select id,name from items where id in (1613,5467,55493);select group_concat(name) from character_data;"))
for i in sorted(k):
 ns=[s for l,z,n,s in k[i] if any(t in s.lower() for t in ['fayded','severil','goren','talen','drusell','overking','queen_vel','prince_sel','venril_s','trakanon'])]
 if ns and not 4515<=i<=4577 or 11580<=i<=11635 or kt[i]['classes'] in (15360,64) and kt[i]['slots'] in (131072,262144,1536,4,4096):
  print(i,kt[i]['name'],kt[i]['classes'],kt[i]['slots'],min(k[i])[0],ns[:1],i in c,sum(i+t in kt for t in range(0,800000,200000)))
