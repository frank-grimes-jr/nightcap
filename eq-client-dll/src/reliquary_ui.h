#pragma once
#include "advanced_loot_screen.h"
#include "../../server-mods/code/common/reliquary_protocol.h"

namespace nightcap {
struct ReliquaryLayout { static constexpr const char *Name = "NightcapReliquaryWnd"; };
using ReliquaryScreen = NativeScreen<ReliquaryLayout>;

// All interactions are on the same UI thread as the advanced loot screen.
// Callbacks retain neither item pointers nor children across screen destruction.
template<class Screen>
class ReliquaryController {
	using Send = bool (*)(const std::string &);
	using Notice = void (*)(const char *);
	inline static Send send_=nullptr;
	inline static Notice notice_=nullptr;
	inline static NightcapRelics::Page data_, incoming_;
	inline static uint32_t spawn_=0, sequence_=0, pending_=0, view_=0, kit_=2;
	inline static std::string name_;
	inline static uint64_t now_=0, sent_=0, received_=0, nextTick_=0, refresh_=0;
	inline static bool casting_=false;
	static std::string Id(const std::string &key) { return "NCR_"+key; }
	static void *Child(const std::string &key) { return Screen::Child(Id(key)); }
	static void Text(const std::string &key, const std::string &value) { Screen::Text(Child(key),value); }
	static std::string Num(unsigned n) { return std::to_string(n); }
	static uint32_t Delay(const NightcapRelics::Row &r) {
		const auto age=(now_-received_)/1000;
		return r.cooldown>age ? r.cooldown-static_cast<uint32_t>(age) : 0;
	}
	static void Tick() {
		for (size_t n=0;n<data_.rows.size();++n) {
			const auto &r=data_.rows[n];
			const auto key=Num(static_cast<unsigned>(n));
			const auto delay=Delay(r);
			auto status=r.state;
			if (status.empty()) {
				status=delay ? Num(delay/60)+":"+(delay%60<10 ? "0" : "")+Num(delay%60) : "Ready";
			}
			Text("Status"+key,status);
			Screen::Color(Child("Status"+key),status=="Ready" || status=="Found" || status=="Carried" ? 0xff89e2ab : 0xffdbc69c);
			Screen::Enable(Child("Use"+key),!pending_ && !delay && r.state.empty());
		}
	}
	static void Draw() {
		using namespace NightcapRelics;
		for (unsigned i=0;i<=Hunts;++i) {
			Screen::Color(Child("View"+Num(i)), i==view_ ? 0xffffcd66 : 0xffdfdfdf,true);
		}
		Text("Kit",std::string("Edit   ")+Views[kit_]);
		Screen::Visible(Child("Kit"),view_<Journal);
		for (unsigned i=0;i<PageSize;++i) {
			const auto k=Num(i);
			const bool has=i<data_.rows.size();
			for (const auto &part : {"Name","Detail","Clue","Status","Charges","Icon","Star","Pin","Use"}) {
				const bool action=part==std::string("Star") || part==std::string("Pin") || part==std::string("Use");
				const bool detail=std::strcmp(part,"Detail")==0, clue=std::strcmp(part,"Clue")==0;
				Screen::Visible(Child(part+k),has && (!action || view_<Journal) &&
					(!detail || view_!=Hunts) && (!clue || view_==Hunts));
			}
			if (!has) { continue; }
			const auto &r=data_.rows[i];
			const bool pinned=(r.flags&(1u<<(kit_-1)))!=0;
			Screen::Icon(Child("Icon"+k),r.icon);
			Screen::Visible(Child("Icon"+k),r.icon!=0);
			Text("Name"+k,r.name);
			Text((view_==Hunts ? "Clue" : "Detail")+k,r.detail);
			Text("Charges"+k,r.charges);
			Text("Star"+k,(r.flags&1) ? "Fav" : "+ Fav");
			Screen::Color(Child("Star"+k),(r.flags&1) ? 0xffffcd66 : 0xffdfdfdf,true);
			Text("Pin"+k,std::string(pinned ? "- " : "+ ")+Views[kit_]);
			Screen::Enable(Child("Pin"+k),!pending_);
			Screen::Enable(Child("Star"+k),!pending_);
		}
		Text("Page",data_.complete ? Num(data_.page+1)+" / "+Num(data_.pages) : "");
		Screen::Enable(Child("Back"),!pending_ && data_.page>0);
		Screen::Enable(Child("Next"),!pending_ && data_.page+1<data_.pages);
		Screen::Visible(Child("Empty"),data_.complete && data_.rows.empty());
		Text("Empty",view_==All ? "Place click items in your Reliquary, then select Refresh." :
			view_==Stars ? "Use + Fav beside a carried item to keep it here." :
			view_==Journal ? "Open the Reliquary with a click item inside to make your first entry." :
			std::string("Select All, then add an item to ")+Views[kit_]+".");
		const unsigned rank=Rank(data_.count);
		Text("Rank",data_.complete ? std::string(Ranks[rank])+"    /    "+Num(data_.count)+" collected"+
			(rank<6 ? "    /    Next title at "+Num(Awards[rank]) : "    /    All ranks earned") : "");
		Text("Space",data_.complete ? Num(data_.occupied)+" / 40 slots" : "");
		Text("Hint",pending_ ? "Checking the Reliquary..." :
			view_==Hunts ? Num(data_.found)+" / 6 found. Collect each set of three to earn its title." :
			view_==Journal ? "Permanent discoveries. Only carried items can be used." :
			"Edit selects a loadout. Use the + or - button beside an item to change it.");
		Tick();
	}
	static void Error(const std::string &why) {
		incoming_={}; data_={}; pending_=0; refresh_=0; casting_=false;
		if (Screen::Visible()) { Draw(); Text("Hint",why); }
	}
	static void Ask(unsigned page,unsigned action=0,const NightcapRelics::Row *r=nullptr) {
		if (pending_ || !send_ || !spawn_) { return; }
		if (now_<sent_+150 && sent_) { Text("Hint","Please wait a moment, then try again."); return; }
		if (++sequence_==0) { ++sequence_; }
		NightcapRelics::Request q{sequence_,view_,page,action};
		if (r) { q.index=r->index; q.item=r->item; q.serial=r->serial; }
		if (!q.Valid()) { return; }
		sent_=now_; pending_=sequence_; incoming_={}; casting_=action==NightcapRelics::Activate;
		Draw();
		if (!send_(q.Command())) { Error("Could not contact the server. Try Refresh."); }
	}
public:
	static void Initialize(Send send, Notice notice) { send_=send; notice_=notice; }
	static void Destroyed(bool) { pending_=0; data_={}; incoming_={}; refresh_=0; casting_=false; }
	static void Reset() {
		Destroyed(false); name_.clear(); spawn_=0; view_=0; kit_=2; sent_=0;
		Screen::Show(false);
	}
	static void Pulse(uint64_t now,uint32_t spawn,const char *name) {
		now_=now;
		if (spawn_!=spawn || !name || name_!=name) {
			Reset();
			if (spawn && name && *name) { spawn_=spawn; name_=name; }
			return;
		}
		if (!Screen::Visible()) { if (pending_ || refresh_) { Destroyed(false); } return; }
		if (pending_ && now-sent_>5000) { Error("No response. Refresh to check the current state."); }
		if (refresh_ && now>=refresh_ && !pending_) { refresh_=0; Ask(data_.page); }
		if (now>=nextTick_) { nextTick_=now+250; Tick(); }
	}
	static void Toggle() {
		if (Screen::Visible()) { Screen::Show(false); Destroyed(false); return; }
		if (!spawn_ || !send_ || !Screen::Create() || !Child("Hint") || !Child("Use5")) {
			if (notice_) { notice_("Reliquary UI unavailable. Update through Play and use the Nightcap skin."); }
			return;
		}
		Destroyed(false); sent_=0; Screen::Show(true); Ask(0);
	}
	static bool Consume(const char *message) {
		if (!message || std::strncmp(message,"[NCR1]",6)) { return false; }
		if (!pending_ || !Screen::Visible()) { return true; }
		const auto key="[NCR1]"+Num(pending_)+"|"+Num(spawn_)+"|"+name_+"|";
		const std::string frame(message);
		if (frame.compare(0,key.size(),key)!=0) { return true; }
		const auto payload=frame.substr(key.size());
		if (!payload.compare(0,2,"X|")) { Error(payload.substr(2,95)); return true; }
		uint32_t delay=0;
		if (casting_ && !payload.compare(0,2,"U|") && NightcapRelics::Number(payload.substr(2),delay)) {
			pending_=0; casting_=false; refresh_=now_+500+(delay>60000 ? 60000 : delay);
			Text("Hint","Use requested. Charges and timers refresh after casting.");
			return true;
		}
		if (casting_ || !incoming_.Accept(frame,pending_,spawn_,name_,view_)) { Error("Incomplete reply. Try Refresh."); }
		else if (incoming_.complete) {
			pending_=0; received_=now_; data_=std::move(incoming_); incoming_={}; Draw();
		}
		return true;
	}
	static bool Notify(void *sender,uint32_t message,void *) {
		using namespace NightcapRelics;
		if (!sender || message!=1 || !Screen::Visible()) { return false; }
		auto hit=[&](const std::string &name){return sender==Child(name);};
		if (hit("Close")) { Toggle(); return true; }
		if (pending_) { return false; }
		if (hit("Refresh")) { Ask(data_.page); return true; }
		if (hit("Back") && data_.page) { Ask(data_.page-1); return true; }
		if (hit("Next") && data_.page+1<data_.pages) { Ask(data_.page+1); return true; }
		if (hit("Kit")) { kit_=kit_==Utility ? Travel : kit_+1; Draw(); return true; }
		for (unsigned v=All;v<=Hunts;++v) {
			if (!hit("View"+Num(v))) { continue; }
			if (sent_ && now_<sent_+150) { return true; }
			view_=v; if (v>=Travel && v<=Utility) { kit_=v; }
			data_={}; Ask(0); return true;
		}
		if (!data_.complete || view_>=Journal) { return false; }
		for (unsigned i=0;i<data_.rows.size();++i) {
			const auto &r=data_.rows[i];
			if (hit("Star"+Num(i))) { Ask(data_.page,r.flags&1 ? Unstar : Star,&r); return true; }
			if (hit("Pin"+Num(i))) { Ask(data_.page,kit_+((r.flags&(1u<<(kit_-1))) ? 5 : 0),&r); return true; }
			if (hit("Use"+Num(i))) {
				if (!Delay(r) && r.state.empty() && !refresh_) { Ask(data_.page,Activate,&r); }
				return true;
			}
		}
		return false;
	}
};
using ReliquaryUI = ReliquaryController<ReliquaryScreen>;
}
