#pragma once

#include <cstdint>
#include <string>
#include <vector>

namespace NightcapBagSort {
struct Move {
	int from;
	int to;
	uint32_t item;
	uint32_t guid;
	int charges;
};

struct Updates { std::string stage, place; };

// All interpolated fields are integers. A unique (character_id, slot_id) key
// guards both scratch and destination collisions, including unexpected items.
inline Updates BuildUpdates(uint32_t character, const std::vector<Move> &moves)
{
	constexpr int scratch_offset = 10000;
	const auto owner = " WHERE character_id=" + std::to_string(character);
	std::string expected, destinations, staged;
	for (const auto &move : moves) {
		const auto scratch = std::to_string(move.from + scratch_offset);
		if (!expected.empty()) { expected += ","; staged += ","; }
		expected += "(" + std::to_string(move.from) + "," + std::to_string(move.item) + "," +
			std::to_string(move.guid) + "," + std::to_string(move.charges) + ")";
		staged += scratch;
		destinations += " WHEN " + scratch + " THEN " + std::to_string(move.to);
	}
	return {
		"UPDATE inventory SET slot_id=slot_id+" + std::to_string(scratch_offset) + owner +
			" AND (slot_id,item_id,guid,charges) IN (" + expected + ")",
		"UPDATE inventory SET slot_id=CASE slot_id" + destinations + " END" + owner +
			" AND slot_id IN (" + staged + ")"
	};
}

// One MariaDB request owns the shared zone connection from START through COMMIT.
// There are no intermediate result sets or opportunities for an unrelated save
// to join this transaction. A lost acknowledgement must never be retried.
inline std::string Transaction(uint32_t character, const std::vector<Move> &moves)
{
	const auto sql = BuildUpdates(character, moves);
	const auto check = " IF ROW_COUNT()<>" + std::to_string(moves.size()) +
		" THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Bag inventory changed'; END IF; ";
	return "BEGIN NOT ATOMIC IF @@in_transaction<>0 OR NOT EXISTS (SELECT 1 FROM information_schema.TABLES "
		"WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='inventory' AND ENGINE='InnoDB') THEN "
		"SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Bag storage unavailable'; END IF; "
		"BEGIN DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END; "
		"START TRANSACTION; " + sql.stage + ";" + check + sql.place + ";" + check + "COMMIT; END; END";
}

}
