from setup import *
o=a/'access'
def send(n,s):
 (o/n).write_text(s,encoding='utf8')
 put(b,t+'/'+n,s.encode())
s=go('cat','deep_harness.cpp').decode()
s=s.replace('const bool supported = diagnostic_cast ||','''const bool study=build.at("profile")=="access" && policy=="caster_heal" && c->IsMulticlassMember(2) && dd>0 && dd<2000 && c->GetSpellMinLevel(dd)<=60;
                const bool supported = study || diagnostic_cast ||''')
s=s.replace('throw std::runtime_error("Native AA purchase gate rejected rank " + id.dump());','''if (build.at("profile")=="access" && rank && rank->cost>=0)continue;
                throw std::runtime_error("Native AA purchase gate rejected rank " + id.dump());''')
send('access_h.cpp',s)
s=go('cat','combined.cpp').decode().replace('id!=1676','id!=1676 && id!=1574').replace('c->GetClassPet(13)','c->GetClassPet(10)')
s=s.replace('uint32 retry=0;',"""uint32 retry=0, nextdebuff=0, nextcan=0;
const int debuff=input.value("debuff",0), can=input.value("can",0);
if(debuff){if(c->GetSpellMinLevel(debuff)>60)throw std::runtime_error("Illegal debuff"); c->GetPP().mem_spells[5]=debuff;}
if(can){if(c->GetSpellMinLevel(can)>60)throw std::runtime_error("Illegal Cannibalize");c->GetPP().mem_spells[6]=can;}""")
s=s.replace('96 : secondary &&','96 : debuff && ms>=nextdebuff && !npc->FindBuff(debuff) ? debuff : secondary &&').replace('? secondary : nuke;', '? secondary : can && ms>=nextcan && c->GetHPRatio()>78 && c->GetMana()*100<c->GetMaxMana()*60 ? can : nuke;')
s=s.replace('spell==96) ? 0','spell==96 || spell==can) ? 0').replace('spell==96) ? c->GetID()', 'spell==96 || spell==can) ? c->GetID()').replace('spell==secondary ? 4 : 0','spell==secondary ? 4 : spell==debuff ? 5 : spell==can ? 6 : 0')
s=s.replace('if(secondary && spell==secondary)retry=', 'if(spell==can)nextcan=ms+6500; if(spell==debuff)nextdebuff=ms+45000; if(secondary && spell==secondary)retry=')
s=s.replace('{"npc_mana",npc->GetMana()}', '{"npc_mana",npc->GetMana()},{"slow",npc->FindBuff(1588)},{"malo",npc->FindBuff(1578)},{"bane",npc->FindBuff(1590)}')
send('access_c.cpp',s)
for name in ['attack','effects','spells']:
 s=run(b,'cat',w+'/source/zone/'+name+'.cpp').decode()
 if name=='attack':
  s=s.replace('attacker->HealDamage(healed);','''if(spell_id!=1613 || !std::getenv("QA_SKIP_TAP"))attacker->HealDamage(healed);''').replace('healed = RuleB(Spells, CompoundLifetapHeals) ?', 'healed = !(spell_id==1613 && std::getenv("QA_SIMPLE_TAP")) && RuleB(Spells, CompoundLifetapHeals) ?')
 elif name=='effects':
  s=s.replace('target && KunarkSustain::Direct(spell_id)','target && !(spell_id==1613 && std::getenv("QA_NO_DD")) && KunarkSustain::Direct(spell_id)')
 else:
  s=s.replace('mana_cost = KunarkSustain::Preserve','if(spell_id!=1613 || !std::getenv("QA_NO_COST"))mana_cost = KunarkSustain::Preserve')
 send('access_'+name+'.cpp',s)
s=go('cat','combolink.py').decode().replace("compile('combined')","with cf.ThreadPoolExecutor(3) as ex:list(ex.map(compile,['access_h','access_c','access_attack','access_effects','access_spells']))").replace('combozone','accessprobe').replace('deep_harness.o','access_h.o').replace('combined.o','access_c.o').replace("args[args.index('-o')", """for name in ['attack','effects','spells']:args[args.index('zone/CMakeFiles/zone.dir/'+name+'.cpp.o')]=str(u.ROOT/('access_'+name+'.o'))
args[args.index('-o')""")
send('accessbuild.py',s)
print(go('sh','-c','python3 accessbuild.py >accessbuild.log 2>&1;grep -m2 "error:" access_*.err|head;tail -2 accessbuild.log').decode())
