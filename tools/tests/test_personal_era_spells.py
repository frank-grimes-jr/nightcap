"""Compile actual action gates; policy storage is tested by its owning module."""
import unittest
import test_multiclass_spell_access
from test_gameplay_policies import ZONE


class PersonalEraSpells(unittest.TestCase):
    compile_and_run = test_multiclass_spell_access.SpellAccess.compile_and_run

    def test_memorization_preserves_scribing_and_forgetting(self):
        source = (ZONE / 'client_process.cpp').read_text(encoding='utf-8')
        start = source.index('\t// Learning remains available early;')
        gate = source[start:source.index('\tswitch (m->scribing)', start)]
        self.compile_and_run(r'''
#include <cassert>
#include <cstdint>
struct Client;
namespace NightcapProgression { bool AllowsSpell(Client*, uint32_t); }
namespace Chat { enum { Red }; }
enum { memSpellScribing, memSpellMemorize, memSpellForget };
struct Client {
 bool allowed=false; int queries=0, messages=0, scribes=0, mems=0, forgets=0;
 struct Request { int scribing; uint32_t spell_id=4; };
 void Message(int,const char*) { ++messages; }
 void Run(int action) { Request request{action}; auto m=&request;
''' + gate + r'''
 switch(m->scribing) {
 case memSpellScribing: ++scribes; break;
 case memSpellMemorize: ++mems; break;
 case memSpellForget: ++forgets; break;
 }
 }
};
bool NightcapProgression::AllowsSpell(Client* c,uint32_t id) {
 assert(id==4); ++c->queries; return c->allowed;
}
int main() {
 Client c; c.Run(memSpellScribing);c.Run(memSpellForget);
 assert(c.scribes==1 && c.forgets==1 && c.queries==0);
 c.Run(memSpellMemorize); assert(c.mems==0 && c.queries==1 && c.messages==1);
 c.allowed=true;c.Run(memSpellMemorize);assert(c.mems==1);
 c.allowed=false;c.Run(memSpellMemorize);assert(c.mems==1);
}
''')

    def test_gem_cast_revalidates_era_class_level_and_slot(self):
        source = (ZONE / 'client_packet.cpp').read_text(encoding='utf-8')
        start = source.index('\t/* Memorized Spell */', source.index('void Client::Handle_OP_CastSpell('))
        body = source[start:source.index('\t/* Spell Slot or Potion Belt Slot */', start)]
        self.compile_and_run(r'''
#include <cassert>
#include <cstdint>
#include <initializer_list>
using uint16=uint16_t;
struct Client;
namespace NightcapProgression { bool AllowsSpell(Client*, uint32_t); }
namespace EQ { namespace spells { enum { SPELL_GEM_COUNT=12 }; } }
namespace Chat { enum { Red }; }
bool IsValidSpell(uint16 id) { return id==4; }
struct Slots { int reads=0; uint16 values[12]={4};
 uint16 operator[](unsigned i) { assert(i<12);++reads;return values[i]; }
};
struct Client {
 struct { unsigned slot=0;uint16 spell_id=4;unsigned target_id=0; } request;
 struct { Slots mem_spells; } m_pp;
 unsigned casts=0,interrupts=0,queries=0,level=17,required=17;
 bool allowed=false;
 uint8_t GetSpellMinLevel(uint16) { return required; }
 unsigned GetLevel() { return level; }
 void InterruptSpell(uint16=0) { ++interrupts; }
 void Message(int,const char*) {}
 void CastSpell(uint16,unsigned,unsigned) { ++casts; }
 void Run() { auto castspell=&request;auto slot=request.slot;
''' + body + r'''
 }
};
bool NightcapProgression::AllowsSpell(Client* c,uint32_t id) {
 assert(id==4);++c->queries;return c->allowed;
}
int main() {
 Client c;c.Run();assert(c.casts==0 && c.interrupts==1 && c.queries==1);
 c.allowed=true;c.Run();assert(c.casts==1);
 c.allowed=false;c.Run();assert(c.casts==1);
 c.allowed=true;c.required=255;c.Run();assert(c.casts==1);
 c.required=18;c.Run();assert(c.casts==1);
 c.required=17;c.request.spell_id=5;c.Run();assert(c.casts==1);
 c.request.spell_id=4;
 for(unsigned slot : {12u,16u,255u,65535u}) {
  auto reads=c.m_pp.mem_spells.reads;c.request.slot=slot;c.Run();
  assert(c.m_pp.mem_spells.reads==reads && c.casts==1);
 }
}
''')

    def test_discipline_denial_precedes_cost_and_timer(self):
        source = (ZONE / 'effects.cpp').read_text(encoding='utf-8')
        start = source.index('\tif (!NightcapProgression::AllowsSpell(this, spell_id))', source.index('bool Client::UseDiscipline('))
        end = source.index('\tif(GetEndurance()', start)
        gate = source[start:end]
        self.assertLess(start, source.index('pTimerType DiscTimer', start))
        self.compile_and_run(r'''
#include <cassert>
#include <cstdint>
struct Client;
namespace NightcapProgression { bool AllowsSpell(Client*, uint32_t); }
namespace Chat { enum { Red }; }
struct Client {
 bool allowed=false;int cost=0,timer=0;
 void Message(int,const char*) {}
 bool Run(uint32_t spell_id) {
''' + gate + r'''
 ++cost;++timer;return true;
 }
};
bool NightcapProgression::AllowsSpell(Client* c,uint32_t id) { assert(id==4585);return c->allowed; }
int main() {
 Client c;assert(!c.Run(4585));assert(c.cost==0 && c.timer==0);
 c.allowed=true;assert(c.Run(4585));assert(c.cost==1 && c.timer==1);
 c.allowed=false;assert(!c.Run(4585));assert(c.cost==1 && c.timer==1);
}
''')


if __name__ == '__main__':
    unittest.main()
