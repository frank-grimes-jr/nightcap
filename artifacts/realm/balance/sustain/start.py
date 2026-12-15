from setup import *
o=a/'sustain'
s=go('cat','tenacity.py').decode().replace('out=root/\'evidence\'',"out=root/'sustain_runs'").replace('sys.argv[1]}-','policy}-').replace("['./zone'","['./sustain'").replace('def call(mode','def call(policy,mode').replace('NIGHTCAP_BALANCE_RNG_SEED=str(seed)','NIGHTCAP_BALANCE_RNG_SEED=str(seed),**rules[policy]')
s=s[:s.index('def batch')]+"""
rules={'control':{},'early':dict(QA_HEAL='70'),'resource':{},'both':dict(QA_HEAL='70'),'later':dict(QA_TEN='45')}
def batch(i):
 for policy in rules:
  for seed in range(1,4):
   for boss in bosses[::-1]:
    if boss<108509:continue
    call(policy,600 if i==7 else 1640,i,2,boss,seed,9)
with cf.ThreadPoolExecutor(2) as ex:list(ex.map(batch,[7,12]))
"""
s=s.replace('**rules[policy]','**rules[policy],QA_MEND=str(int(i==7 and policy in ("resource","both"))),QA_RESERVE=str(1500 if i==12 and policy in ("resource","both") else 0)')
(o/'run.py').write_text(s)
put(b,t+'/sustainrun.py',s.encode())
print(go('sh','-ec','mkdir -p sustain_runs; test -x sustain; python3 sustainrun.py >sustain.log 2>&1;tail -3 sustain.log'))
