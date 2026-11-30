#include "zone/client.h"
#include "zone/zonedb.h"
#include "zone/bag_sort.h"
#include "zone/bag_sort_storage.h"

#include <memory>

using namespace NightcapBagSort;

namespace {
bool SaveMoves(uint32 character, const std::vector<Move> &moves)
{
	const auto sql = BuildUpdates(character, moves);
	const auto query = [](const std::string &statement) { return database.QueryDatabase(statement, false); };
	auto ready = query("SELECT @@in_transaction=0 AND ENGINE='InnoDB' FROM information_schema.TABLES "
		"WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='inventory'");
	if (!ready.Success() || ready.RowCount() != 1 || !ready.begin()[0] || ready.begin()[0][0] != '1') { return false; }
	if (!query("START TRANSACTION").Success()) { return false; }
	try {
		for (const auto *statement : {&sql.stage, &sql.place}) {
			const auto result = query(*statement);
			if (!result.Success() || result.RowsAffected() != moves.size()) {
				query("ROLLBACK");
				return false;
			}
		}
		return query("COMMIT").Success();
	} catch (...) {
		query("ROLLBACK");
		throw;
	}
}
}

void Client::SortBags()
{
	if (!client_data_loaded || !m_pet_armor_transfer_valid || IsZoning() || IsDead() || IsEngaged() ||
		GetAggroCount() || auto_attack || IsCasting() || IsAIControlled() || IsStunned() || IsMezzed() ||
		IsFeared() || IsLooting() || GetTraderID() || GetCustomerID() || GetEngagedWithParcelMerchant() ||
		(trade && trade->With()) || GetTradeskillObject() || IsTrader() || IsBuyer() ||
		m_inv.GetItem(EQ::invslot::slotCursor)) {
		Message(Chat::Yellow, "Empty your cursor and finish combat, casting, looting, or trading before sorting your bags.");
		return;
	}
	std::vector<Slot> slots;
	for (int16 parent = EQ::invslot::GENERAL_BEGIN; parent <= EQ::invslot::GENERAL_END; ++parent) {
		if (!(m_inv.GetLookup()->PossessionsBitmask & (uint64(1) << parent))) { continue; }
		const auto *bag = m_inv.GetItem(parent);
		if (!bag || !bag->IsClassBag() || !OrdinaryBag(bag->GetItem()->BagType)) { continue; }
		const auto &data = *bag->GetItem();
		for (uint8 sub = 0; sub < data.BagSlots && sub <= EQ::invbag::SLOT_END; ++sub) {
			const auto id = EQ::InventoryProfile::CalcSlotId(parent, sub);
			const auto *inst = m_inv.GetItem(id);
			if (!inst) {
				slots.push_back({id, data.BagSize, 0, Category::Empty, {}, 0});
				continue;
			}
			if (!inst->GetItem() || inst->IsClassBag() || inst->GetItem()->Size > data.BagSize) { continue; }
			const auto &item = *inst->GetItem();
			const auto name = Fold(item.Name);
			slots.push_back({id, data.BagSize, item.Size, Classify(item, name), name, item.ID});
		}
	}
	const auto plan = Plan(slots);
	if (plan.size() != slots.size()) {
		Message(Chat::Yellow, "Unable to find a layout that fits your bags.");
		return;
	}
	std::vector<Move> moves;
	std::vector<int16> changed;
	for (size_t i = 0; i < plan.size(); ++i) {
		const auto &source = slots[plan[i]];
		if (i == plan[i] || (!slots[i].item_id && !source.item_id)) { continue; }
		changed.push_back(slots[i].id);
		if (!source.item_id) { continue; }
		const auto *inst = m_inv.GetItem(source.id);
		moves.push_back({source.id, slots[i].id, inst->GetID(), uint32(inst->GetSerialNumber()),
			inst->GetCharges() < 0 ? 32767 : inst->GetCharges()});
	}
	if (moves.empty()) {
		Message(Chat::White, "Your ordinary carried bags are already sorted.");
		return;
	}
	std::vector<std::unique_ptr<EQ::ItemInstance>> held(moves.size());
	try {
		if (!SaveMoves(CharacterID(), moves)) {
			QuarantineItemTransfer("Your bag sort could not be confirmed. Reconnect to reload your inventory.");
			return;
		}
		for (size_t i = 0; i < moves.size(); ++i) { held[i].reset(m_inv.PopItem(moves[i].from)); }
		for (size_t i = 0; i < moves.size(); ++i) {
			if (!held[i] || m_inv.PushItem(moves[i].to, held[i].release()) != moves[i].to) {
				QuarantineItemTransfer("Reconnect to reload your sorted bags.");
				return;
			}
		}
		for (auto id : changed) {
			if (const auto *inst = m_inv.GetItem(id)) { SendItemPacket(id, inst, ItemPacketTrade); }
			else { DeleteItemInInventory(id, 0, true, false); }
		}
		CalcBonuses();
		Message(Chat::White, "Bags sorted. Moved %u item stacks or individual items.", unsigned(moves.size()));
	} catch (...) {
		QuarantineItemTransfer("Reconnect to reload your bags before moving any items.");
	}
}

void command_sort_bags(Client *c, const Seperator *sep)
{
	if (sep->argnum) { c->Message(Chat::White, "Usage: #sortbags"); return; }
	c->SortBags();
}
