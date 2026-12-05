#pragma once
#include "bazaar_escrow.h"

namespace NightcapItemXP {
// Snapshot format is the existing complete native inventory row. GUIDs are
// regenerated at login, so compare every persisted instance field except GUID;
// leave the saved GUID and other instance fields untouched. The caller may
// change default color with the tier while retaining explicit player dye.
inline std::string UpdateSQL(NightcapBazaar::Row before, NightcapBazaar::Row after, bool inherit_binding = false)
{
	using namespace NightcapBazaar;
	if (before.size() != Columns().size() || after.size() != before.size()) { return {}; }
	// Loot packet helpers emit lowercase hex; Bazaar's row validator uses
	// uppercase. Normalize hex spelling only, never the underlying metadata.
	for (auto *row : {&before, &after}) {
		for (auto &digit : (*row)[12]) { if (digit >= 'a' && digit <= 'f') { digit -= 'a' - 'A'; } }
	}
	try {
		const auto character = Number(before[0]);
		if (!character || character > UINT32_MAX || !ValidItem(before, static_cast<uint32_t>(character)) ||
			!ValidItem(after, static_cast<uint32_t>(character))) { return {}; }
		for (size_t i = 0; i < before.size(); ++i) {
			if (i == 11 && inherit_binding && before[i] == "0" && after[i] == "1") { continue; }
			if (i != 2 && i != 4 && i != 12 && before[i] != after[i]) { return {}; }
		}
		if (before[2] == after[2] && before[12] == after[12]) { return {}; }
		std::string sql = "UPDATE inventory SET item_id=" + after[2] + ",color=" + after[4] + ",custom_data=X'" + after[12] + "'";
		if (before[11] != after[11]) { sql += ",instnodrop=1"; }
		sql += " WHERE ";
		for (size_t i = 0; i < before.size() - 1; ++i) {
			if (i) { sql += " AND "; }
			sql += i == 12 ? "BINARY COALESCE(custom_data,'')=X'" + before[i] + "'"
				: '`' + Columns()[i] + "`=" + before[i];
		}
		return sql;
	} catch (...) { return {}; }
}

// Both rows change in a single autocommit InnoDB statement. The connected
// session owns its wallet and pending XP, as in canonical AA purchases. Guard
// durable expenditure plus the complete item to prevent stale/replayed debits.
inline std::string PaidUpdateSQL(NightcapBazaar::Row before, NightcapBazaar::Row after,
	uint32_t wallet, uint32_t spent, uint32_t expended, uint32_t partial_aa, uint32_t character_xp)
{
	if (!wallet || wallet > UINT32_MAX - spent || wallet > UINT32_MAX - expended ||
		before.size() != NightcapBazaar::Columns().size() || before[1] != "21") { return {}; }
	const auto original = UpdateSQL(before, after);
	if (original.empty()) { return {}; }
	const auto where = original.find(" WHERE ");
	std::string predicate = original.substr(where + 7);
	// Qualify inventory columns because character_data can share column names.
	for (const auto &column : NightcapBazaar::Columns()) {
		const auto key = '`' + column + '`';
		size_t position = 0;
		while ((position = predicate.find(key, position)) != std::string::npos) {
			predicate.insert(position, "inventory."); position += key.size() + 10;
		}
	}
	const auto custom = predicate.find("COALESCE(custom_data,");
	if (custom == std::string::npos) { return {}; }
	predicate.insert(custom + 9, "inventory.");
	return "UPDATE inventory JOIN character_data ON character_data.id=inventory.character_id SET "
		"inventory.item_id=" + after[2] + ",inventory.color=" + after[4] +
		",inventory.custom_data=X'" + after[12] +
		"',character_data.aa_points=" + std::to_string(0) +
		",character_data.aa_points_spent=" + std::to_string(spent + wallet) +
		",character_data.e_expended_aa_spent=" + std::to_string(expended + wallet) +
		",character_data.aa_exp=" + std::to_string(partial_aa) +
		",character_data.exp=" + std::to_string(character_xp) +
		" WHERE " + predicate + " AND character_data.aa_points_spent=" + std::to_string(spent) +
		" AND character_data.e_expended_aa_spent=" + std::to_string(expended);
}
}
