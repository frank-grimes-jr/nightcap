exec(open('artifacts/realm/listgear.py').read().split("print(run")[0])
for i in sorted(kt):
 if i<100000 and (4515<=i<=4579 or 5460<=i<=5467 or 55493<=i<=55500 or 1610<=i<=1616):print(i,kt[i]['name'].split()[0],kt[i]['classes'],min(k[i])[0],i in c)
for n,s in sorted({(n,s) for i in k for l,z,n,s in k[i] if z!='veeshan' and (l>=60 or any(t in s.lower() for t in ['fayded','severil','goren','talen','drusell','overking','queen_vel','prince_sel']))}):
 print(n,s,' '.join(str(i) for i in sorted(k) if any(n==a for _,_,a,_ in k[i])))
