from setup import *
o=a/'raid'
s=(a/'triage/matrix.py').read_text().replace("out=root/'triage_runs'","out=root/sys.argv[1]").replace("['./triage'","['./'+sys.argv[2]").replace('src=root/(name+', 'src=root/(sys.argv[1]+name+').replace('target=root/(name+', 'target=root/(sys.argv[1]+name+').replace("target.replace(out/target.name);src.replace(out/src.name)","target.replace(out/(name+'.json'));src.replace(out/(name+'.in'))")
s=s.replace("if policy in ('resist','combo','stack'):","if policy not in ('plain','def','evade'):").replace('[-12:]','[-(21 if policy=="cap" else 12):]').replace('assert len(drop)==12','assert len(drop) in (12,21)').replace("if policy=='stack':","if policy=='cap':").replace('[1284,1285,1286];b[\'aa_budget\']=218','[1284,1285];b["aa_budget"]=200').replace("policy in ('urgent','combo')","policy in ('fast','cap','protect','dodge')").replace('i==12 and policy in ("resource","both")','i==12').replace('**rules[policy]',"QA_HEAL='70' if i==12 else '55',QA_DISC=str(4503 if i==12 or policy in ('evade','dodge') else 4499 if policy in ('def','protect') else 0)")
s=s[:s.index('rules={')]+"""
out=root/sys.argv[1];out.mkdir(exist_ok=True)
def batch(job):
 base,i,plans=job
 for policy in plans:
  for seed in range(1,4):
   for boss in bosses[2:]:
    call(base,policy,600 if i==7 else 1640,i,2,boss,seed,9)
jobs=[(936500,7,['plain','fast']),(936700,7,['def','protect']),(936800,7,['evade','dodge','cap']),(936500,12,['fast']),(936700,12,['cap']),(936800,12,['steady'])]
with cf.ThreadPoolExecutor(6) as ex:list(ex.map(batch,jobs))
"""
(o/'run.py').write_text(s);put(b,t+'/raidmatrix.py',s.encode())
print(go('sh','-ec','python3 raidmatrix.py raidpre triage >raidpre.log 2>&1;tail -2 raidpre.log'))
