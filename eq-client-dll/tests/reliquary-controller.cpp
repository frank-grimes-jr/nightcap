#include <cassert>
#include <map>
#include <iostream>
#include "../src/reliquary_ui.h"
#include "../../server-mods/code/common/reliquary.h"
#include "../../server-mods/code/common/quest_item_policy.h"

struct Button { std::string text; bool show=true, enabled=true; };
struct Fake {
	static inline std::map<std::string,Button> buttons;
	static inline bool visible=false;
	static void Show(bool on){visible=on;}
	static bool Visible(){return visible;}
	static void Visible(void *b,bool on){static_cast<Button*>(b)->show=on;}
	static bool Create(){return true;}
	static void *Child(const std::string &key){return &buttons[key];}
	static void Enable(void *b,bool on){static_cast<Button*>(b)->enabled=on;}
	static void Text(void *b,const std::string &s){static_cast<Button*>(b)->text=s;}
	static void Color(void *,uint32_t,bool=false){}
	static void Icon(void *,uint32_t){}
};
struct Item {
	bool bag=false;
	struct {int Type,Effect;} Click;
	unsigned ID;
	const char *Name;
	bool IsClassBag() const {return bag;}
};
using UI=nightcap::ReliquaryController<Fake>;
using namespace NightcapRelics;
std::string last;
unsigned sends=0;
bool sendTest(const std::string &s){last=s; ++sends; return true;}
Button &button(std::string name){return Fake::buttons["NCR_"+name];}
bool click(std::string name){return UI::Notify(&button(name),1,nullptr);}
void frame(unsigned seq,const std::string &body){
	assert(UI::Consume(("[NCR1]"+std::to_string(seq)+"|17|Rook|"+body).c_str()));
}
int main(){
	static_assert(Slots==40);
	for (int n=0;n<9;++n) {
		Item item{false,{n,1},2463,"Pegasus Feather Cloak"};
		assert(Accepts(&item)==(n==1||n==3||n==4||n==5));
		item.bag=true;assert(!Accepts(&item));
		item.bag=false;item.Click.Effect=-1;assert(!Accepts(&item));
	}
	Item base{false,{1,970},2463,"Pegasus Feather Cloak"};
	Item upgraded{false,{1,970},202463,"Pegasus Feather Cloak (Polished)"};
	assert(NightcapQuestItems::Matches(&upgraded,&base));
	upgraded.Name="Unrelated";assert(!NightcapQuestItems::Matches(&upgraded,&base));
	for(unsigned i=0;i<6;++i){assert(Rank(Awards[i]-1)==i);assert(Rank(Awards[i])==i+1);}
	Request q{1,All,0,Activate,40,2463,400};
	assert(q.Valid());q.index=41;assert(!q.Valid());q.index=0;assert(!q.Valid());
	q.index=1;q.view=Journal;assert(!q.Valid());
	q.view=All;q.action=12;assert(!q.Valid());
	uint32_t parsed;
	for(auto s:{"-1"," 1","+1","4294967296","","1f"})assert(!Number(s,parsed));
	assert(Number("4294967295",parsed));
	assert(Field("hello|\ntest")=="hello  test");
	Row r{40,2463,400,542,0,3,"Pegasus Feather Cloak","Levitate","Unlimited",""};
	const auto row="R|"+r.Encode();
	const std::string start="B|0|2|3|7|2";
	Page page;
	auto accept=[&](std::string f){return page.Accept("[NCR1]42|17|Rook|"+f,42,17,"Rook",All);};
	assert(!accept(row));assert(!accept("B|1|1|1|1|1"));
	assert(accept(start));assert(!accept("E|1"));
	for(int n=0;n<6;++n)assert(accept(row));
	assert(!accept(row));assert(accept("E|6"));assert(!accept("E|6"));
	UI::Initialize(&sendTest,nullptr); UI::Pulse(1000,17,"Rook");UI::Toggle();
	assert(Fake::visible && last=="#clickies 1 0 0 0 0 0 0");
	assert(!UI::Consume("Rook says, '[NCR1]...'"));
	assert(UI::Consume("[NCR1]1|99|Rook|B|0|1|1|1|0"));
	assert(UI::Consume("[NCR1]1|17|Other|B|0|1|1|1|0"));
	frame(1,start);frame(1,row);
	assert(!click("Use0") && sends==1);
	frame(1,"E|1");assert(button("Name0").text==r.name && !button("Use0").enabled);
	assert(button("Rank").text.find("Trinket Hunter")!=std::string::npos);
	UI::Pulse(2500,17,"Rook");assert(button("Status0").text=="0:02");
	click("Use0");assert(sends==1);
	UI::Pulse(4100,17,"Rook");assert(button("Use0").enabled);
	click("Star0");assert(last=="#clickies 2 0 0 1 40 2463 400");
	r.flags=1;r.cooldown=0;frame(2,start);frame(2,"R|"+r.Encode());frame(2,"E|1");
	assert(button("Star0").text=="Fav");
	UI::Pulse(4400,17,"Rook");click("Kit");click("Pin0");
	assert(last=="#clickies 3 0 0 3 40 2463 400");
	r.flags=5;frame(3,start);frame(3,"R|"+r.Encode());frame(3,"E|1");
	assert(button("Pin0").text=="- Battle");
	UI::Pulse(4700,17,"Rook");click("Use0");click("Use0");
	assert(last=="#clickies 4 0 0 11 40 2463 400" && sends==4);
	frame(4,"U|1000");UI::Pulse(5500,17,"Rook");assert(sends==4);
	UI::Pulse(6300,17,"Rook");assert(last=="#clickies 5 0 0 0 0 0 0");
	frame(5,start);frame(5,"R|"+r.Encode());frame(5,"E|1");
	UI::Pulse(6600,17,"Rook");click("View6");
	frame(6,start);frame(6,"R|"+r.Encode());frame(6,"E|1");
	assert(!button("Use0").show);click("Use0");assert(sends==6);
	UI::Pulse(6900,17,"Rook");click("Next");assert(last=="#clickies 7 6 1 0 0 0 0");
	frame(7,"X|Item moved");assert(button("Hint").text=="Item moved");
	UI::Pulse(7200,17,"Rook");click("View7");
	frame(8,start);frame(8,"R|0|0|0|0|0|0|Veil Seeker|Look in Guk.||Missing");frame(8,"E|1");
	assert(button("Clue0").show && !button("Detail0").show);
	UI::Pulse(8000,17,"Rook");click("Refresh");
	UI::Pulse(14001,17,"Rook");assert(button("Hint").text.find("No response")!=std::string::npos);
	UI::Pulse(15000,18,"Alt");assert(!Fake::visible);
	frame(9,start);assert(!Fake::visible);
	std::cout<<"Reliquary policy, protocol, native controller and identity checks passed\n";
}
