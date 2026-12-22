#include "common/visible_ornaments.h"
#include "zone/advanced_loot_inventory.h"
#include "common/aa_learning_items.h"
#include "zone/client.h"
#include "zone/command.h"
#include "zone/zonedb.h"
#include "common/evolving_items.h"
#include "common/repositories/inventory_repository.h"
#include "common/util/uuid.h"
#include "common/zone_hunt_catalog.h"
#include "common/zone_hunt_policy.h"
#include "common/item_upgrade_policy.h"
#include "common/item_xp_eligibility.h"
#include "common/item_xp_metadata.h"
#include "common/item_xp_inventory.h"
#include "common/item_xp_aa.h"
#include "common/consume_item.h"
#include "common/paladin_weapon_grip.h"
#include "common/last_lantern_inventory.h"
#include <algorithm>
#include <limits>
#include <memory>
#include <set>

extern ZoneDatabase database;

namespace NightcapLoot {
namespace {
using InventoryRow = InventoryRepository::Inventory;
using Plan = std::map<int16, std::unique_ptr<EQ::ItemInstance>>;

class RollbackGuard {
	bool active_ = true;
public:
	~RollbackGuard() { if (active_) { try { database.QueryDatabase(std::string("ROLLBACK"), false); } catch (...) {} } }
	void Release() { active_ = false; }
};

InventoryRow FromItem(uint32 character, int16 slot, const EQ::ItemInstance &item)
{
	InventoryRow r{};
	r.character_id = character; r.slot_id = slot; r.item_id = item.GetID();
	r.charges = item.GetCharges() < 0 ? std::numeric_limits<int16>::max() : item.GetCharges();
	r.color = item.GetColor(); r.instnodrop = item.IsAttuned();
	r.augment_one = item.GetAugmentItemID(0); r.augment_two = item.GetAugmentItemID(1);
	r.augment_three = item.GetAugmentItemID(2); r.augment_four = item.GetAugmentItemID(3);
	r.augment_five = item.GetAugmentItemID(4); r.augment_six = item.GetAugmentItemID(5);
	r.custom_data = item.GetCustomDataString(); r.ornament_icon = item.GetOrnamentationIcon();
	r.ornament_idfile = item.GetOrnamentationIDFile(); r.ornament_hero_model = item.GetOrnamentHeroModel();
	r.guid = item.GetSerialNumber();
	return r;
}

InventoryRow ReadRow(MySQLRequestRow row)
{
	InventoryRow r{};
	auto number = [&](int i) { return row[i] ? strtoull(row[i], nullptr, 10) : 0; };
	r.character_id = number(0); r.slot_id = number(1); r.item_id = number(2); r.charges = number(3); r.color = number(4);
	r.augment_one = number(5); r.augment_two = number(6); r.augment_three = number(7);
	r.augment_four = number(8); r.augment_five = number(9); r.augment_six = number(10); r.instnodrop = number(11);
	r.custom_data = row[12] ? row[12] : ""; r.ornament_icon = number(13); r.ornament_idfile = number(14);
	r.ornament_hero_model = row[15] ? atoi(row[15]) : 0; r.guid = number(16);
	return r;
}

std::vector<std::string> Values(const InventoryRow &r)
{
	return {std::to_string(r.character_id), std::to_string(r.slot_id), std::to_string(r.item_id),
		std::to_string(r.charges), std::to_string(r.color), std::to_string(r.augment_one), std::to_string(r.augment_two),
		std::to_string(r.augment_three), std::to_string(r.augment_four), std::to_string(r.augment_five), std::to_string(r.augment_six),
		std::to_string(r.instnodrop), "X'" + Hex(r.custom_data) + "'", std::to_string(r.ornament_icon),
		std::to_string(r.ornament_idfile), std::to_string(r.ornament_hero_model), std::to_string(r.guid)};
}

bool SameItem(InventoryRow a, InventoryRow b, bool compare_charges = true)
{
	// Runtime serials are regenerated at login. The locked database row provides
	// the saved GUID preimage; compare every other inventory field to memory.
	a.guid = b.guid = 0;
	if (!compare_charges) { a.charges = b.charges = 0; }
	return Values(a) == Values(b);
}

bool MergeStacks(Client *c, const EQ::ItemInstance &source, Plan &plan, const std::vector<int16> &slots, int &remaining)
{
	auto &inventory = c->GetInv();
	for (int16 slot : slots) {
		const auto owned = inventory.GetItem(slot);
		if (!owned || !owned->IsStackable() || owned->GetCharges() <= 0 || owned->GetCharges() >= owned->GetItem()->StackSize ||
			!SameItem(FromItem(c->CharacterID(), slot, *owned), FromItem(c->CharacterID(), slot, source), false)) { continue; }
		const int amount = std::min(remaining, owned->GetItem()->StackSize - owned->GetCharges());
		auto next = std::unique_ptr<EQ::ItemInstance>(owned->Clone());
		next->SetCharges(owned->GetCharges() + amount);
		plan.emplace(slot, std::move(next));
		remaining -= amount;
		if (!remaining) { return true; }
	}
	return false;
}

bool FillEmptySlots(Client *c, const EQ::ItemInstance &source, Plan &plan, const std::vector<int16> &slots, int &remaining)
{
	auto &inventory = c->GetInv();
	const bool stackable = source.IsStackable();
	for (int16 slot : slots) {
		if (inventory.GetItem(slot) || plan.count(slot)) { continue; }
		if (slot > EQ::invslot::GENERAL_END) {
			const auto bag = inventory.GetItem(EQ::InventoryProfile::CalcSlotId(slot));
			if (!bag || !EQ::InventoryProfile::CanItemFitInContainer(source.GetItem(), bag->GetItem())) { continue; }
		}
		auto next = std::unique_ptr<EQ::ItemInstance>(source.Clone());
		const int amount = stackable ? std::min<int>(remaining, source.GetItem()->StackSize) : 1;
		if (stackable) {
			next->SetCharges(amount);
			const EQ::ItemInstance serial_source(source.GetItem(), amount);
			next->SetSerialNumber(serial_source.GetSerialNumber());
		}
		plan.emplace(slot, std::move(next));
		if (source.IsClassBag()) {
			for (uint8 i = 0; i < EQ::invbag::SLOT_COUNT; ++i) {
				const auto child = source.GetItem(i);
				if (!child) { continue; }
				if (i >= source.GetItem()->BagSlots || child->IsClassBag()) { return false; }
				plan.emplace(EQ::InventoryProfile::CalcSlotId(slot, i), std::unique_ptr<EQ::ItemInstance>(child->Clone()));
			}
		}
		remaining -= amount;
		if (!remaining) { return true; }
	}
	return false;
}

bool BuildPlan(Client *c, const EQ::ItemInstance &source, Plan &plan, bool corpse_loot)
{
	auto &inventory = c->GetInv();
	std::vector<int16> satchel, slots;
	for (int16 slot = EQ::invslot::GENERAL_BEGIN; slot <= EQ::invslot::GENERAL_END; ++slot) {
		if (!(inventory.GetLookup()->PossessionsBitmask & (uint64{1} << slot))) { continue; }
		slots.push_back(slot);
		const auto bag = inventory.GetItem(slot);
		if (!bag || !bag->IsClassBag()) { continue; }
		const bool preferred = corpse_loot && slot == EQ::invslot::GENERAL_BEGIN &&
			bag->GetID() == NightcapSale::BagID && !source.IsClassBag() &&
			EQ::InventoryProfile::CanItemFitInContainer(source.GetItem(), bag->GetItem());
		if (!preferred && NightcapSale::ManualBag(bag->GetItem()->ID)) { continue; }
		auto &children = preferred ? satchel : slots;
		for (uint8 index = 0; index < bag->GetItem()->BagSlots && index < EQ::invbag::SLOT_COUNT; ++index) {
			children.push_back(EQ::InventoryProfile::CalcSlotId(slot, index));
		}
	}
	const bool stackable = source.IsStackable();
	int remaining = stackable ? source.GetCharges() : 1;
	if (remaining <= 0 || (stackable && source.GetItem()->StackSize <= 0)) { return false; }
	// Top up carried supplies before adding loot to the sale pile. Only new
	// stacks prefer the slot-one satchel. Commit the entire drop together.
	if (stackable && (MergeStacks(c, source, plan, slots, remaining) ||
		MergeStacks(c, source, plan, satchel, remaining))) { return true; }
	return FillEmptySlots(c, source, plan, satchel, remaining) ||
		FillEmptySlots(c, source, plan, slots, remaining);
}

bool BuildCursorPlan(Client *c, const EQ::ItemInstance &source, Plan &plan)
{
	// Classic manual clicks retain cursor pickup. Never overwrite or extend an
	// occupied cursor queue; automatic advanced loot remains inventory-only.
	plan.clear();
	if (!c->GetInv().CursorEmpty() || !(c->GetInv().GetLookup()->PossessionsBitmask & (uint64{1} << EQ::invslot::slotCursor))) { return false; }
	plan.emplace(EQ::invslot::slotCursor, std::unique_ptr<EQ::ItemInstance>(source.Clone()));
	if (source.IsClassBag()) {
		for (uint8 i = 0; i < EQ::invbag::SLOT_COUNT; ++i) {
			const auto child = source.GetItem(i);
			if (!child) { continue; }
			if (i >= source.GetItem()->BagSlots || child->IsClassBag()) { return false; }
			plan.emplace(EQ::InventoryProfile::CalcSlotId(EQ::invslot::slotCursor, i), std::unique_ptr<EQ::ItemInstance>(child->Clone()));
		}
	}
	return true;
}

bool TransactionTablesReady()
{
	const auto expected = InventoryRepository::Columns();
	auto columns = database.QueryDatabase(std::string("SHOW COLUMNS FROM inventory"), false);
	if (!columns.Success() || columns.RowCount() != expected.size()) { return false; }
	size_t index = 0;
	for (auto row : columns) { if (!row[0] || expected[index++] != row[0]) { return false; } }
	auto tables = database.QueryDatabase(std::string(
		"SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND ENGINE='InnoDB' "
		"AND TABLE_NAME IN ('inventory','character_advloot_claims','character_evolving_items')"), false);
	if (!tables.Success() || tables.RowCount() != 1 || !tables.begin()[0] || atoi(tables.begin()[0]) != 3) { return false; }
	auto triggers = database.QueryDatabase(std::string(
		"SELECT COUNT(*) FROM information_schema.TRIGGERS WHERE TRIGGER_SCHEMA=DATABASE() "
		"AND EVENT_OBJECT_TABLE IN ('inventory','character_advloot_claims','character_evolving_items')"), false);
	return triggers.Success() && triggers.RowCount() == 1 && triggers.begin()[0] && atoi(triggers.begin()[0]) == 0;
}

bool PersistEvolution(uint32 character, int16 slot, EQ::ItemInstance &item)
{
	const bool equipped = slot >= EQ::invslot::EQUIPMENT_BEGIN && slot <= EQ::invslot::EQUIPMENT_END;
	item.SetEvolveEquipped(equipped);
	if (!item.IsEvolving()) { return true; }
	// NPC corpse serialization cannot provide an existing character-owned evolve
	// record. Refuse such a cross-owner instance instead of resetting its progress.
	if (item.GetEvolveUniqueID()) { return false; }
	const auto final_item = EvolvingItemsManager::Instance()->GetFinalItemID(item);
	auto inserted = database.QueryDatabase(fmt::format(
		"INSERT INTO character_evolving_items (character_id,item_id,activated,equipped,current_amount,progression,final_item_id) "
		"VALUES ({},{},0,{},{},0,{})", character, item.GetID(), equipped ? 1 : 0, item.GetEvolveCurrentAmount(), final_item), false);
	if (!inserted.Success() || inserted.RowsAffected() != 1) { return false; }
	auto id = database.QueryDatabase(std::string("SELECT LAST_INSERT_ID()"), false);
	if (!id.Success() || id.RowCount() != 1 || !id.begin()[0]) { return false; }
	const auto unique_id = strtoull(id.begin()[0], nullptr, 10);
	if (!unique_id) { return false; }
	item.SetEvolveUniqueID(unique_id); item.SetEvolveCharID(character); item.SetEvolveItemID(item.GetID());
	item.SetEvolveFinalItemID(final_item); item.CalculateEvolveProgression();
	return true;
}
}

bool ValidDropID(const std::string &id)
{
	if (id.size() != 36) { return false; }
	for (size_t i = 0; i < id.size(); ++i) {
		if (i == 8 || i == 13 || i == 18 || i == 23) { if (id[i] != '-') { return false; } }
		else if (!((id[i] >= '0' && id[i] <= '9') || (id[i] >= 'a' && id[i] <= 'f'))) { return false; }
	}
	return true;
}

std::string NewDropID() { return Strings::ToLower(EQ::Util::UUID::Generate().ToString()); }

bool StudyLearningItem(Client *client, int16_t slot)
{
	const auto *item = client->GetInv().GetItem(slot);
	const auto *tome = item ? NightcapAALearning::Find(item->GetID()) : nullptr;
	if (!tome || !client->GetInv().SupportsClickCasting(slot)) { return false; }
	const auto where = fmt::format("character_id={} AND slot_id={}", client->CharacterID(), slot);
	auto locked = database.QueryDatabase(fmt::format("SELECT {} FROM inventory WHERE {} FOR UPDATE",
		InventoryRepository::ColumnsRaw(), where), false);
	if (!locked.Success() || locked.RowCount() != 1 ||
		!SameItem(ReadRow(*locked.begin()), FromItem(client->CharacterID(), slot, *item))) {
		return false;
	}
	if (!tome->Expendable()) { return true; }
	const auto count = item->GetCharges();
	if (count < 1 || (count > 1 && !item->IsStackable())) { return false; }
	const auto sql = count == 1 ? fmt::format("DELETE FROM inventory WHERE {}", where)
		: fmt::format("UPDATE inventory SET charges={} WHERE {}", count - 1, where);
	auto consumed = database.QueryDatabase(sql, false);
	return consumed.Success() && consumed.RowsAffected() == 1;
}

ClaimStatus ReadClaim(const std::string &id)
{
	if (!ValidDropID(id)) { return ClaimStatus::Unavailable; }
	auto result = database.QueryDatabase(fmt::format("SELECT drop_id FROM character_advloot_claims WHERE drop_id='{}'", id), false);
	if (!result.Success() || result.RowCount() > 1) { return ClaimStatus::Unavailable; }
	return result.RowCount() ? ClaimStatus::Claimed : ClaimStatus::Available;
}

static TransferResult ReceiveItemImpl(Client *c, const EQ::ItemInstance &item, const std::vector<std::string> &drop_ids, bool quiet, Destination destination, int16 donor_slot = INVALID_INDEX)
{
	if (!c || !c->Connected() || !c->ClientDataLoaded() || !item.GetItem() || drop_ids.empty() ||
		drop_ids.size() > 11 || std::set<std::string>(drop_ids.begin(), drop_ids.end()).size() != drop_ids.size() ||
		!std::all_of(drop_ids.begin(), drop_ids.end(), ValidDropID)) { return TransferResult::Declined; }
	Plan plan;
	const int16 equip = destination == Destination::InventoryOrCursor ? c->FindLootEquipSlot(item) : EQ::invslot::SLOT_INVALID;
	bool placed = equip != EQ::invslot::SLOT_INVALID;
	if (placed) { plan.emplace(equip, std::unique_ptr<EQ::ItemInstance>(item.Clone())); }
	else if (destination != Destination::Cursor) {
		placed = BuildPlan(c, item, plan, destination == Destination::CorpseInventory || destination == Destination::InventoryOrCursor);
	}
	if (!placed && (destination == Destination::Cursor || destination == Destination::InventoryOrCursor)) {
		placed = BuildCursorPlan(c, item, plan);
	}
	if (!placed) { if (!quiet) { c->Message(Chat::Red, "There is not enough inventory space for this loot."); } return TransferResult::Declined; }
	if (!TransactionTablesReady()) { if (!quiet) { c->Message(Chat::Red, "Advanced loot storage is unavailable."); } return TransferResult::Declined; }
	auto active = database.QueryDatabase(std::string("SELECT @@in_transaction"), false);
	if (!active.Success() || active.RowCount() != 1 || !active.begin()[0] || atoi(active.begin()[0]) != 0 ||
		!database.QueryDatabase(std::string("START TRANSACTION"), false).Success()) { return TransferResult::Declined; }
	RollbackGuard transaction;
	auto rollback = [&]() {
		// Never retry a failed write after a connection change. A rollback may
		// reconnect, but no further mutation follows it on this attempt.
		database.QueryDatabase(std::string("ROLLBACK"), false);
		transaction.Release();
		return TransferResult::Declined;
	};
	std::map<uint32, InventoryRow> saved;
	auto rows = database.QueryDatabase(fmt::format("SELECT {} FROM inventory WHERE character_id={} FOR UPDATE",
		InventoryRepository::ColumnsRaw(), c->CharacterID()), false);
	if (!rows.Success()) { return rollback(); }
	for (auto row : rows) { const auto r = ReadRow(row); if (!saved.emplace(r.slot_id, r).second) { return rollback(); } }
	if (donor_slot != INVALID_INDEX) {
		const auto donor = c->GetInv().GetItem(donor_slot);
		const auto old = saved.find(donor_slot);
		if (!donor || old == saved.end() || !SameItem(old->second, FromItem(c->CharacterID(), donor_slot, *donor))) {
			return rollback();
		}
		auto consumed = database.QueryDatabase(fmt::format(
			"DELETE FROM inventory WHERE character_id={} AND slot_id={} AND item_id={}",
			c->CharacterID(), donor_slot, donor->GetID()), false);
		if (!consumed.Success() || consumed.RowsAffected() != 1) { return rollback(); }
	}
	if (equip != EQ::invslot::SLOT_INVALID) {
		// Equipment selection depends on other worn slots (notably both hands).
		// Lock and compare their persisted preimages before committing the choice.
		for (int16 slot = EQ::invslot::EQUIPMENT_BEGIN; slot <= EQ::invslot::EQUIPMENT_END; ++slot) {
			const auto current = c->GetInv().GetItem(slot);
			const auto old = saved.find(slot);
			if (current ? (old == saved.end() || !SameItem(old->second, FromItem(c->CharacterID(), slot, *current))) : old != saved.end()) { return rollback(); }
		}
	}
	if (plan.count(EQ::invslot::slotCursor)) {
		for (int16 slot = EQ::invbag::CURSOR_BAG_BEGIN; slot <= EQ::invbag::CURSOR_BAG_END; ++slot) {
			if (saved.count(slot)) { return rollback(); }
		}
	}
	for (const auto &[slot, next] : plan) {
		const auto current = c->GetInv().GetItem(slot);
		const auto old = saved.find(slot);
		if (current ? (old == saved.end() || !SameItem(old->second, FromItem(c->CharacterID(), slot, *current))) : old != saved.end()) { return rollback(); }
		if (slot > EQ::invslot::GENERAL_END && slot != EQ::invslot::slotCursor) {
			const int16 parent = EQ::InventoryProfile::CalcSlotId(slot);
			if (!plan.count(parent)) {
				const auto bag = c->GetInv().GetItem(parent);
				if (!bag || !saved.count(parent) || !SameItem(saved.at(parent), FromItem(c->CharacterID(), parent, *bag))) { return rollback(); }
			}
		}
		if (next->IsClassBag() && !current) {
			for (uint8 i = 0; i < EQ::invbag::SLOT_COUNT; ++i) {
				if (saved.count(EQ::InventoryProfile::CalcSlotId(slot, i))) { return rollback(); }
			}
		}
	}
	std::string audit;
	for (auto &[slot, next] : plan) {
		if (!PersistEvolution(c->CharacterID(), slot, *next)) { return rollback(); }
		auto r = FromItem(c->CharacterID(), slot, *next);
		const auto values = Values(r);
		std::string query;
		if (!saved.count(slot)) {
			query = "INSERT INTO inventory (" + InventoryRepository::ColumnsRaw() + ") VALUES (" + Strings::Implode(",", values) + ")";
		} else {
			std::vector<std::string> assignments;
			const auto columns = InventoryRepository::Columns();
			for (size_t i = 2; i < columns.size(); ++i) { assignments.push_back("`" + columns[i] + "`=" + values[i]); }
			query = fmt::format("UPDATE inventory SET {} WHERE character_id={} AND slot_id={} AND guid={}",
				Strings::Implode(",", assignments), c->CharacterID(), slot, saved.at(slot).guid);
		}
		auto write = database.QueryDatabase(query, false);
		if (!write.Success() || write.RowsAffected() != 1) { return rollback(); }
		audit += Strings::Implode("|", values) + "\n";
	}
	for (const auto &id : drop_ids) {
		auto claim = database.QueryDatabase(fmt::format(
			"INSERT INTO character_advloot_claims (drop_id,character_id,item_id,charges,inventory_after) VALUES ('{}',{},{},{},X'{}')",
			id, c->CharacterID(), item.GetID(), item.GetCharges(), Hex(audit)), false);
		if (!claim.Success() || claim.RowsAffected() != 1) { return rollback(); }
	}
	if (!database.QueryDatabase(std::string("COMMIT"), false).Success()) {
		database.QueryDatabase(std::string("ROLLBACK"), false);
		transaction.Release();
		c->QuarantineItemTransfer("The loot transfer could not be confirmed. Reconnect to reload your inventory.");
		return TransferResult::Uncertain;
	}
	transaction.Release();
	if (donor_slot != INVALID_INDEX) {
		std::unique_ptr<EQ::ItemInstance> consumed(c->GetInv().PopItem(donor_slot));
	}
	// No quest callbacks, inventory packets or in-memory mutations preceded the
	// acknowledged commit. Installing clones cannot cause another database write.
	for (const auto &[slot, next] : plan) {
		if (c->GetInv().PutItem(slot, *next) != slot) {
			c->QuarantineItemTransfer("Your loot was saved. Reconnect to reload your inventory.");
			return TransferResult::Uncertain;
		}
	}
	for (const auto &[slot, next] : plan) { c->SendItemPacket(slot, c->GetInv().GetItem(slot), ItemPacketTrade); }
	c->CalcBonuses();
	if (equip != EQ::invslot::SLOT_INVALID) { c->NotifyLootEquipped(*plan.at(equip), equip); }
	return TransferResult::Delivered;
}

TransferResult ConvertOrnament(Client *c)
{
	if (!c || !c->trade || c->trade->cp || c->trade->sp || c->trade->gp || c->trade->pp) {
		return TransferResult::Declined;
	}
	int16 slot = INVALID_INDEX;
	for (int16 index = EQ::invslot::TRADE_BEGIN; index <= EQ::invslot::TRADE_NPC_END; ++index) {
		if (!c->GetInv().GetItem(index)) { continue; }
		if (slot != INVALID_INDEX) { return TransferResult::Declined; }
		slot = index;
	}
	if (slot == INVALID_INDEX) { return TransferResult::Declined; }
	const auto donor = c->GetInv().GetItem(slot);
	const auto base_hero = donor->GetItem()->HerosForgeModel;
	const auto shown_hero = donor->GetOrnamentHeroModel(0);
	if (shown_hero && shown_hero != (base_hero < 1000 ? base_hero * 100 : base_hero)) {
		return TransferResult::Declined;
	}
	if (!NightcapOrnaments::SocketType(*donor->GetItem()) || donor->IsEvolving() || donor->IsScaling() ||
		donor->GetEvolveUniqueID() || !donor->GetCustomDataString().empty() ||
		(donor->IsStackable() && donor->GetCharges() != 1) || donor->GetOrnamentationIcon() ||
		donor->GetOrnamentationIDFile() || (donor->GetColor() && donor->GetColor() != donor->GetItem()->Color)) {
		return TransferResult::Declined;
	}
	for (int i = 0; i < EQ::invaug::SOCKET_COUNT; ++i) {
		if (donor->GetAugment(i)) { return TransferResult::Declined; }
	}
	try {
		auto mapping = database.QueryDatabase(fmt::format(
			"SELECT ornament FROM nightcap_ornament_source WHERE donor={}", donor->GetID()), false);
		if (!mapping.Success() || mapping.RowCount() != 1) { return TransferResult::Declined; }
		const auto design = database.GetItem(Strings::ToUnsignedInt(mapping.begin()[0]));
		if (!design || !NightcapOrnaments::Design(*design)) { return TransferResult::Declined; }
		EQ::ItemInstance ornament(design, 1);
		ornament.SetAttuned(donor->IsAttuned());
		return ReceiveItemImpl(c, ornament, {NewDropID()}, true, Destination::Inventory, slot);
	} catch (...) {
		c->QuarantineItemTransfer("Reconnect to check the saved result of your ornament exchange.");
		return TransferResult::Uncertain;
	}
}

TransferResult ReceiveItem(Client *c, const EQ::ItemInstance &item, const std::vector<std::string> &drop_ids, bool quiet, Destination destination)
{
	try { return ReceiveItemImpl(c, item, drop_ids, quiet, destination); }
	catch (...) {
		if (c) { c->QuarantineItemTransfer("The loot transfer was interrupted. Reconnect to reload your inventory."); }
		return TransferResult::Uncertain;
	}
}

std::vector<int16_t> ForgeSlots(Client *c)
{
	std::vector<int16_t> result;
	for (int16 slot = EQ::invslot::GENERAL_BEGIN; slot <= EQ::invslot::GENERAL_END; ++slot) {
		if (!(c->GetInv().GetLookup()->PossessionsBitmask & (uint64{1} << slot))) { continue; }
		result.push_back(slot);
		const auto bag = c->GetInv().GetItem(slot);
		if (!bag || !bag->IsClassBag()) { continue; }
		for (uint8 i = 0; i < bag->GetItem()->BagSlots && i < EQ::invbag::SLOT_COUNT; ++i) {
			result.push_back(EQ::InventoryProfile::CalcSlotId(slot, i));
		}
	}
	return result;
}

TransferResult RefitLanternItem(Client *c, int16_t slot, uint32_t target_id, const std::string &request_id)
{
	using namespace NightcapLantern;
	if (!c || !c->Connected() || !c->ClientDataLoaded() || c->IsZoning() || c->IsDead() || c->IsEngaged() ||
		c->IsCasting() || c->IsAIControlled() || (c->trade && c->trade->With()) || c->GetTradeskillObject() ||
		c->IsLooting() || c->GetMerchantSessionEntityID() || !c->GetInv().CursorEmpty()) { return TransferResult::Declined; }
	auto uncertain=[&]() {
		c->QuarantineItemTransfer("Your armor refit could not be confirmed. Reconnect to reload your saved equipment.");
		return TransferResult::Uncertain;
	};
	try {
		auto supported=ForgeSlots(c);
		for (auto worn:WornSlots) { supported.push_back(static_cast<int16_t>(worn)); }
		if (std::find(supported.begin(),supported.end(),slot)==supported.end()) { return TransferResult::Declined; }
		const auto item=c->GetInv().GetItem(slot);
		if (!item || !item->GetItem() || !IsArmor(item->GetID()) || !IsArmor(target_id) ||
			item->IsStackable() || item->IsEvolving() || item->IsScaling() || item->GetEvolveUniqueID()) { return TransferResult::Declined; }
		const auto target=database.GetItem(target_id);
		const auto identity=Decode(target_id);
		if (!target || target->ID!=target_id || target->Classes!=FitClasses[identity.fit] ||
			target->Slots!=(1u<<WornSlots[identity.slot]) || target->ReqLevel!=RequiredLevel(identity.grade,identity.slot) ||
			target->ItemType!=10 || target->FreeTrade || target->FVNoDrop!=1 || target->NoDrop ||
			!target->NoTransfer || !target->NoPet || !target->NoRent || target->Price || target->FixedSellPrice ||
			target->LoreFlag || target->Attuneable) { return TransferResult::Declined; }
		EQ::ItemInstance replacement(*item);
		*const_cast<EQ::ItemData *>(replacement.GetItem())=*target;
		if (!item->GetColor() || item->GetColor()==item->GetItem()->Color) { replacement.SetColor(target->Color); }
		for (uint8 i=0;i<EQ::invaug::SOCKET_COUNT;++i) {
			const auto augment=item->GetAugment(i);
			if (augment && (item->GetItem()->AugSlotType[i]!=target->AugSlotType[i] ||
				c->IsAugmentRestricted(target->ItemType,augment->GetItem()->AugRestrict))) { return TransferResult::Declined; }
		}
		RefitRequest request;
		request.character=c->CharacterID(); request.level=c->GetLevel(); request.classes=c->GetClassMask();
		request.source_default_color=item->GetItem()->Color; request.target_default_color=target->Color;
		request.request_id=request_id;
		for (auto candidate:supported) { request.supported_slots.push_back(static_cast<uint32_t>(candidate)); }
		auto fields=[&](int16_t where,const EQ::ItemInstance &instance) {
			auto row=Values(FromItem(c->CharacterID(),where,instance));
			row[12]=Hex(instance.GetCustomDataString());
			return row;
		};
		request.before=fields(slot,*item); request.after=fields(slot,replacement);
		if (slot>EQ::invslot::GENERAL_END) {
			const auto parent=EQ::InventoryProfile::CalcSlotId(slot);
			const auto bag=c->GetInv().GetItem(parent);
			if (!bag || !bag->IsClassBag() || !EQ::InventoryProfile::CanItemFitInContainer(target,bag->GetItem())) { return TransferResult::Declined; }
			request.parent=fields(parent,*bag);
		}
		auto session=database.QueryDatabase(std::string("SELECT @@in_transaction,@@autocommit"),false);
		if (!session.Success() || session.RowCount()!=1 || !session.begin()[0] || !session.begin()[1]) { return uncertain(); }
		if (std::string(session.begin()[0])!="0" || std::string(session.begin()[1])!="1") { return TransferResult::Declined; }
		if (!c->SaveTaskState()) { return TransferResult::Declined; }
		const auto query=[](const std::string &sql) {
			auto result=database.QueryDatabase(sql,false);
			NightcapBazaar::Reply reply{result.Success(),result.RowsAffected(),result.LastInsertedID(),{}};
			if (reply.ok) {
				for (auto row:result) {
					NightcapBazaar::Row values;
					for (uint32 i=0;i<result.ColumnCount();++i) { values.push_back(row[i] ? row[i] : ""); }
					reply.rows.push_back(std::move(values));
				}
			}
			return reply;
		};
		const auto result=Refit(query,request);
		if (result==NightcapBazaar::Status::Uncertain) { return uncertain(); }
		if (result!=NightcapBazaar::Status::Committed) { return TransferResult::Declined; }
		if (c->GetInv().PutItem(slot,replacement)!=slot) { return uncertain(); }
		c->SendItemPacket(slot,c->GetInv().GetItem(slot),ItemPacketTrade);
		c->CalcBonuses();
		if (slot>=EQ::invslot::EQUIPMENT_BEGIN && slot<=EQ::invslot::EQUIPMENT_END) {
			c->SendWearChange(EQ::InventoryProfile::CalcMaterialFromSlot(slot));
		}
		return TransferResult::Delivered;
	} catch (...) { return uncertain(); }
}

bool CanTrainItem(Client *c, const EQ::ItemInstance *item)
{
	if (!c || !item || !RuleB(Items, PowerSourceItemXP) || !item->GetItem() ||
		item->IsEvolving() || item->GetEvolveUniqueID() || item->IsScaling() || item->IsStackable()) { return false; }
	const auto definition = item->GetItem();
	const auto tier = NightcapItemXP::Family(definition, [definition](uint32_t id) -> const EQ::ItemData * {
		const auto *row = database.GetItem(id);
		if (row && NightcapRaidAug::IsReward(id) && (row->ItemType != EQ::item::ItemTypeAugmentation || row->LoreGroup != -1 ||
			row->ReqLevel != definition->ReqLevel || row->RecLevel != definition->RecLevel)) { return nullptr; }
		return row;
	});
	if (tier < 0 || c->GetLevel() < std::max(definition->ReqLevel, definition->RecLevel)) { return false; }
	const auto metadata = NightcapItemXP::ReadMetadata(item->GetCustomDataString(), item->GetID(), static_cast<uint8_t>(tier));
	return metadata.valid;
}

static bool TrainingLoreConflict(Client *c, const EQ::ItemInstance *source, const EQ::ItemData *target)
{
	if (!c->CheckLoreConflict(target)) { return false; }
	// Replacing the source is not acquiring a second member of its own lore
	// group. Still check every other worn item, all augments and other custody.
	if (target->LoreGroup <= 0 || source->GetItem()->LoreGroup != target->LoreGroup || c->PetArmorLoreConflict(target)) { return true; }
	auto &inventory = c->GetInv();
	if (inventory.HasItemByLoreGroup(target->LoreGroup, static_cast<uint8>(~(invWhereWorn | invWhereSharedBank))) != INVALID_INDEX) { return true; }
	for (int16 slot = EQ::invslot::EQUIPMENT_BEGIN; slot <= EQ::invslot::EQUIPMENT_END; ++slot) {
		const auto item = inventory.GetItem(slot);
		if (!item) { continue; }
		if (slot != EQ::invslot::slotPowerSource && item->GetItem()->LoreGroup == target->LoreGroup) { return true; }
		for (uint8 i = 0; i < EQ::invaug::SOCKET_COUNT; ++i) {
			const auto augment = item->GetAugment(i);
			if (augment && augment->GetItem()->LoreGroup == target->LoreGroup) { return true; }
		}
	}
	return false;
}

static std::string TrainingFeedSQL(Client *c, const NightcapBazaar::Row &before, const NightcapBazaar::Row &after)
{
	auto &inventory = c->GetInv();
	NightcapBazaar::Rows queue;
	for (auto it = inventory.cursor_cbegin(); it != inventory.cursor_cend(); ++it) {
		if (!*it || queue.size() >= EQ::invbag::CURSOR_BAG_COUNT) { return {}; }
		const auto slot = queue.empty() ? EQ::invslot::slotCursor :
			static_cast<int16>(EQ::invbag::CURSOR_BAG_BEGIN + queue.size());
		if ((*it)->IsClassBag()) {
			// Cursor child rows overlap the limbo range. Emptying an ambiguous
			// loaded bag onto the cursor would need a separate custody transfer.
			for (uint8 i = 0; i < EQ::invbag::SLOT_COUNT; ++i) { if ((*it)->GetItem(i)) { return {}; } }
		}
		auto row = Values(FromItem(c->CharacterID(), slot, **it));
		row[12] = Hex((*it)->GetCustomDataString());
		queue.push_back(std::move(row));
	}
	return NightcapItemXP::FeedSQL(before, after, std::move(queue),
		{EQ::invslot::slotCursor, EQ::invbag::CURSOR_BAG_BEGIN, EQ::invbag::CURSOR_BAG_END});
}

static TransferResult ApplyItemExperience(Client *c, uint64_t experience, uint32_t aa_points,
	const EQ::ItemInstance *donor = nullptr)
{
	if (!c || !c->Connected() || !c->ClientDataLoaded() || c->IsDead() || (!experience && !donor)) { return TransferResult::Declined; }
	const bool spend_aa = aa_points != 0;
	if (spend_aa && (!c->HasValidEarnedAAState() || c->GetPP().aapoints != aa_points ||
		aa_points > UINT32_MAX - c->GetPP().aapoints_spent ||
		aa_points > UINT32_MAX - c->GetEPP().expended_aa)) { return TransferResult::Declined; }
	const int16 slot = EQ::invslot::slotPowerSource;
	const auto item = c->GetInv().GetItem(slot);
	if (!CanTrainItem(c, item)) { return TransferResult::Declined; }
	using namespace NightcapItemXP;
	const auto tier = static_cast<uint8_t>(Tier(item->GetID()));
	const auto metadata = ReadMetadata(item->GetCustomDataString(), item->GetID(), tier);
	const auto progress = donor ? FeedProgress(tier, metadata.progress, static_cast<uint8_t>(Tier(donor->GetID())))
		: Advance(tier, metadata.progress, Award(experience, c->GetLevel()));
	if (!progress.valid || (progress.tier == tier && progress.progress == metadata.progress)) { return TransferResult::Declined; }
	auto uncertain = [&]() {
		c->QuarantineItemTransfer("Your item's training progress could not be confirmed. Reconnect to reload your inventory.");
		return TransferResult::Uncertain;
	};
	try {
		const uint32_t step = TierStep(item->GetID());
		const auto target = database.GetItem(item->GetID() + (progress.tier - tier) * step);
		if (!target) { return TransferResult::Declined; }
		if (target->ID != item->GetID() && TrainingLoreConflict(c, item, target)) { return TransferResult::Declined; }
		EQ::ItemInstance replacement(*item);
		*const_cast<EQ::ItemData *>(replacement.GetItem()) = *target;
		if (donor && donor->IsAttuned()) { replacement.SetAttuned(true); }
		if (!item->GetColor() || item->GetColor() == item->GetItem()->Color) { replacement.SetColor(target->Color); }
		replacement.DeleteCustomData(Key);
		const auto after_data = WriteMetadata(metadata, target->ID, progress.progress);
		replacement.SetCustomDataString(after_data); // also reapplies the owned grip projection
		if (!metadata.fields.count(NightcapPaladinGrip::Key)) { replacement.DeleteCustomData(NightcapPaladinGrip::Key); }
		if (replacement.GetCustomDataString() != after_data) { return TransferResult::Declined; }
		for (uint8 i = 0; i < EQ::invaug::SOCKET_COUNT; ++i) {
			const auto augment = item->GetAugment(i);
			if (augment && (item->GetItem()->AugSlotType[i] != target->AugSlotType[i] ||
				c->IsAugmentRestricted(replacement.GetItem()->ItemType, augment->GetItem()->AugRestrict))) { return TransferResult::Declined; }
		}
		auto before = Values(FromItem(c->CharacterID(), slot, *item));
		auto after = Values(FromItem(c->CharacterID(), slot, replacement));
		before[12] = Hex(item->GetCustomDataString());
		after[12] = Hex(after_data);
		// As in canonical AA purchases, the connected session owns newly earned
		// wallet/progress. Persist it with this debit; never invoke a profile
		// save before the engine/session guards or overwrite durable expenditure.
		const auto wallet = aa_points;
		const auto spent = spend_aa ? c->GetPP().aapoints_spent : 0;
		const auto expended = spend_aa ? c->GetEPP().expended_aa : 0;
		const auto sql = donor ? TrainingFeedSQL(c, before, after)
			: spend_aa ? NightcapItemXP::PaidUpdateSQL(before, after, wallet, spent, expended,
			c->GetPP().expAA, c->GetPP().exp)
			: NightcapItemXP::UpdateSQL(before, after);
		if (sql.empty()) { return TransferResult::Declined; }
		// The feed's compound statement commits the cursor and target in one
		// transaction. Combat and AA training still use a single UPDATE.
		const std::string tables = spend_aa ? "IN ('inventory','character_data')" : "='inventory'";
		auto engine = database.QueryDatabase("SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME " + tables + " AND ENGINE='InnoDB'", false);
		auto triggers = database.QueryDatabase("SELECT COUNT(*) FROM information_schema.TRIGGERS WHERE TRIGGER_SCHEMA=DATABASE() AND EVENT_OBJECT_TABLE " + tables, false);
		auto transaction = database.QueryDatabase(std::string("SELECT @@in_transaction,@@autocommit"), false);
		if (!engine.Success() || engine.RowCount() != 1 || !engine.begin()[0] || atoi(engine.begin()[0]) != (spend_aa ? 2 : 1) ||
			!triggers.Success() || triggers.RowCount() != 1 || !triggers.begin()[0] || atoi(triggers.begin()[0]) != 0 ||
			!transaction.Success() || transaction.RowCount() != 1 || !transaction.begin()[0] || !transaction.begin()[1] ||
			atoi(transaction.begin()[0]) != 0 || atoi(transaction.begin()[1]) != 1) { return TransferResult::Declined; }
		const auto updated = database.QueryDatabase(sql, false);
		if (!updated.Success() || (!donor && updated.RowsAffected() != (spend_aa ? 2 : 1))) { return uncertain(); }
		if (spend_aa) {
			c->GetPP().aapoints = 0;
			c->GetPP().aapoints_spent = spent + wallet;
			c->GetEPP().expended_aa = expended + wallet;
		}
		const auto old_id = item->GetID();
		if (donor) {
			c->DeleteItemInInventory(EQ::invslot::slotCursor, 0, true, false);
			if (c->ClientVersion() >= EQ::versions::ClientVersion::RoF) {
				if (const auto next = c->GetInv().GetItem(EQ::invslot::slotCursor)) {
					c->SendItemPacket(EQ::invslot::slotCursor, next, ItemPacketLimbo);
				}
			}
		}
		if (c->GetInv().PutItem(slot, replacement) != slot) { return uncertain(); }
		if (old_id != target->ID) {
			c->SendItemPacket(slot, c->GetInv().GetItem(slot), ItemPacketTrade);
			c->CalcBonuses();
			c->Message(Chat::Green, "Your training item has advanced to %s!", target->Name);
		} else if (Percent(tier, progress.progress) != Percent(tier, metadata.progress)) {
			// The item name carries whole-percent progress.
			c->SendItemPacket(slot, c->GetInv().GetItem(slot), ItemPacketTrade);
			if (progress.progress * 10 / Cost(tier) != metadata.progress * 10 / Cost(tier)) {
				c->Message(Chat::Yellow, "%s training: %u%% toward the next quality.", target->Name, Percent(tier, progress.progress));
			}
		}
		if (spend_aa) {
			c->SendAlternateAdvancementPoints();
			c->SendAlternateAdvancementStats();
			c->Message(Chat::Green, "Item Attunement spent %u AA point%s on your training item.",
				wallet, wallet == 1 ? "" : "s");
		}
		return TransferResult::Delivered;
	} catch (...) { return uncertain(); }
}

TransferResult AwardItemExperience(Client *c, uint64_t experience)
{
	return ApplyItemExperience(c, experience, 0);
}

void AttuneItem(Client *c)
{
	if (!c || !c->Connected() || !c->ClientDataLoaded()) { return; }
	if (c->IsDead() || c->IsUnconscious() || c->IsCasting() ||
		!RuleB(Items, PowerSourceItemXP) || !c->HasValidEarnedAAState()) {
		c->Message(Chat::Red, "You cannot use Item Attunement right now.");
		return;
	}
	const auto points = c->GetPP().aapoints;
	if (!points) {
		c->Message(Chat::Red, "Item Attunement requires unspent AA points.");
		return;
	}
	const auto experience = NightcapItemXPAA::ExperienceForPoints(c->GetEXPForLevel(c->GetLevel()),
		c->GetEXPForLevel(c->GetLevel() + 1), RuleI(AA, LevelBasedPointsPerLevel), points);
	if (!experience) {
		c->Message(Chat::Red, "Item Attunement requires level-based AA progression.");
		return;
	}
	if (ApplyItemExperience(c, experience, points) == TransferResult::Declined) {
		c->Message(Chat::Red, "Item Attunement could not train your Power Source item. No AA points were spent.");
	}
}

void RefreshTrainingDisplay(Client *c, int16_t from, int16_t to)
{
	// ponytail: zone-local set; a stale entry only costs one extra item packet.
	static std::set<uint32> stripped_cursor; // characters whose cursor holds a stripped copy
	const int16_t power = EQ::invslot::slotPowerSource, cursor = EQ::invslot::slotCursor;
	const auto send = [c](int16_t slot) {
		const auto item = c->GetInv().GetItem(slot);
		const bool shown = slot <= EQ::invslot::GENERAL_END ||
			EQ::ValueWithin(slot, EQ::invbag::GENERAL_BAGS_BEGIN, EQ::invbag::GENERAL_BAGS_END) ||
			EQ::ValueWithin(slot, EQ::invslot::BANK_BEGIN, EQ::invslot::BANK_END) ||
			EQ::ValueWithin(slot, EQ::invbag::BANK_BAGS_BEGIN, EQ::invbag::BANK_BAGS_END);
		if (shown && slot != cursor && item && NightcapItemXP::Candidate(item->GetItem())) {
			c->SendItemPacket(slot, item, ItemPacketTrade);
		}
	};
	if (from == power || to == power) {
		send(power);
		const auto other = from == power ? to : from; // now holds what left the Power Source slot
		if (other == cursor) { stripped_cursor.insert(c->CharacterID()); } else { send(other); }
	} else if ((from == cursor || to == cursor) && stripped_cursor.erase(c->CharacterID())) {
		send(from == cursor ? to : from);
	}
}

static bool PlainUpgradeMetadata(const EQ::ItemInstance *item)
{
	const auto data = item->GetCustomDataString();
	if (data.empty()) { return true; }
	const auto tier = NightcapItemXP::Tier(item->GetID());
	if (tier < 0) { return false; }
	const auto metadata = NightcapItemXP::ReadMetadata(data, item->GetID(), static_cast<uint8_t>(tier));
	// Existing box/forge restrictions remain. Only our own partial XP may be
	// discarded when physical copies are consumed; it is never pooled or cloned.
	return metadata.valid && metadata.present && metadata.fields.size() == 1 && !item->IsStackable();
}

bool PlainForgeItem(const EQ::ItemInstance *item)
{
	if (!item || !item->IsClassCommon() || !NightcapHunt::NextTier(item->GetID()) ||
		item->IsStackable() || item->IsEvolving() || item->GetEvolveUniqueID() || item->IsScaling() || item->GetCharges() != 1 ||
		(item->GetColor() && item->GetColor() != item->GetItem()->Color) || !PlainUpgradeMetadata(item) || item->GetOrnamentationIcon() ||
		item->GetOrnamentationIDFile() || item->GetOrnamentHeroModel()) { return false; }
	for (uint8 i = 0; i < EQ::invaug::SOCKET_COUNT; ++i) { if (item->GetAugmentItemID(i)) { return false; } }
	return true;
}

static uint32 UpgradeTarget(uint32 id)
{
	const auto next = NightcapUpgrade::LegacyTarget(id);
	const auto source = database.GetItem(id);
	const auto target = database.GetItem(next ? next : NightcapUpgrade::ZoneTarget(id));
	if (!source || !target) { return 0; }
	if (next && !NightcapUpgrade::NamesMatch(source->Name, target->Name, id)) { return 0; }
	return target->ID;
}

static bool PlainUpgradeItem(const EQ::ItemInstance *item)
{
	if (!item || !item->IsClassCommon() ||
		item->IsEvolving() || item->GetEvolveUniqueID() || item->IsScaling() ||
		// ItemInstance starts with the definition's color; only an override is dye.
		(item->GetColor() && item->GetColor() != item->GetItem()->Color) ||
		!PlainUpgradeMetadata(item) || item->GetOrnamentationIcon() ||
		item->GetOrnamentationIDFile() || item->GetOrnamentHeroModel()) { return false; }
	for (uint8 i = 0; i < EQ::invaug::SOCKET_COUNT; ++i) { if (item->GetAugmentItemID(i)) { return false; } }
	for (uint8 i = 0; i < EQ::invbag::SLOT_COUNT; ++i) { if (item->GetItem(i)) { return false; } }
	return true;
}

TransferResult ConsumeTrainingCopy(Client *c)
{
	if (!c || !c->Connected() || !c->ClientDataLoaded()) { return TransferResult::Declined; }
	if (c->IsDead() || c->IsUnconscious() || c->IsCasting() || c->IsZoning() || c->IsAIControlled() ||
		(c->trade && c->trade->With()) || c->GetTradeskillObject() || c->IsLooting() || c->GetMerchantSessionEntityID() ||
		!c->HasValidEarnedAAState()) {
		c->Message(Chat::Red, "You cannot consume an item right now.");
		return TransferResult::Declined;
	}
	const auto donor = c->GetInv().GetItem(EQ::invslot::slotCursor);
	const auto target = c->GetInv().GetItem(EQ::invslot::slotPowerSource);
	using namespace NightcapItemXP;
	if ((target && NightcapRaidAug::IsReward(target->GetID())) || (donor && NightcapRaidAug::IsReward(donor->GetID()))) {
		c->Message(Chat::Red, "Raid trophies train with combat or Item Attunement. You cannot consume a trophy.");
		return TransferResult::Declined;
	}
	if (!CanTrainItem(c, target) || Tier(target->GetID()) == 3 || !CanTrainItem(c, donor) || !PlainUpgradeItem(donor) ||
		FeedFamily(donor->GetID(), static_cast<uint8_t>(Tier(donor->GetID()))) !=
		FeedFamily(target->GetID(), static_cast<uint8_t>(Tier(target->GetID())))) {
		c->Message(Chat::Red, "Hold an unmodified copy of your Power Source training item on your cursor. Any quality of the same item works.");
		return TransferResult::Declined;
	}
	const auto result = ApplyItemExperience(c, 0, 0, donor);
	if (result == TransferResult::Delivered) { c->Message(Chat::Green, "Your Power Source item absorbed the copy."); }
	if (result == TransferResult::Declined) { c->Message(Chat::Red, "Your Power Source item could not absorb that copy."); }
	return result;
}

static TransferResult ForgeItemsImpl(Client *c, const std::vector<ForgeInput> &inputs, const std::string &request_id, int16 container_slot)
{
	const bool upgrade = container_slot != EQ::invslot::SLOT_INVALID;
	if (!c || !c->Connected() || !c->ClientDataLoaded() || inputs.empty() || !ValidDropID(request_id)) { return TransferResult::Declined; }
	auto allowed = ForgeSlots(c);
	if (upgrade) {
		allowed.clear();
		for (uint8 i = 0; i < NightcapUpgrade::ContainerSlots; ++i) { allowed.push_back(EQ::InventoryProfile::CalcSlotId(container_slot, i)); }
	}
	std::set<int16> distinct;
	uint32 input_id = 0;
	unsigned quantity = 0;
	bool bound = false;
	for (const auto &[slot, serial] : inputs) {
		const auto item = c->GetInv().GetItem(slot);
		if (std::find(allowed.begin(), allowed.end(), slot) == allowed.end() || !distinct.insert(slot).second ||
			!(upgrade ? PlainUpgradeItem(item) : PlainForgeItem(item)) || uint32(item->GetSerialNumber()) != serial || (input_id && item->GetID() != input_id)) { return TransferResult::Declined; }
		input_id = item->GetID(); bound = bound || item->IsAttuned();
		if (upgrade && item->IsStackable() && item->GetCharges() <= 0) { return TransferResult::Declined; }
		quantity += upgrade && item->IsStackable() ? item->GetCharges() : 1;
	}
	if (quantity != (upgrade ? NightcapUpgrade::BoxCopies(input_id) : NightcapUpgrade::ZoneCopies(input_id))) { return TransferResult::Declined; }
	const uint32 target_id = upgrade ? UpgradeTarget(input_id) : NightcapHunt::NextTier(input_id);
	if (!target_id) { return TransferResult::Declined; }
	const auto definition = upgrade ? database.GetItem(target_id) : nullptr;
	std::unique_ptr<EQ::ItemInstance> output(database.CreateItem(target_id, definition && definition->MaxCharges ? definition->MaxCharges : 1));
	if (!output || c->CheckLoreConflict(output->GetItem())) { return TransferResult::Declined; }
	if (output->IsStackable()) { output->SetCharges(1); }
	output->SetAttuned(bound);
	int16 destination = inputs.front().first;

	if (destination > EQ::invslot::GENERAL_END) {
		const auto bag = c->GetInv().GetItem(EQ::InventoryProfile::CalcSlotId(destination));
		if (!bag || !EQ::InventoryProfile::CanItemFitInContainer(output->GetItem(), bag->GetItem())) { return TransferResult::Declined; }
	}
	if (!TransactionTablesReady()) { return TransferResult::Declined; }
	const std::string state_table = upgrade ? "nightcap_item_upgrade_state" : "nightcap_zone_hunt_state";
	const std::string receipts = upgrade ? "nightcap_item_upgrades" : "nightcap_zone_hunt_forges";
	auto tables = database.QueryDatabase("SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() "
		"AND TABLE_NAME IN ('" + state_table + "','" + receipts + "') AND ENGINE='InnoDB'", false);
	auto triggers = database.QueryDatabase("SELECT COUNT(*) FROM information_schema.TRIGGERS WHERE TRIGGER_SCHEMA=DATABASE() "
		"AND EVENT_OBJECT_TABLE IN ('" + state_table + "','" + receipts + "')", false);
	if (!tables.Success() || tables.RowCount()!=1 || !tables.begin()[0] || atoi(tables.begin()[0])!=2 ||
		!triggers.Success() || triggers.RowCount()!=1 || !triggers.begin()[0] || atoi(triggers.begin()[0])!=0) { return TransferResult::Declined; }
	auto uncertain = [&]() {
		c->QuarantineItemTransfer("The forge result could not be confirmed. Reconnect to reload your inventory.");
		return TransferResult::Uncertain;
	};
	auto active = database.QueryDatabase(std::string("SELECT @@in_transaction"), false);
	if (!active.Success() || active.RowCount()!=1 || !active.begin()[0] || atoi(active.begin()[0]) ||
		!database.QueryDatabase(std::string("START TRANSACTION"), false).Success()) { return uncertain(); }
	RollbackGuard transaction;
	auto reject = [&]() {
		const bool confirmed = database.QueryDatabase(std::string("ROLLBACK"), false).Success();
		transaction.Release();
		return confirmed ? TransferResult::Declined : uncertain();
	};
	auto state = database.QueryDatabase(fmt::format("SELECT revision FROM {} WHERE id=1 AND enabled=1 AND revision={} FOR UPDATE", state_table, upgrade ? NightcapUpgrade::Revision : NightcapHunt::Revision), false);
	if (!state.Success() || state.RowCount()!=1) { return reject(); }
	if (upgrade && NightcapUpgrade::ZoneTarget(input_id)) {
		auto hunt = database.QueryDatabase(fmt::format("SELECT revision FROM nightcap_zone_hunt_state WHERE id=1 AND enabled=1 AND revision={} FOR UPDATE", NightcapHunt::Revision), false);
		if (!hunt.Success() || hunt.RowCount()!=1) { return reject(); }
	}
	auto receipt = database.QueryDatabase(fmt::format("SELECT request_id FROM {} WHERE request_id='{}' FOR UPDATE", receipts, request_id), false);
	if (!receipt.Success() || receipt.RowCount()) { return reject(); }
	std::map<int16, InventoryRow> saved;
	auto rows = database.QueryDatabase(fmt::format("SELECT {} FROM inventory WHERE character_id={} FOR UPDATE", InventoryRepository::ColumnsRaw(), c->CharacterID()), false);
	if (!rows.Success()) { return reject(); }
	for (auto row : rows) { auto r = ReadRow(row); if (!saved.emplace(r.slot_id,r).second) { return reject(); } }
	if (upgrade) {
		for (uint8 i = 0; i < EQ::invbag::SLOT_COUNT; ++i) {
			const int16 slot = EQ::InventoryProfile::CalcSlotId(container_slot,i);
			const auto item = c->GetInv().GetItem(slot);
			if (item ? (!saved.count(slot) || !SameItem(saved.at(slot),FromItem(c->CharacterID(),slot,*item))) : saved.count(slot)) { return reject(); }
		}
	}

	std::string before;
	for (const auto &[slot, serial] : inputs) {
		const auto item = c->GetInv().GetItem(slot);
		if (!saved.count(slot) || !SameItem(saved.at(slot), FromItem(c->CharacterID(), slot, *item))) { return reject(); }
		if (slot > EQ::invslot::GENERAL_END) {
			const int16 parent = EQ::InventoryProfile::CalcSlotId(slot);
			const auto bag = c->GetInv().GetItem(parent);
			if (!bag || !saved.count(parent) || !SameItem(saved.at(parent),FromItem(c->CharacterID(),parent,*bag))) { return reject(); }
		}
		before += Strings::Implode("|", Values(saved.at(slot))) + "\n";
	}
	// Every source was validated before the first write. Persisted GUIDs are
	// CAS preimages; runtime serials were checked only against the single-use quote.
	for (const auto &[slot, serial] : inputs) {
		const auto values = Values(saved.at(slot)); const auto columns = InventoryRepository::Columns();
		std::vector<std::string> predicates;
		for (size_t i=0; i<columns.size(); ++i) {
			predicates.push_back((i==12 ? "BINARY COALESCE(custom_data,'')" : "`"+columns[i]+"`")+"="+values[i]);
		}
		auto removed = database.QueryDatabase("DELETE FROM inventory WHERE "+Strings::Implode(" AND ",predicates), false);
		if (!removed.Success() || removed.RowsAffected()!=1) { return reject(); }
	}
	const auto next = Values(FromItem(c->CharacterID(),destination,*output));
	auto added = database.QueryDatabase("INSERT INTO inventory ("+InventoryRepository::ColumnsRaw()+") VALUES ("+Strings::Implode(",",next)+")", false);
	if (!added.Success() || added.RowsAffected()!=1) { return reject(); }
	auto audit = database.QueryDatabase(fmt::format("INSERT INTO {}(request_id,character_id,input_id,output_id,inventory_before,inventory_after) "
		"VALUES ('{}',{},{},{},X'{}',X'{}')", receipts,request_id,c->CharacterID(),input_id,output->GetID(),Hex(before),Hex(Strings::Implode("|",next))), false);
	if (!audit.Success() || audit.RowsAffected()!=1) { return reject(); }
	if (!database.QueryDatabase(std::string("COMMIT"), false).Success()) {
		database.QueryDatabase(std::string("ROLLBACK"), false); transaction.Release(); return uncertain();
	}
	transaction.Release();
	for (const auto &[slot, serial] : inputs) { c->DeleteItemInInventory(slot,0,true,false); }
	if (c->GetInv().PutItem(destination,*output)!=destination) { return uncertain(); }
	c->SendItemPacket(destination,c->GetInv().GetItem(destination),ItemPacketTrade);
	c->CalcBonuses();
	return TransferResult::Delivered;
}

TransferResult ForgeItems(Client *c, const std::vector<ForgeInput> &inputs, const std::string &request_id)
{
	try { return ForgeItemsImpl(c, inputs, request_id, EQ::invslot::SLOT_INVALID); }
	catch (...) {
		if (c) { c->QuarantineItemTransfer("The forge was interrupted. Reconnect to reload your inventory."); }
		return TransferResult::Uncertain;
	}
}

TransferResult CombineUpgrade(Client *c, int16_t container_slot, const std::string &request_id)
{
	try {
		if (!c || !c->Connected() || !c->ClientDataLoaded() || c->IsDead() || c->IsEngaged() ||
			c->AutoAttackEnabled() || c->IsCasting() || c->IsStunned() || c->IsMezzed() ||
			c->IsFeared() || c->IsAIControlled() || (c->trade && c->trade->With()) ||
			c->IsLooting() || c->GetMerchantSessionEntityID() || c->GetTradeskillObject() ||
			container_slot < EQ::invslot::GENERAL_BEGIN || container_slot > EQ::invslot::GENERAL_END ||
			!(c->GetInv().GetLookup()->PossessionsBitmask & (uint64{1} << container_slot))) { return TransferResult::Declined; }
		const auto box = c->GetInv().GetItem(container_slot);
		if (!box || !box->IsClassBag() || box->GetID() != NightcapUpgrade::ContainerID ||
			box->GetItem()->BagSlots != NightcapUpgrade::ContainerSlots || box->GetItem()->BagType != 13) { return TransferResult::Declined; }
		std::vector<ForgeInput> inputs;
		for (uint8 i = 0; i < EQ::invbag::SLOT_COUNT; ++i) {
			const int16 slot = EQ::InventoryProfile::CalcSlotId(container_slot, i);
			const auto item = c->GetInv().GetItem(slot);
			if (!item) { continue; }
			if (i >= NightcapUpgrade::ContainerSlots) { return TransferResult::Declined; }
			inputs.emplace_back(slot, item->GetSerialNumber());
		}
		return ForgeItemsImpl(c, inputs, request_id, container_slot);
	}
	catch (...) {
		if (c) { c->QuarantineItemTransfer("The combine was interrupted. Reconnect to reload your inventory."); }
		return TransferResult::Uncertain;
	}
}
}

