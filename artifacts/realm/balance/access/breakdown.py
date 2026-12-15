from setup import *
s=go('cat','access_effects.cpp').decode()
j=s.index('int64 Mob::GetActSpellHealing')
prefix,s=s[:j],s[j:]
for m,line in enumerate(['int64 base_value = value;', '// Instant Heals','//Using IgnoreSpellDmgLvlRestriction','if (target) {\n\t\t\tvalue += value * target->GetHealRate()', 'value *= critical_modifier;', 'if (heroic && !from_buff_tic) { value = GetNightcapHeroicSpellValue(spell_id, value, true); }']):
 s=s.replace(line,'if(spell_id==1613)fprintf(stderr,"step'+str(m)+' %lld HA %d\\n",(long long)value,(int)GetHealAmt());\n'+line,1)
put(b,t+'/ladder.cpp',(prefix+s).encode())
s=go('cat','roleslink.py').decode().replace('compile("roles_h")','compile("ladder")').replace("str(u.ROOT/('access_'+name+'.o'))","str(u.ROOT/('ladder.o' if name=='effects' else 'access_'+name+'.o'))").replace('rolesprobe','ladderprobe')
put(b,t+'/ladderlink.py',s.encode())
s=go('cat','runmatch.py').decode().replace('rolesprobe','ladderprobe').replace('matchedruns','ladderrun')
s=s[:s.index('def batch')]+"call('tap2',108513,1)"
put(b,t+'/ladderrun.py',s.encode())
print(go('sh','-c','python3 ladderlink.py >ladder.log 2>&1 && python3 ladderrun.py;head -2 ladder.log;grep -E "step[0-5] " ladderrun/*.log |head -12').decode())
