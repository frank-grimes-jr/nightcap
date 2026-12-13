"""Regression coverage for player corpse defaults and epic resurrection credit."""
import re
import unittest

import test_free_trade as native


class EpicResurrectionTests(unittest.TestCase):
    def test_constructor_defaults_and_saved_resurrection_state(self):
        header = (native.CODE / "zone/corpse.h").read_text(encoding="utf-8")
        source = (native.CODE / "zone/corpse.cpp").read_text(encoding="utf-8")
        loader = native.body(source, "Corpse *Corpse::LoadCharacterCorpse(")
        self.assertIn("c->IsRezzed(cc.is_rezzed);", loader)
        self.assertIn("cc.rezzable,", loader)
        fields = []
        for field in ("m_rez", "m_become_npc"):
            match = re.search(rf"\bbool\s+{field}\b[^;]*;", header)
            self.assertIsNotNone(match)
            fields.append(match.group())
        # Run the actual database refresh and non-GM eligibility checks, stopping
        # before packet construction. The linked diagnostic covers the request.
        cast = native.body(source, "void Corpse::CastRezz(")
        checks = cast[cast.index("const auto &e ="):cast.index("auto outapp =")]
        native.FreeTradeTests.compile_run(self, r"""
#include <cassert>
#include <cstring>
#include <new>

namespace Chat { enum { White }; }
enum { REZZ_ALREADY_PENDING, CORPSE_TOO_OLD };
struct Player {
    bool IsClient() const { return true; }
    Player *CastToClient() { return this; }
    bool GetGM() const { return false; }
    void MessageString(int, int) {}
    void Message(int, const char *) {}
};
struct Row { int id, exp, gm_exp; bool rezzable, is_rezzed; };
struct CharacterCorpsesRepository {
    static Row FindOne(Row row, int) { return row; }
};
struct Corpse {
""" + "\n".join(fields) + r"""
    int m_corpse_db_id=1, m_rezzed_experience=0, m_gm_rezzed_experience=0;
    bool m_is_rezzable=false;
    int request=-1;
    bool IsRezzable() const { return m_is_rezzable; }
    bool IsRezzed() const { return m_rez; }
    void IsRezzed(bool value) { m_rez=value; }
    void cast(Player *caster, Row database) {
        request=-1;
""" + checks + r"""
        request=m_rezzed_experience;
    }
};
int main() {
    Player player;
    for(int fill=0;fill<=1;++fill) {
        alignas(Corpse) unsigned char storage[sizeof(Corpse)];
        std::memset(storage,fill,sizeof(storage));
        auto corpse=new(storage) Corpse;
        assert(!corpse->m_become_npc && !corpse->IsRezzed());
        corpse->cast(&player,{1,10000,20000,true,false});
        assert(corpse->request==10000);
        corpse->cast(&player,{1,10000,20000,true,true});
        assert(corpse->request==0 && corpse->IsRezzed());
        corpse->cast(&player,{1,10000,20000,false,false});
        assert(corpse->request==-1);
        corpse->cast(&player,{0,10000,20000,true,false});
        assert(corpse->request==-1);
        corpse->~Corpse();
    }
}
""")


    def test_acceptance_exact_xp_and_duplicate_reply(self):
        source = (native.CODE / "zone/client_process.cpp").read_text(encoding="utf-8")
        answer = native.body(source, "void Client::OPRezzAnswer(")
        credit = answer[answer.index("const auto percent ="):answer.index("//Was sending")]
        packet = (native.CODE / "zone/client_packet.cpp").read_text(encoding="utf-8")
        handler = native.body(packet, "void Client::Handle_OP_RezzAnswer(")
        guard = handler[handler.index("if (PendingRezzXP"):handler.index("OPRezzAnswer(")]
        self.assertLess(handler.index("OPRezzAnswer("), handler.index("worldserver.RezzPlayer("))
        native.FreeTradeTests.compile_run(self, r"""
#include <cassert>
#include <initializer_list>
#include <cstdint>
using uint64 = uint64_t;
using uint32 = uint32_t;
enum class ExpSource { Resurrection };
struct Spell { int base_value[1]; } spells[2];
struct Reply { int spellid; };
int PendingRezzXP=10000, PendingRezzSpellID=1, completions=0;
uint32 xp=299182600;
bool IsRezzPending(){ return PendingRezzSpellID>0; }
uint32 GetEXP(){ return xp; }
int GetAAXP(){ return 0; }
void SetEXP(ExpSource, uint32 value, int, bool){ xp=value; }
void accept(Reply *r){
    """ + guard + r"""
    int SpellID=r->spellid;
    """ + credit + r"""
    PendingRezzXP=-1;
    PendingRezzSpellID=0;
    ++completions;
}
int main(){
    Reply valid{1}, different{0};
    spells[1].base_value[0]=96;
    accept(&different);
    assert(!completions && IsRezzPending());
    accept(&valid);
    assert(xp==299192200 && completions==1);
    accept(&valid);
    assert(xp==299192200 && completions==1);
    for(int percent: {0, 50, 96, 100, 101}){
        PendingRezzXP=10099; PendingRezzSpellID=1;
        xp=299182600; spells[1].base_value[0]=percent;
        accept(&valid);
        assert(xp==299182600u+(percent>100?0:10099*percent/100));
    }
    PendingRezzXP=10000; PendingRezzSpellID=1;
    xp=UINT32_MAX-1; spells[1].base_value[0]=100;
    accept(&valid);
    assert(xp==UINT32_MAX);
}
""")

if __name__ == "__main__":
    unittest.main()