void command_itemxp(Client *c, const Seperator *)
{
	using namespace NightcapItemXP;
	const auto item = c->GetInv().GetItem(EQ::invslot::slotPowerSource);
	if (!item || !Candidate(item->GetItem())) {
		c->Message(Chat::Yellow, "Place eligible equipment, a Hunt augment or a raid trophy in your Power Source slot to train it through combat.");
		return;
	}
	const auto tier = static_cast<uint8_t>(Tier(item->GetID()));
	const auto metadata = ReadMetadata(item->GetCustomDataString(), item->GetID(), tier);
	if (!metadata.valid) {
		c->Message(Chat::Red, "This item's saved training progress needs review. No progress has been changed.");
		return;
	}
	if (tier == 3) { c->Message(Chat::Green, "%s is already at its highest quality.", item->GetItem()->Name); return; }
	c->Message(Chat::Yellow, "%s: %.2f / %.2f item experience (%.1f%%) toward the next quality.", item->GetItem()->Name,
		static_cast<double>(metadata.progress) / Unit, static_cast<double>(Cost(tier)) / Unit,
		static_cast<double>(metadata.progress) * 100 / Cost(tier));
	if (!NightcapLoot::CanTrainItem(c, item)) {
		c->Message(Chat::Yellow, "Training is currently unavailable. The feature must be enabled, the full item family must exist, and you must meet its required and recommended level.");
	}
	if (NightcapRaidAug::IsReward(item->GetID())) {
		c->Message(Chat::Yellow, "A training trophy grants no benefits. Finish a quality before socketing it. Only completed qualities survive socketing and relogging.");
		return;
	}
	c->Message(Chat::Yellow, "Training grants no item stats or effects and consumes no character or AA experience. Removing the item preserves progress; combining copies discards their partial progress.");
}
