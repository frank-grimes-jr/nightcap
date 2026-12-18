// Compiled in client_packet.cpp so the Use button follows exactly the stock
// item verification, quest, class, target, timer and charge handling path.
#include "common/reliquary_protocol.h"
#include "common/quest_item_policy.h"
#include <chrono>
#include <map>
#include <set>
#include <stdexcept>

namespace NightcapRelics {
// Multi-item swaps pop every source before inserting anything. Check the
// entire packet first, including cursor and bank parents, so an invalid
// second move cannot leave a partially emptied bag. A single cursor drop
// still goes through SwapItem's normal click-effect and size checks.
template<class Moves, class Inventory>
static bool BlockBagExchange(const Moves &packet, Inventory &inventory, int16 &from, int16 &to)
{
	const auto parent = [](const auto &s) -> int16 {
		if (s.Type == EQ::invtype::typeBank) { return EQ::invslot::BANK_BEGIN + s.Slot; }
		if (s.Type == EQ::invtype::typeSharedBank) { return EQ::invslot::SHARED_BANK_BEGIN + s.Slot; }
		return s.Slot;
	};
	for (uint32 i = 0; i < packet.count; ++i) {
		const auto &move = packet.moves[i];
		from = parent(move.from_slot);
		to = parent(move.to_slot);
		if (packet.count == 1 && from == EQ::invslot::slotCursor && move.from_slot.SubIndex == -1) {
			return false;
		}
		const auto *source = inventory.GetItem(from);
		const auto *target = inventory.GetItem(to);
		if ((source && source->GetID() == BagID) || (target && target->GetID() == BagID)) {
			return true;
		}
	}
	return false;
}

struct Hunt {
	uint32_t id;
	const char *clue;
};
constexpr Hunt Trail[] = {
	{10357, "A cutpurse called Groi slips through the grass of South Karana."},
	{2472, "Seek a ghoul assassin among the dead of Lower Guk."},
	{11646, "Three guardians wear the face of death on the Plane of Fear."},
	{10580, "A goblin Destroyer in Warsliks Woods wears a tiny skull."},
	{10593, "A Sarnak courier at the Lake of Ill Omen hides from animals."},
	{11911, "A Sarnak legionnaire at the Lake of Ill Omen sees the unseen."}
};

static auto JournalQuery(const std::string &sql)
{
	auto result = database.QueryDatabase(sql, false);
	if (!result.Success()) { throw std::runtime_error("journal unavailable"); }
	return result;
}

static uint32_t Discovery(const EQ::ItemData *item)
{
	// Only verified Normal/Polished/Exalted/Ascended families share credit.
	if (item->ID >= 200000 && item->ID < 800000) {
		const auto *normal = database.GetItem(item->ID % 200000);
		if (NightcapQuestItems::Matches(item, normal)) { return normal->ID; }
	}
	return item->ID;
}

static std::string ClickName(const EQ::ItemData *item)
{
	return item && IsValidSpell(item->Click.Effect) ? spells[item->Click.Effect].name : "Unknown effect";
}
}

void command_clickies(Client *c, const Seperator *sep)
{
	if (!sep->argnum) {
		c->Message(Chat::White, "Carry Packwell's Reliquary, then click Clickies in Inventory or type /clickies.");
		return;
	}
	c->ClickieRequest(sep);
}

