from setup import *
o=a/'sustain'
assert d('network','inspect',h,'--format','{{.Internal}}').strip()==b'true'
assert query("select id,hp_regen_rate from npc_types where id between 108509 and 108513 or id=108517 order by id")==sql("select id,hp_regen_rate from npc_types where id between 108509 and 108513 or id=108517 order by id")
s=go('cat','native_runtime.cpp').decode()
s=s.replace('class BalanceMeleeReturn {','''static int qa_setting(const char *key, int fallback) {
 const char *value=std::getenv(key); return value ? std::atoi(value) : fallback;
}
class BalanceMeleeReturn {''')
s=s.replace('c->GetHPRatio() < 55 && c->GetMana() >= spells[heal_spell].mana','c->GetHPRatio() < qa_setting("QA_HEAL",55) && c->GetMana() >= spells[heal_spell].mana')
s=s.replace('const bool request_mend = wpm &&','const bool request_mend = (wpm || (qa_setting("QA_MEND",0) && c->IsMulticlassMember(7))) &&')
s=s.replace('sustain && c->GetHPRatio() >= 80','sustain && c->GetHPRatio() >= qa_setting("QA_TEN",80)')
s=s.replace('c->GetHPRatio() < 55 ? heal : nuke','c->GetHPRatio() < qa_setting("QA_HEAL",55) ? heal : nuke')
s=s.replace('&& c->GetMana() >= spells[spell].mana) {','&& c->GetMana() >= spells[spell].mana + (spell==heal ? 0 : qa_setting("QA_RESERVE",0))) {')
assert s.count('QA_RESERVE')==1
(o/'sustain.cpp').write_text(s)
put(b,t+'/sustain.cpp',s.encode())
src=go('cat','rotate.py').decode().replace('rotation','sustain').replace("'rotate'","'sustain'")
(o/'compile.py').write_text(src)
put(b,t+'/sustainbuild.py',src.encode())
print(go('sh','-ec','python3 sustainbuild.py >sustainbuild.log 2>&1;tail -1 sustainbuild.log'))
