#pragma once
#include <cctype>
#include <string>
#include <vector>

namespace NightcapTunnel {
inline std::string FirstName(const std::string &name)
{
	auto start = name.find_first_not_of("#! ");
	if (start == std::string::npos) { return {}; }
	auto end = name.find_first_of(" _0123456789", start);
	return name.substr(start, end == std::string::npos ? end : end - start);
}

inline std::string Auction(const std::vector<std::string> &items, bool buying, unsigned variant)
{
	if (items.empty()) { return {}; }
	const char *separators[] = {" // ", " -- ", ", "};
	const char *sellers[] = {"", "Making room in my pack! ", "Fresh from the road! ", "Before I head out, ", "At the tunnel, "};
	const char *buyers[] = {"", "Check your packs! ", "Paying in platinum! ", "Still looking, ", "Buying in the tunnel! "};
	const char *sale_end[] = {" - come hail me.", " - one of each left.", " - bring an empty cursor.", " - hail me for a look."};
	const char *buy_end[] = {" - hail me to sell.", " - one of each wanted.", " - hail me with it on your cursor.", " - plain gear only, please."};
	const auto opening = (variant / 3) % 5;
	std::string line = buying ? std::string(buyers[opening]) + "WTB " : std::string(sellers[opening]) + "WTS ";
	for (const auto &item : items) {
		if (&item != &items.front()) { line += separators[variant % 3]; }
		line += item;
	}
	line += (buying ? buy_end : sale_end)[(variant / 15) % 4];
	// Item links contain binary framing: omit an oversized message, never cut a link.
	return line.size() <= 400 ? line : std::string{};
}
}