void Client::ClickieRequest(const Seperator *sep)
{
	using namespace NightcapRelics;
	if (sep->argnum != 7 || !CharacterID() || !Connected() || !client_data_loaded || IsZoning() ||
		IsDead() || !m_pet_armor_transfer_valid || !spells) { return; }
	Request q;
	int arg=1;
	for (auto *n : {&q.token,&q.view,&q.page,&q.action,&q.index,&q.item,&q.serial}) {
		if (!Number(sep->arg[arg++], *n)) { return; }
	}
	if (!q.Valid()) { return; }
	const auto now = std::chrono::duration_cast<std::chrono::milliseconds>(
		std::chrono::steady_clock::now().time_since_epoch()).count();
	const auto last = GetEntityVariable("nc:relic-request");
	if (!last.empty() && now < std::strtoll(last.c_str(), nullptr, 10) + 120) { return; }
	SetEntityVariable("nc:relic-request", std::to_string(now));
	const auto prefix = fmt::format("[NCR1]{}|{}|{}|", q.token, GetID(), GetName());
	const auto send = [&](const std::string &body) { Message(Chat::White, "%s%s", prefix.c_str(), body.c_str()); };
	const auto fail = [&](const char *reason) { send(std::string("X|") + reason); };
	if ((trade && trade->With()) || IsLooting() || IsBuyer() || IsTrader() || !m_inv.CursorEmpty()) {
		fail("Finish trading or looting and clear your cursor.");
		return;
	}
	int16 parent=-1;
	for (int16 s=EQ::invslot::GENERAL_BEGIN; s<=EQ::invslot::GENERAL_END; ++s) {
		if (!(m_inv.GetLookup()->PossessionsBitmask & (uint64{1} << s))) { continue; }
		const auto *bag=m_inv.GetItem(s);
		if (!bag || bag->GetID()!=BagID) { continue; }
		if (parent!=-1 || !bag->IsClassBag() || bag->GetItem()->BagSlots!=Slots) {
			fail("Carry only one 40-slot Reliquary."); return;
		}
		parent=s;
	}
	if (parent<0) { fail("Buy Packwell's Reliquary in East Commonlands and carry it in a main slot."); return; }
	const auto slot = [&](uint32 i) { return EQ::InventoryProfile::CalcSlotId(parent, static_cast<uint8>(i-1)); };
	auto valid = [](const EQ::ItemInstance *inst) {
		return inst && Accepts(inst->GetItem()) && IsValidSpell(inst->GetItem()->Click.Effect);
	};
	const auto *selected = q.action ? m_inv.GetItem(slot(q.index)) : nullptr;
	if (q.action && (!valid(selected) || q.item!=selected->GetID() || q.serial!=uint32(selected->GetSerialNumber()))) {
		fail("That item moved. Refresh the Reliquary."); return;
	}
	if (q.action==Activate) {
		if (selected->GetItem()->Click.Type==EQ::item::ItemEffectEquipClick ||
			!m_inv.SupportsClickCasting(slot(q.index)) || IsAIControlled() || !selected->GetCharges()) {
			fail("This item cannot be used from the Reliquary."); return;
		}
		EQApplicationPacket packet(OP_ItemVerifyRequest, sizeof(ItemVerifyRequest_Struct));
		auto *request = reinterpret_cast<ItemVerifyRequest_Struct *>(packet.pBuffer);
		request->slot=slot(q.index);
		request->target=GetTarget() ? GetTarget()->GetID() : 0;
		send(fmt::format("U|{}", selected->GetItem()->CastTime));
		Handle_OP_ItemVerifyRequest(&packet);
		return;
	}
	try {
		const auto owner=CharacterID();
		const auto where=fmt::format(" WHERE character_id={}",owner);
		std::vector<Row> current;
		std::set<uint32> discoveries;
		for (unsigned i=1; i<=Slots; ++i) {
			const auto *inst=m_inv.GetItem(slot(i));
			if (!valid(inst)) { continue; }
			const auto *item=inst->GetItem();
			Row r;
			r.item=item->ID; r.index=i; r.icon=item->Icon; r.serial=uint32(inst->GetSerialNumber());
			r.name=item->Name; r.detail=ClickName(item);
			// Native casting tests the definition. Permanent clickies can
			// have a positive inventory count after acquisition or relog.
			r.charges=item->MaxCharges<0 && inst->GetCharges() ? "Unlimited" :
				std::to_string(std::max(0, int(inst->GetCharges())))+" left";
			if (!inst->GetCharges()) { r.state="Empty"; }
			else if (item->Click.Type==EQ::item::ItemEffectEquipClick) { r.state="Equip first"; }
			else if (GetLevel()<item->Click.Level2) { r.state="Level "+std::to_string(item->Click.Level2); }
			else if (!m_inv.SupportsClickCasting(slot(i))) { r.state="Unavailable"; }
			else if (item->RecastDelay>0) {
				r.cooldown=GetPTimers().GetRemainingTime(item->RecastType==RECAST_TYPE_UNLINKED_ITEM ?
					pTimerUnlinkedItemStart+item->ID : pTimerItemStart+item->RecastType);
				// Disabled persistent timers return a sentinel, not a duration.
				if (r.cooldown==UINT32_MAX) { r.cooldown=0; }
			}
			current.push_back(r);
			discoveries.insert(Discovery(item));
		}
		std::string ids;
		for (auto id : discoveries) { ids += ","+std::to_string(id); }
		for (const auto &h : Trail) { ids += ","+std::to_string(h.id); }
		std::map<uint32,unsigned> saved;
		auto records=JournalQuery("SELECT item_id,shortcuts FROM nightcap_relic_journal"+where+" AND item_id IN (0"+ids+")");
		for (auto row=records.begin(); row!=records.end(); ++row) {
			saved[std::strtoul(row[0],nullptr,10)]=std::strtoul(row[1],nullptr,10);
		}
		std::string values;
		for (auto id : discoveries) {
			if (saved.count(id)) { continue; }
			if (!values.empty()) { values += ","; }
			values += fmt::format("({},{})",owner,id);
			saved[id]=0;
		}
		if (!values.empty()) {
			JournalQuery("INSERT INTO nightcap_relic_journal(character_id,item_id) VALUES "+values+
				" ON DUPLICATE KEY UPDATE item_id=VALUES(item_id)");
		}
		if (q.action) {
			const auto id=Discovery(selected->GetItem());
			const unsigned bit=1u<<((q.action-1)%5);
			const auto next=q.action<=PinUtility ? saved[id]|bit : saved[id]&~bit;
			if (next!=saved[id]) {
				auto updated=JournalQuery(fmt::format("UPDATE nightcap_relic_journal SET shortcuts={}{} AND item_id={} AND shortcuts={}",
					next,where,id,saved[id]));
				if (updated.RowsAffected()!=1) { fail("Shortcuts changed. Refresh the Reliquary."); return; }
				saved[id]=next;
			}
		}
		auto total=JournalQuery("SELECT COUNT(*) FROM nightcap_relic_journal"+where);
		const unsigned count=std::strtoul(total.begin()[0],nullptr,10);
		auto award=[&](int id) {
			if (CheckTitle(id)) { return; }
			EnableTitle(id);
			if (CheckTitle(id)) { Message(Chat::Yellow,"Packwell: A new title awaits you in the Titles window."); }
		};
		for (unsigned i=0; i<Rank(count); ++i) { award(102+i); }
		const bool kunark=NightcapProgression::EffectiveEra(this)>=1;
		unsigned found=0;
		std::vector<Row> rows;
		for (unsigned n=0; n<6; ++n) {
			const auto &h=Trail[n];
			const bool locked=n>=3 && !kunark;
			const bool done=!locked && saved.count(h.id);
			found+=done;
			if (q.view!=Hunts) { continue; }
			Row r;
			const auto *item=done ? database.GetItem(h.id) : nullptr;
			r.name=item ? item->Name : locked ? "Kunark locked" : n<3 ? "The Veil Seeker" : "The Lakewatcher";
			r.icon=item ? item->Icon : 0;
			r.detail=locked ? "Complete The Road to Kunark for this trail." : h.clue;
			r.state=done ? "Found" : locked ? "Locked" : "Missing";
			rows.push_back(r);
		}
		for (unsigned n : {0u,3u}) {
			if ((!n || kunark) && saved.count(Trail[n].id) && saved.count(Trail[n+1].id) && saved.count(Trail[n+2].id)) {
				award(108+n/3);
			}
		}
		if (q.view<NightcapRelics::Journal) {
			for (auto &r : current) {
				r.flags=saved.at(Discovery(m_inv.GetItem(slot(r.index))->GetItem()));
				if (q.view==All || (r.flags & (1u<<(q.view-1)))) { rows.push_back(r); }
			}
		}
		const unsigned pages=std::max(1u,((q.view==NightcapRelics::Journal ? count : unsigned(rows.size()))+PageSize-1)/PageSize);
		const unsigned page=std::min(q.page,pages-1);
		unsigned start=page*PageSize;
		if (q.view==NightcapRelics::Journal) {
			auto history=JournalQuery("SELECT item_id,DATE(discovered_at) FROM nightcap_relic_journal"+where+
				fmt::format(" ORDER BY discovered_at DESC,item_id LIMIT {},{}",start,PageSize));
			for (auto entry=history.begin(); entry!=history.end(); ++entry) {
				Row r;
				r.item=std::strtoul(entry[0],nullptr,10);
				const auto *item=database.GetItem(r.item);
				r.icon=item ? item->Icon : 0;
				r.name=item ? item->Name : "Retired relic";
				r.detail=ClickName(item);
				r.charges=entry[1];
				r.state=discoveries.count(r.item) ? "Carried" : "Recorded";
				rows.push_back(r);
			}
			start=0;
		}
		send(fmt::format("B|{}|{}|{}|{}|{}",page,pages,count,current.size(),found));
		unsigned emitted=0;
		for (unsigned i=start; i<rows.size() && emitted<PageSize; ++i,++emitted) { send("R|"+rows[i].Encode()); }
		send(fmt::format("E|{}",emitted));
	} catch (const std::exception &) {
		fail("Journal unavailable. Please refresh in a moment.");
	}
}
