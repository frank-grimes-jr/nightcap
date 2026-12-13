"""Exercise the server item cast gate with the actual Kunark epic catalog."""
import unittest
import test_free_trade as native


class EpicClickTests(unittest.TestCase):
    def test_click_permissions(self):
        spells = (native.CODE / "zone/spells.cpp").read_text(encoding="utf-8")
        mods = (native.CODE / "zone/client_mods.cpp").read_text(encoding="utf-8")
        inv = (native.CODE / "zone/inventory.cpp").read_text(encoding="utf-8")
        gate = native.body(spells, "bool Mob::CheckItemRaceClassDietyRestrictionsOnCast(")
        membership = native.body(mods, "bool Client::IsMulticlassMember(")
        equip = native.body(mods, "bool Client::CanEquipItem(")
        earn = native.body(inv, "bool Client::CanEarnEpic(")
        native.FreeTradeTests.compile_run(self, r"""
#include "common/kunark_epics.h"
#include <array>
#include <cassert>
#include <string>
using uint8 = uint8_t;
using uint32 = uint32_t;
namespace EQ {
namespace invslot { constexpr uint32 slotPowerSource=21, EQUIPMENT_END=22; }
namespace versions { enum class ClientVersion { SoF, RoF }; }
namespace item { enum { ItemEffectEquipClick=4, ItemEffectClick2=5 }; }
struct ItemData {
    uint32 ID=0, Classes=0, Slots=0;
    const char *Name="test";
    struct { int Type=5, Effect=0; } Click;
    bool IsEquipable(int race, uint8 cls) const {
        return race==1 && cls && (Classes & (1u<<(cls-1)));
    }
};
struct ItemInstance {
    ItemData data;
    const ItemData *GetItem() const { return &data; }
};
}
namespace Chat { enum { Red, Yellow }; }
enum { MUST_EQUIP_ITEM, CANNOT_USE_ITEM };
namespace fmt { template<class... T> std::string format(T...) { return {}; } }
#define RecordPlayerEventLogWithClient(...) (void)message
struct Client {
    EQ::ItemInstance instance;
    std::array<uint8,3> held{1,0,0};
    int era=1, race=1;
    auto GetMulticlassList() const { return held; }
    int GetClass() const { return held[0]; }
    int GetBaseRace() const { return race; }
    bool IsMulticlassMember(uint8 class_id) const;
    bool CanEquipItem(const EQ::ItemData*) const;
    bool CanEarnEpic(int);
    auto ClientVersion() const { return EQ::versions::ClientVersion::RoF; }
    Client &GetInv() { return *this; }
    EQ::ItemInstance *GetItem(uint32) { return &instance; }
    void Message(int,const char*) {}
};
namespace NightcapProgression { int EffectiveEra(Client *c) { return c->era; } }
struct Mob : Client {
    Client *CastToClient() { return this; }
    void MessageString(int,int) {}
    bool CheckItemRaceClassDietyRestrictionsOnCast(uint32);
};
#ifdef _MSC_VER
// Existing CanEarnEpic validates the integer before passing it to IsMulticlassMember.
#pragma warning(disable:4244)
#endif
""" + membership + "\n" + equip + "\n" + earn + "\n" + gate + r"""
int main() {
    struct Case { uint8 owner; uint32 original, ascended; int effect; };
    const Case cases[] = {
        {2,5532,805532,1524}, {6,20490,820490,1926}, {7,10652,810652,1940},
        {10,10651,810651,1932}, {11,20544,820544,1938}, {12,14341,814341,1931},
        {13,28034,828034,1936}, {14,10650,810650,1939}
    };
    for(auto c:cases) for(auto id:{c.original,c.ascended}) {
        Mob m;
        auto &item=m.instance.data;
        item.ID=id;
        item.Classes=1u<<(c.owner-1);
        item.Click.Effect=c.effect;
        const uint32 slot=c.owner==7?12:13;
        auto click=[&](){return m.CheckItemRaceClassDietyRestrictionsOnCast(slot);};
        for(int index=0;index<3;++index) {
            m.held={1,3,4};
            assert(!click());
            m.held[index]=c.owner;
            assert(click());
            assert(!m.CheckItemRaceClassDietyRestrictionsOnCast(0xffffffff));
            assert(!m.CheckItemRaceClassDietyRestrictionsOnCast(21));
            m.era=0;
            assert(click()==(index==0));
            m.era=1;
            m.held[index]=1;
            assert(!click());
        }
        m.held={1,c.owner,4};
        m.race=2; assert(!click()); m.race=1;
        item.Click.Effect++; assert(!click()); item.Click.Effect--;
        item.ID=600000+c.original; assert(!click()); item.ID=id;
        item.Classes=1u<<2; m.held={1,3,4}; assert(!click());
        item.Classes=1u<<(c.owner-1); m.held={1,3,c.owner};
        item.Click.Type=4; assert(!click());
        m.held={c.owner,3,4}; assert(click());
        assert(!m.CheckItemRaceClassDietyRestrictionsOnCast(23));
    }
}
""")


if __name__ == "__main__":
    unittest.main()
