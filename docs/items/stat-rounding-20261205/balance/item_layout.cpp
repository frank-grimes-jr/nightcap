#include "common/item_data.h"
#include <cstddef>
#include <cstdio>
#include <type_traits>
#define FIELD(db,member) std::printf("\"%s\":{\"offset\":%zu,\"format\":\"%s\",\"size\":%zu,\"signed\":%s}",db,offsetof(EQ::ItemData,member),sizeof(decltype(EQ::ItemData::member))==1?"b":"i",sizeof(decltype(EQ::ItemData::member)),std::is_signed_v<decltype(EQ::ItemData::member)>?"true":"false")
#define NEXT(db,member) std::printf(",");FIELD(db,member)
int main(){
    static_assert(sizeof(decltype(EQ::ItemData::AStr))==1);
    static_assert(std::is_signed_v<decltype(EQ::ItemData::AStr)>);
    std::printf("{\"size\":%zu,\"ID\":%zu,\"fields\":{",sizeof(EQ::ItemData),offsetof(EQ::ItemData,ID));
    FIELD("ac",AC);NEXT("hp",HP);NEXT("mana",Mana);NEXT("healamt",HealAmt);NEXT("spelldmg",SpellDmg);
    NEXT("astr",AStr);NEXT("asta",ASta);NEXT("aagi",AAgi);NEXT("adex",ADex);NEXT("awis",AWis);NEXT("aint",AInt);NEXT("acha",ACha);
    NEXT("heroic_str",HeroicStr);NEXT("heroic_sta",HeroicSta);NEXT("heroic_agi",HeroicAgi);NEXT("heroic_dex",HeroicDex);NEXT("heroic_wis",HeroicWis);NEXT("heroic_int",HeroicInt);NEXT("heroic_cha",HeroicCha);
    NEXT("heroic_mr",HeroicMR);NEXT("heroic_fr",HeroicFR);NEXT("heroic_cr",HeroicCR);NEXT("heroic_dr",HeroicDR);NEXT("heroic_pr",HeroicPR);
    std::puts("}}");
}
