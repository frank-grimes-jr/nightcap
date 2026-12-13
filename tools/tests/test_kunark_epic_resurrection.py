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


if __name__ == "__main__":
    unittest.main()
