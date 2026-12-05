#pragma once
#include "item_xp_eligibility.h"
#include "item_xp_inventory.h"
#include "item_xp_policy.h"

namespace NightcapItemXP {
inline uint32_t FeedFamily(uint32_t id, uint8_t tier)
{
	return id - tier * (NightcapHunt::IsReward(id) ? 1u : 200000u);
}

// The existing box exchanges 3/4/4 complete copies for the next quality.
// Translate training progress into base-copy equivalents before adding a donor
// so lower and higher qualities retain the same value in either upgrade path.
inline Progress FeedProgress(uint8_t tier, uint64_t progress, uint8_t donor)
{
	if (tier >= 3 || donor > 3 || progress >= Cost(tier)) { return {}; }
	constexpr uint64_t copies[] = {1, 3, 12, 48};
	const uint64_t difference = copies[tier + 1] - copies[tier];
	// All three training costs divide MaxProgress. Quantize only on the way
	// back to saved XP, rounding sub-micro progress up so repeated feeds carry.
	const uint64_t previous_scale = difference * (MaxProgress / Cost(tier));
	uint64_t training_credit = progress * previous_scale;
	// Repeated whole copies must land on the exact recipe boundary. Remove
	// the previous conversion's sub-micro rounding at a whole copy only.
	const auto fraction = training_credit % MaxProgress;
	if (fraction < previous_scale) { training_credit -= fraction; }
	uint64_t credit = (copies[tier] + copies[donor]) * MaxProgress + training_credit;
	while (tier < 3 && credit >= copies[tier + 1] * MaxProgress) { ++tier; }
	if (tier == 3) { return {true, 3, 0}; }
	credit -= copies[tier] * MaxProgress;
	const uint64_t scale = (copies[tier + 1] - copies[tier]) * (MaxProgress / Cost(tier));
	return {true, tier, std::min(Cost(tier) - 1, (credit + scale - 1) / scale)};
}

// Send one anonymous MariaDB compound statement; network failure cannot replay
// or reconnect between the sacrifice and the XP update. The inventory PK range
// locks cover the visible cursor and every saved limbo slot in native order.
inline std::string FeedSQL(const NightcapBazaar::Row &before, const NightcapBazaar::Row &after,
	NightcapBazaar::Rows queue, NightcapBazaar::Slots slots)
{
	using namespace NightcapBazaar;
	if (before.size() != Columns().size() || before[1] != "21" || slots.end < slots.begin ||
		queue.empty() || queue.size() > slots.end - slots.begin + 1) { return {}; }
	const auto update = UpdateSQL(before, after, true);
	if (update.empty()) { return {}; }
	std::string matches;
	const auto character = static_cast<uint32_t>(Number(before[0]));
	for (size_t i = 0; i < queue.size(); ++i) {
		auto &row = queue[i];
		if (row.size() != Columns().size()) { return {}; }
		for (auto &digit : row[12]) { if (digit >= 'a' && digit <= 'f') { digit -= 'a' - 'A'; } }
		const uint32_t expected_slot = i ? slots.begin + static_cast<uint32_t>(i) : slots.cursor;
		if (!ValidItem(row, character) || Number(row[1]) != expected_slot) { return {}; }
		if (i) { matches += " OR "; }
		matches += "(";
		// Scope character_id in the outer predicate. Runtime GUIDs change upon
		// login. The locked queued rows retain their exact saved GUIDs on shift.
		for (size_t col = 1; col < row.size() - 1; ++col) {
			if (col != 1) { matches += " AND "; }
			matches += col == 12 ? "BINARY COALESCE(custom_data,'')=X'" + row[col] + "'"
				: "`" + Columns()[col] + "`=" + row[col];
		}
		matches += ")";
	}
	const std::string count = std::to_string(queue.size());
	const std::string changed = " SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Consume Item inventory changed'; END IF; ";
	const std::string owner = "character_id=" + before[0];
	std::string sql = "BEGIN NOT ATOMIC IF @@in_transaction<>0 OR @@autocommit<>1 THEN" + changed +
		"BEGIN DECLARE observed INT; DECLARE matched INT; "
		"DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END; "
		"SET TRANSACTION ISOLATION LEVEL REPEATABLE READ; START TRANSACTION; "
		"SELECT COUNT(*),COALESCE(SUM(" + matches + "),0) INTO observed,matched FROM inventory WHERE " +
		CursorWhere(character, slots) + " FOR UPDATE; IF observed<>" + count + " OR matched<>" + count + " THEN" + changed +
		update + "; IF ROW_COUNT()<>1 THEN" + changed +
		"DELETE FROM inventory WHERE " + owner + " AND slot_id=" + std::to_string(slots.cursor) +
		"; IF ROW_COUNT()<>1 THEN" + changed;
	if (queue.size() > 1) {
		const auto second = std::to_string(slots.begin + 1);
		sql += "UPDATE inventory SET slot_id=IF(slot_id=" + second + "," + std::to_string(slots.cursor) +
			",slot_id-1) WHERE " + owner + " AND slot_id BETWEEN " + second + " AND " +
			std::to_string(slots.end) + " ORDER BY slot_id ASC; IF ROW_COUNT()<>" +
			std::to_string(queue.size() - 1) + " THEN" + changed;
	}
	return sql + "COMMIT; END; END";
}
}
