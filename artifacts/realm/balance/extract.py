from setup import *
s=(a/'summary.py').read_text(encoding='utf-8-sig').replace("parts=list(map(int,f.stem.split('-')))","parts=list(map(int,f.stem.split('-')[-6:]))").replace("row=dict(boss=name","row=dict(series=f.stem.split('-')[0] if len(f.stem.split('-'))==7 else 'baseline',boss=name").replace('for k in sorted(set((','for k in sorted(set((r["series"],').replace('if (r[','if (r["series"],r[')
s=s.replace("mode=parts[0]", "mode=parts[0]")
(a/'final.py').write_text(s)
put(b,t+'/final.py',s.encode())
print(go('sh','-c','wc -l current2.log active.log; python3 final.py').decode())
