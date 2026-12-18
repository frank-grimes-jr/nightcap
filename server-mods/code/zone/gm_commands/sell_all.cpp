#include "zone/satchel_sale_storage.h"
#include "common/zone_hunt_catalog.h"
#include "zone/entity.h"
#include "zone/client.h"
#include "common/rulesys.h"
#include "common/item_trade_policy.h"
#include "common/spdat.h"
#include <unordered_set>

static_assert(NightcapSale::Slots <= EQ::invbag::SLOT_COUNT, "Sale Satchel exceeds the RoF2 slot range");

// One pass per review, even for 200 different items. Rebuild on confirmation
// so spell reloads cannot silently remove or add protections.
static std::unordered_set<uint32> SaleReagents()
{
	std::unordered_set<uint32> protected_ids;
	if (!spells || SPDAT_RECORDS <= 0) { return protected_ids; }
	for (int id = 0; id < SPDAT_RECORDS; ++id) {
		for (int i = 0; i < 4; ++i) {
			const auto component = spells[id].component[i];
			const auto focus = spells[id].no_expend_reagent[i];
			if (component > 0) { protected_ids.insert(component); }
			if (focus > 4) { protected_ids.insert(focus); }
		}
	}
	return protected_ids;
}

// A quote never mutates inventory. Rebuild the exact same plan on acceptance.
static uint64 SellAllSlot(const EQ::ItemInstance &inst, uint32 &quantity, const std::unordered_set<uint32> &supplies)
{
	const auto *item = inst.GetItem();
	if (!item || item->IsClassBag() || !item->NoDrop || (!item->NoRent && !item->FixedSellPrice) ||
		!item->Price || !spells || SPDAT_RECORDS <= 0 || supplies.count(item->ID) ||
		item->ItemType == EQ::item::ItemTypeFood || item->ItemType == EQ::item::ItemTypeDrink ||
		NightcapHunt::IsReward(item->ID) ||
		inst.IsEvolving() || inst.GetEvolveUniqueID()) {
		return 0;
	}

	quantity = EQ::ItemTradePolicy::SaleUnits(inst.IsStackable(), inst.IsCharged(),
		inst.GetCharges(), inst.IsStackable() ? inst.GetCharges() : 1);
	if (!quantity) { return 0; }
	if (item->FixedSellPrice) { return EQ::ItemTradePolicy::FixedSalePrice(*item, quantity); }
	const double price = double(item->Price) * quantity * RuleR(Merchant, BuyCostMod);
	return price > 0 && price <= 4000000000.0 ? uint64(price + 0.5) : 0;
}

// Use the complete saved instance, including augments and custom data. Only
// numbers and hex enter SQL. The same key detects equal-price substitutions.
static std::string SatchelInstance(int16 slot, const EQ::ItemInstance &item)
{
	std::string hex;
	constexpr char digits[] = "0123456789ABCDEF";
	for (unsigned char ch : item.GetCustomDataString()) {
		hex += digits[ch >> 4];
		hex += digits[ch & 15];
	}
	return fmt::format("slot_id={} AND item_id={} AND guid={} AND charges={} AND color={} "
		"AND augment_one={} AND augment_two={} AND augment_three={} AND augment_four={} "
		"AND augment_five={} AND augment_six={} AND instnodrop={} AND IFNULL(HEX(custom_data),'')='{}' "
		"AND ornament_icon={} AND ornament_idfile={} AND ornament_hero_model={}",
		slot, item.GetID(), uint32(item.GetSerialNumber()), item.GetCharges() < 0 ? 32767 : item.GetCharges(),
		item.GetColor(), item.GetAugmentItemID(0), item.GetAugmentItemID(1), item.GetAugmentItemID(2),
		item.GetAugmentItemID(3), item.GetAugmentItemID(4), item.GetAugmentItemID(5), int(item.IsAttuned()),
		hex, item.GetOrnamentationIcon(), item.GetOrnamentationIDFile(), item.GetOrnamentHeroModel());
}

