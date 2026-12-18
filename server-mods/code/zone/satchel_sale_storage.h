#pragma once

#include "zone/satchel_sale.h"
#include <cstdint>
#include <limits>

namespace NightcapSale {
struct Coins {
	int64_t platinum, gold, silver, copper;

	bool CanCredit(uint64_t amount) const
	{
		constexpr auto limit = std::numeric_limits<int32_t>::max();
		return platinum >= 0 && gold >= 0 && silver >= 0 && copper >= 0 &&
			amount / 1000 <= uint64_t(limit - platinum) && gold + int(amount / 100 % 10) <= limit &&
			silver + int(amount / 10 % 10) <= limit && copper + int(amount % 10) <= limit;
	}
};

// Execute as one non-retried MariaDB statement. The receipt is selected from
// exactly the inventory rows we remove. Any stale row or wallet rolls it back.
inline std::string Transaction(uint32_t character, const Review &review, const Coins &wallet)
{
	using std::to_string;
	std::string rows, prices;
	uint64_t total = 0;
	unsigned count = 0;
	for (const auto &line : review.contents) {
		if (!line.price) { continue; }
		if (!rows.empty()) { rows += " OR "; }
		rows += "(" + line.match + ")";
		prices += " WHEN " + to_string(line.slot) + " THEN " + to_string(line.price);
		total += line.price;
		++count;
	}
	if (!count || !wallet.CanCredit(total)) { return {}; }
	const auto id = to_string(character);
	const auto sold = " WHERE character_id=" + id + " AND (" + rows + ")";
	const auto check = " IF ROW_COUNT()<>" + to_string(count) +
		" THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Satchel contents changed'; END IF; ";
	return "BEGIN NOT ATOMIC IF @@in_transaction<>0 OR (SELECT COUNT(*) FROM information_schema.TABLES "
		"WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME IN ('inventory','character_currency','nightcap_satchel_sales') "
		"AND ENGINE='InnoDB')<>3 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Sale storage unavailable'; END IF; "
		"BEGIN DECLARE sale_id CHAR(36) DEFAULT UUID(); "
		"DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END; START TRANSACTION; "
		"IF (SELECT COUNT(*) FROM inventory WHERE character_id=" + id + " AND " + review.bag +
		" FOR UPDATE)<>1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Sale Satchel changed'; END IF; "
		"INSERT INTO nightcap_satchel_sales (sale_uuid,character_id,slot_id,item_id,charges,paid_copper,metadata) "
		"SELECT sale_id,character_id,slot_id,item_id,charges,CASE slot_id" + prices +
		" END,JSON_ARRAY(color,augment_one,augment_two,augment_three,augment_four,augment_five,augment_six,"
		"instnodrop,HEX(custom_data),ornament_icon,ornament_idfile,ornament_hero_model,guid) FROM inventory" +
		sold + ";" + check + "DELETE FROM inventory" + sold + ";" + check +
		"UPDATE character_currency SET platinum=platinum+" + to_string(total / 1000) +
		",gold=gold+" + to_string(total / 100 % 10) + ",silver=silver+" + to_string(total / 10 % 10) +
		",copper=copper+" + to_string(total % 10) + " WHERE id=" + id +
		" AND platinum=" + to_string(wallet.platinum) + " AND gold=" + to_string(wallet.gold) +
		" AND silver=" + to_string(wallet.silver) + " AND copper=" + to_string(wallet.copper) +
		"; IF ROW_COUNT()<>1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Sale wallet changed'; END IF; "
		"COMMIT; END; END";
}
}
