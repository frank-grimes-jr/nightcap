#pragma once

// Included by equipment-native.cpp. Run the pinned cursor-to-worn branch
// through its real hand, CanUseItem, container and attunement decisions. The
// fixture replaces the inventory manager at the boundary of move submission.
namespace cursor_fixture {
struct Index {
    int location;
    short slot, bag, augment;
};
static_assert(sizeof(Index)==12);
static Item* cursor;
static int submitted;
static int destination;

static void* __fastcall Lookup(void*,void*,void** result,int slot) {
    Check(slot==33 || (slot>=0 && slot<=22),"cursor lookup index");
    *result=slot==33 ? cursor : worn[slot];
    return result;
}
static BYTE __fastcall Submit(void*,void*,const Index* from,const Index* to,
                              BYTE move,BYTE stack,BYTE modifier,BYTE extra) {
    ++submitted;
    Expect(from->location==0 && from->slot==33 && from->bag==-1 && from->augment==-1,
           "native move originates on cursor");
    Expect(to->location==0 && to->slot==destination && to->bag==-1 && to->augment==-1,
           "native move targets only the selected hand");
    Expect(move==1 && stack==1 && modifier==0 && extra==0,"ordinary unmodified move flags");
    return 1;
}

// At 295FDD the UI has resolved the clicked top-level slot. Recreate its
// locals (including the return address pushed by CALL) and saved registers.
static __declspec(naked) void Click(BYTE*,int,Item*) {
    __asm {
        push ebp
        mov ebp,esp
        push esi
        push edi
        push ebx
        sub esp,0x320
        xor eax,eax
        xor ebx,ebx
        mov edi,2
        mov edx,[ebp+16]
        mov [esp+0x10],edx
        mov [esp+0x20],eax
        mov edx,[ebp+12]
        mov [esp+0x24],dx
        mov word ptr [esp+0x26],-1
        mov dword ptr [esp+0x28],-1
        call dword ptr [ebp+8]
        add esp,0x320
        pop ebx
        pop edi
        pop esi
        pop ebp
        ret
    }
}
}

static void TwinGripCursorFixture(BYTE* image,BYTE* character,Item* incoming) {
    using namespace cursor_fixture;
    Check(*reinterpret_cast<BYTE**>(image+0x9d261c)==character,"native cursor character");
    // Supply object access, no attunement, no modifier keys, and stop before
    // the unrelated UI work on hand denial, CanUseItem denial or submission.
    struct Site { int rva; const void* redirect; BYTE saved[5]; };
    Site sites[]={
        {0x2dec0,reinterpret_cast<void*>(&Lookup),{}},
        {0x3aff70,reinterpret_cast<void*>(&ItemClass),{}},
        {0x475bd0,reinterpret_cast<void*>(&ItemClass),{}},
        {0x298d80,reinterpret_cast<void*>(&Submit),{}},
        {0x29719b,nullptr,{}},{0x296359,nullptr,{}},{0x29632f,nullptr,{}}
    };
    for(auto& site : sites) {
        memcpy(site.saved,image+site.rva,sizeof(site.saved));
        if(site.redirect) Jump(image+site.rva,site.redirect);
        else image[site.rva]=0xc3;
    }
    cursor=incoming;
    auto click=[&](int slot) {
        destination=slot;
        submitted=0;
        Click(image+0x295fdd,slot,worn[slot]);
        return submitted;
    };
    Expect(click(14)==1,"cursor submits a second two-hander without a Dual Wield skill");
    Item secondary=*incoming;
    worn[14]=&secondary;
    Expect(click(14)==1,"cursor submits occupied Secondary replacement");
    Expect(click(13)==1,"cursor submits occupied Primary replacement");
    restriction_ok=false;
    Expect(click(14)==0,"native restriction prevents the replacement move");
    restriction_ok=true;
    unavailable_slot=14;
    Expect(click(14)==0,"cursor does not submit to an unavailable hand");
    unavailable_slot=-1;
    worn[14]=nullptr;
    cursor=nullptr;
    for(const auto& site : sites) memcpy(image+site.rva,site.saved,sizeof(site.saved));
}