void Client::ReviewSatchelSale(uint32 response)
{
	using namespace NightcapSale;
	if (response && (!m_satchel_review.accept || (response & ~1u) != m_satchel_review.accept)) { return; }
	auto previous = std::move(m_satchel_review);
	m_satchel_review = {}; // One shot, even on cancellation, timeout, changed items or failure.
	if (response && (response != previous.accept || Clock::now() >= previous.expires)) { return; }

	Review review;
	review.merchant = GetMerchantSessionEntityID();
	const auto *vendor = entity_list.GetMob(review.merchant);
	if (!review.merchant || !vendor || !vendor->IsNPC() || vendor->GetClass() != Class::Merchant ||
		DistanceSquared(GetPosition(), vendor->GetPosition()) > USE_NPC_RANGE2 ||
		!client_data_loaded || !m_pet_armor_transfer_valid || IsZoning() || IsDead() || IsLooting() ||
		IsTrader() || IsBuyer() || (trade && trade->With()) || !m_inv.CursorEmpty()) {
		Message(Chat::Yellow, "Open a merchant window with an empty cursor to review your Sale Satchel.");
		return;
	}

	int16 parent = -1;
	for (int16 i = EQ::invslot::GENERAL_BEGIN; i <= EQ::invslot::GENERAL_END; ++i) {
		if (!(m_inv.GetLookup()->PossessionsBitmask & (uint64{1} << i))) { continue; }
		const auto *bag = m_inv.GetItem(i);
		if (!bag || bag->GetID() != BagID) { continue; }
		if (parent != -1 || !bag->IsClassBag() || bag->GetItem()->BagSlots != Slots) {
			Message(Chat::Yellow, "Carry just one Sale Satchel in a general inventory slot. Nothing was sold.");
			return;
		}
		parent = i;
		review.bag = SatchelInstance(i, *bag);
	}
	if (parent == -1) {
		Message(Chat::Yellow, "Buy a Sale Satchel from Bartholomew Packwell in East Commonlands and put the loot you want to sell inside.");
		return;
	}
	const auto supplies = SaleReagents();
	uint64 total = 0;
	uint32 units = 0, stacks = 0, augmented = 0;
	for (uint8 i = 0; i < Slots; ++i) {
		const auto slot = EQ::InventoryProfile::CalcSlotId(parent, i);
		auto *inst = m_inv.GetItem(slot);
		if (!inst) { continue; }
		uint32 quantity = 0;
		const auto price = SellAllSlot(*inst, quantity, supplies);
		review.contents.push_back({slot, SatchelInstance(slot, *inst), quantity, price});
		if (!price) { continue; }
		total += price;
		units += quantity;
		++stacks;
		if (inst->IsAugmented()) { ++augmented; }
	}
	if (!total) {
		Message(Chat::White, "No eligible items in your Sale Satchel. Food, drink and spell reagents stay in the bag.");
		return;
	}
	const Coins wallet{m_pp.platinum, m_pp.gold, m_pp.silver, m_pp.copper};
	if (!wallet.CanCredit(total)) {
		Message(Chat::Yellow, "You cannot carry this payment. Nothing was sold.");
		return;
	}
	const auto payout = fmt::format("{} platinum, {} gold, {} silver, {} copper",
		total / 1000, total / 100 % 10, total / 10 % 10, total % 10);
	if (!response) {
		static uint32 sequence = zone->random.Int(0, 0x7fffff);
		review.accept = PopupBase | ((++sequence & 0x7fffff) << 1);
		review.expires = Clock::now() + std::chrono::seconds(30);
		auto text = fmt::format("Sell {} item{} from your Sale Satchel?<br><br>"
			"Slots to sell: {}<br>Slots kept: {}<br><br>You receive:<br>{}<br><br>"
			"Other bags and loose items stay with you.", units, units == 1 ? "" : "s",
			stacks, review.contents.size() - stacks, payout);
		if (augmented) {
			text += fmt::format("<br><br>Warning: {} socketed item(s). Their augments will be sold too.", augmented);
		}
		m_satchel_review = std::move(review);
		SendFullPopup("Confirm Sale Satchel", text.c_str(), m_satchel_review.accept,
			m_satchel_review.accept + 1, 1, 30, "Sell", "Cancel");
		return;
	}
	if (!previous.Matches(review) || Clock::now() >= previous.expires) {
		Message(Chat::Yellow, "The sale changed. Nothing was sold. Review your Sale Satchel again.");
		return;
	}
	try {
		const auto sql = Transaction(CharacterID(), review, wallet);
		if (sql.empty() || !database.QueryDatabase(sql, false).Success()) {
			QuarantineItemTransfer("Sale could not be verified. Reconnect to check your inventory and coins.");
			return;
		}
		// Already committed together. Do not save the wallet or individual rows again.
		m_pp.platinum += total / 1000;
		m_pp.gold += total / 100 % 10;
		m_pp.silver += total / 10 % 10;
		m_pp.copper += total % 10;
		for (const auto &line : review.contents) {
			if (!line.price) { continue; }
			DeleteItemInInventory(line.slot, 0, true, false);
			if (m_inv.GetItem(line.slot)) {
				QuarantineItemTransfer("Sale saved. Reconnect to reload your Sale Satchel.");
				return;
			}
		}
		SendMoneyUpdate();
		CalcBonuses();
		RecalcWeight();
		Message(Chat::White, "Sold %u item%s from your Sale Satchel for %s.", units, units == 1 ? "" : "s", payout.c_str());
	} catch (...) {
		QuarantineItemTransfer("Sale interrupted. Reconnect to check your inventory and coins.");
	}
}

void command_sell_all(Client *c, const Seperator *sep)
{
	if (sep->argnum) { c->Message(Chat::White, "Usage: #sellall"); return; }
	c->ReviewSatchelSale();
}
