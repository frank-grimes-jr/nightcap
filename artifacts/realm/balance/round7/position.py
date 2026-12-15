from setup import *
import copy
o=a/'round7'
s=go('cat','review7_c.cpp').decode()
start=s.index('json NightcapBalanceEncounter(Client *c, const json &input)\n{')
idx=s.index('const bool moving = return_to_melee',start)
end=s.index('const bool request_mend =',idx)
last=s.index('prior_cast = c->CastingSpellID();',end)
s=s[:idx]+'''const bool moving=false;
 if(npc_id!=89173)throw std::runtime_error("Nonraid practice only");
 npc->SetHP(npc->GetMaxHP());
 const auto facing=npc->CalculateHeadingToTarget(c->GetX(),c->GetY());
 npc->SetHeading(input.value("rear",false) ? (facing>=256 ? facing-256 : facing+256) : facing);
 '''+s[s.index('if(special6>0',idx):s.index('if(special6==-1)',idx)]+'''
 if(!c->Process())throw std::runtime_error("practice failed");
 '''+s[last:]
s=s.replace('attack->pBuffer[0] = 1;','attack->pBuffer[0] = 0;')
put(b,t+'/position7_c.cpp',s.encode())
s=go('cat','review7link.py').decode().replace('review7_c','position7_c').replace('review7probe','position7probe').replace('["review7_h","position7_c"]','["position7_c"]')
put(b,t+'/position7link.py',s.encode())
p=json.loads((o/'cases.json').read_text())
cases={}
for k in ['rng1','rogue1','rogue2','zerk1','zerk2']:
 for side in (['front','rear'] if k.startswith('rogue') else ['front']):
  x=copy.deepcopy(p[k]);x['encounter'].update(duration_ms=60000,rear=side=='rear')
  cases[k+side]=x
put(b,t+'/practice7.json',json.dumps(cases).encode())
s=(o/'run.py').read_text().split('def batch')[0].replace('round7','practice7').replace('review7probe','position7probe')+"""
for k in cases:
 for seed in range(1,6):
  if not call(k,89173,seed):break
"""
put(b,t+'/practice7.py',s.encode())
print(go('sh','-c','python3 position7link.py >position7link.log 2>&1 && python3 practice7.py >practice7.log 2>&1;grep "error:" position7_c.err|head;tail -3 practice7.log').decode())
