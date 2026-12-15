from setup import *
o=a/'round5'
assert query('select count(*) from character_data')=='0' and d('network','inspect',h,'--format','{{.Internal}}').strip()==b'true'
s=go('cat','roles_h.cpp').decode().replace('const bool supported = study','const bool supported = (policy=="melee_heal" && build.at("classes")==json::array({3,1,7})) || study')
put(b,t+'/round_h.cpp',s.encode())
s=go('cat','access_spells.cpp').decode()
i=s.index('if(spell_id!=1613 || !std::getenv("QA_NO_COST"))')
s=s[:i]+'''if(spell_id==1613 && std::getenv("QA_TAP_RATE")) {int rate=std::atoi(std::getenv("QA_TAP_RATE"));mana_cost -= mana_cost*KunarkSustain::Points(KunarkSustain::Equipped(CastToClient(), opponent))*rate/100;} else '''+s[i:]
put(b,t+'/round_spells.cpp',s.encode())
s=go('cat','roleslink.py').decode().replace('roles_h','round_h').replace('rolesprobe','roundprobe').replace('compile("round_h")','with cf.ThreadPoolExecutor(2) as ex:list(ex.map(compile,["round_h","round_spells"]))').replace("('access_'+name", "(('round_' if name=='spells' else 'access_')+name")
put(b,t+'/roundlink.py',s.encode())
print(go('sh','-c','python3 roundlink.py >roundlink.log 2>&1;tail -3 roundlink.log').decode()[:300])
