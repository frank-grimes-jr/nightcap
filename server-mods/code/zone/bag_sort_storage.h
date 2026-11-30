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
}
