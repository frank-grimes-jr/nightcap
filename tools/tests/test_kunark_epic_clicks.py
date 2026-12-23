"""Exercise the server item cast gate with the actual Kunark epic catalog."""
import unittest
import test_free_trade as native


class EpicClickTests(unittest.TestCase):
    def test_click_permissions(self):
        spells = (native.CODE / "zone/spells.cpp").read_text(encoding="utf-8")
        mods = (native.CODE / "zone/client_mods.cpp").read_text(encoding="utf-8")
        inv = (native.CODE / "zone/inventory.cpp").read_text(encoding="utf-8")
        haste = native.body(spells, "static bool IsShissarEpicTarget(")
        gate = native.body(spells, "bool Mob::CheckItemRaceClassDietyRestrictionsOnCast(")
        membership = native.body(mods, "bool Client::IsMulticlassMember(")
        equip = native.body(mods, "bool Client::CanEquipItem(")
        earn = native.body(inv, "bool Client::CanEarnEpic(")
        native.FreeTradeTests.compile_run(self, r"""
#include "common/ascended_abilities.h"
#include "common/kunark_epics.h"
#include "common/chapterhouse_policy.h"
#include <array>
#include <cassert>
#include <string>
enum class CastingSlot { Item, Gem1, AltAbility };
using uint16 = uint16_t;
using uint8 = uint8_t;
using uint32 = uint32_t;
namespace EQ {
namespace invslot { constexpr uint32 slotHead=2, slotPowerSource=21, EQUIPMENT_END=22; }
namespace versions { enum class ClientVersion { SoF, RoF }; }
namespace item { enum { ItemEffectEquipClick=4, ItemEffectClick2=5 }; }
struct ItemData {
    uint32 ID=0, Classes=0, Slots=0;
    const char *Name="test";
    unsigned RecastDelay=0;
    int MaxCharges=-1, CastTime=0, RecastType=0;
    struct { int Type=5, Effect=0, Level2=50; } Click;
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
    int era=1, race=1, level=60;
    bool player=true;
    int GetLevel() const { return level; }
    bool IsClient() const { return player; }
    uint32 GetClassMask() const {
        uint32 mask=0;
        for (auto c:held) if (c) mask|=1u<<c;
        return mask;
    }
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
""" + membership + "\n" + equip + "\n" + earn + "\n" + gate + "\n" + haste + r"""
int main() {
    for (const auto& a : Ascended::abilities) {
        Mob m;
        auto& item=m.instance.data;
        item.ID=a.item; item.Classes=a.classes; item.Click={4,a.spell,a.level};
        item.RecastDelay=a.reuse; item.RecastType=a.group;
        m.level=a.level;
        uint8 owner=1;
        while (!(item.Classes & (1u<<(owner-1)))) ++owner;
        auto click=[&]() {return m.CheckItemRaceClassDietyRestrictionsOnCast(a.slot);};
        for (int position=0;position<3;position++) {
            m.held={1,2,3}; m.held[position]=owner; assert(click());
        }
        m.level--; assert(!click()); m.level++;
        m.race=2; assert(!click()); m.race=1;
        assert(!m.CheckItemRaceClassDietyRestrictionsOnCast(23));
        ++item.ID; assert(!click()); --item.ID;
        item.RecastType=0; assert(!click()); item.RecastType=a.group;
        item.Click.Type=5; assert(!click()); item.Click.Type=4;
        m.held={1,2,3}; assert(click()==(item.Classes==65535));
    }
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
            Mob ally;
            auto eligible=[&](){return IsShissarEpicTarget(&m,&ally,1939,CastingSlot::Item,slot);};
            assert(eligible()==(c.owner==14));
            if (c.owner==14) {
                for (int level:{1,49,50,51,59,60}) {
                    ally.level=level;
                    assert(eligible()==(level>=50));
                }
                assert(IsShissarEpicTarget(&m,&m,1939,CastingSlot::Item,slot));
                assert(!IsShissarEpicTarget(&m,nullptr,1939,CastingSlot::Item,slot));
                assert(!IsShissarEpicTarget(&m,&ally,1939,CastingSlot::Gem1,slot));
                assert(!IsShissarEpicTarget(&m,&ally,1939,CastingSlot::AltAbility,slot));
                assert(!IsShissarEpicTarget(&m,&ally,1939,CastingSlot::Item,0xffffffff));
                assert(!IsShissarEpicTarget(&m,&ally,1938,CastingSlot::Item,slot));
                ally.player=false; assert(!eligible()); ally.player=true;
                m.level=49; assert(!eligible()); m.level=50; assert(eligible());
                item.ID=610650; assert(!eligible()); item.ID=id;
                item.Click.Effect=1938; assert(!eligible()); item.Click.Effect=1939;
                item.Click.Type=4; assert(!eligible()); item.Click.Type=5;
                item.Click.Level2=1; assert(!eligible()); item.Click.Level2=50;
                m.race=2; assert(!eligible()); m.race=1;
            }
            assert(!m.CheckItemRaceClassDietyRestrictionsOnCast(0xffffffff));
            assert(!m.CheckItemRaceClassDietyRestrictionsOnCast(21));
            m.era=0; assert(!eligible());
            assert(click()==(index==0));
            m.era=1;
            m.held[index]=1; assert(!eligible());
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
