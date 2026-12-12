#pragma once

// Exercise the installed hotbutton, skill predicate and Backstab-only item
// type calls from the pinned image. Stop at submission, before any network I/O.
namespace backstab_fixture {
template<class Function> Function Target(BYTE* image,uintptr_t rva) {
    auto call=image+rva;
    Check(*call==0xe8,"expected a relative call");
    return reinterpret_cast<Function>(call+5+*reinterpret_cast<int32_t*>(call+1));
}
static int skill_value=1, submitted=0, stock_calls=0, begins=0, commits=0;
static int __fastcall BaseSkill(void*,void*,int skill,int) { return skill==8 ? skill_value : 0; }
static int __fastcall AdjustedSkill(void*,void*,int) { return 0; }
static void __fastcall StockUse(void*,void*,int,void*) { ++stock_calls; }
static int __fastcall Index(void*,void*,int) { return 0; }
static void __fastcall Begin(void*,void*,int skill,DWORD value) {
    Expect(skill==8 && value==0,"Backstab begins normal reuse"); ++begins;
}
static void __fastcall Commit(void*,void*,int skill,DWORD value) {
    Expect(skill==8 && value==1234,"Backstab commits the native timestamp"); ++commits;
}
using Predicate=BYTE(__thiscall*)(void*,int);
static BYTE __fastcall Submit(void* actor,void*,int attack,int skill,void* target) {
    auto image=reinterpret_cast<BYTE*>(g_eq_base);
    Expect(attack==100 && skill==8 && target==worn[13],"button submits only the requested target and skill");
    auto predicate=Target<Predicate>(image,kSpecialAttackSkillPredicateCallRva);
    auto type=Target<EquipItemType>(image,kBackstabTypeCallRva);
    if(!predicate(actor,skill) || type(worn[13])!=2) return 0;
    ++submitted;
    return 1;
}
static void Run(BYTE* image,BYTE* character,BYTE* player) {
    using namespace nightcap::client_ui;
    auto type=Target<EquipItemType>(image,kBackstabTypeCallRva);
    auto predicate=Target<Predicate>(image,kSpecialAttackSkillPredicateCallRva);
    auto press=Target<void(__thiscall*)(void*,int,void*)>(image,kHotButtonSkillActivationCallRva);
    Jump(image+kCharacterGetBaseSkillRva,reinterpret_cast<void*>(&BaseSkill));
    Jump(image+kCharacterGetSkillRva,reinterpret_cast<void*>(&AdjustedSkill));
    Jump(image+kCharacterUseSkillRva,reinterpret_cast<void*>(&StockUse));
    Jump(image+kSpecialAttackSubmitRva,reinterpret_cast<void*>(&Submit));
    Jump(image+kSkillReuseBeginRva,reinterpret_cast<void*>(&Begin));
    Jump(image+kSkillTimerIndexRva,reinterpret_cast<void*>(&Index));
    Jump(image+kSkillReuseCommitRva,reinterpret_cast<void*>(&Commit));
    alignas(4) BYTE actor[0x400]={},skill_owner[16]={};
    *reinterpret_cast<void**>(skill_owner+8)=actor;
    *reinterpret_cast<DWORD*>(actor+0x390)=1234;
    *reinterpret_cast<void**>(image+kSkillManagerSlotRva)=character;
    Item primary,secondary;
    primary.type=secondary.type=1;
    primary.Slots=secondary.Slots=1u<<13;
    worn[13]=&primary;worn[14]=&secondary;
    Check(state.Consume("[NCUI1]S|8|29|22|0|7|16|3|9|Palwar"),"tertiary Rogue, Berserker primary");
    Expect(type(&primary)==1,"no Twin Grip rank");
    Check(state.Consume("[NCUI1]G|8|29|22|0|7|1"),"active rank");
    Expect(predicate(skill_owner,8)!=0,"positive server Backstab survives primary class clamp");
    Expect(!predicate(skill_owner,74),"no extra Frenzy grant");
    for(int main : {1,4,35}) for(int off : {1,4,35}) {
        primary.type=main;secondary.type=off;
        const int before=submitted;
        press(skill_owner,8,&primary);
        Expect(submitted==before+1 && begins==submitted && commits==submitted,"one Backstab and one reuse");
        Expect(primary.type==main && secondary.type==off && ItemType(&primary,nullptr)==main,"item types unchanged");
    }
    skill_value=0;
    press(skill_owner,8,&primary);
    Expect(!predicate(skill_owner,8) && submitted==9 && commits==9,"no activation without trained Backstab");
    skill_value=1;
    primary.type=1;secondary.type=8;
    Expect(type(&primary)==1,"shield cannot qualify");
    worn[14]=nullptr;
    Expect(type(&primary)==1,"no lone two-hander");
    press(skill_owner,8,&primary);
    Expect(submitted==9 && begins==9 && commits==9,"rejected weapon does not begin reuse");
    worn[14]=&secondary;secondary.type=4;
    primary.type=0;
    Expect(type(&primary)==0,"ordinary one-handed slash remains ineligible");
    primary.type=2;
    Expect(type(&primary)==2,"native dagger still works");
    primary.type=1;
    *reinterpret_cast<uint32_t*>(player+0x148)=8;
    Expect(type(&primary)==1 && !predicate(skill_owner,8),"stale identity rejects both exceptions");
    *reinterpret_cast<uint32_t*>(player+0x148)=7;
    Check(state.Consume("[NCUI1]G|8|29|22|0|7|0"),"rank refunded");
    Expect(type(&primary)==1,"refund closes weapon exception");
    press(skill_owner,8,&primary);
    Expect(stock_calls==1,"refund restores the stock hotbutton");
    Check(state.Consume("[NCUI1]S|9|29|22|0|7|16|3|0|Palwar"),"Rogue released");
    Check(state.Consume("[NCUI1]G|9|29|22|0|7|1"),"retained rank");
    Expect(type(&primary)==1 && !predicate(skill_owner,8),"no held Rogue");
    press(skill_owner,8,&primary);
    press(skill_owner,74,&primary);
    Expect(stock_calls==3 && submitted==9,"other abilities and unheld Backstab retain stock dispatch");
    worn[13]=worn[14]=nullptr;
}
}
