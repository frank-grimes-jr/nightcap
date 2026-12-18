#pragma once

#include <array>
#include <charconv>
#include <cstdint>
#include <string>
#include <string_view>
#include <vector>

namespace NightcapRelics {
constexpr unsigned PageSize = 6;
enum View : unsigned { All, Stars, Travel, Battle, Escape, Utility, Journal, Hunts };
enum Action : unsigned { Browse, Star, PinTravel, PinBattle, PinEscape, PinUtility,
	Unstar, UnpinTravel, UnpinBattle, UnpinEscape, UnpinUtility, Activate };
constexpr const char *Views[] = {"All","Favorites","Travel","Battle","Escape","Utility","Journal","Hunts"};
constexpr unsigned Awards[] = {3,6,10,15,20,30};
constexpr const char *Ranks[] = {"Apprentice","Trinket Hunter","Collector","Curator","Antiquarian","Relic Keeper","Master of Curiosities"};
inline unsigned Rank(unsigned total)
{
	unsigned n=0;
	for (auto need : Awards) { n += total >= need; }
	return n;
}

inline bool Number(std::string_view s, uint32_t &n)
{
	if (s.empty() || s.size() > 10) { return false; }
	auto result = std::from_chars(s.data(), s.data()+s.size(), n);
	return result.ec == std::errc{} && result.ptr == s.data()+s.size();
}

struct Request {
	uint32_t token=0, view=0, page=0, action=0, index=0, item=0, serial=0;
	bool Valid() const
	{
		if (!token || view > Hunts || page > 175000 || action > Activate) { return false; }
		if (!action) { return !index && !item && !serial; }
		return view < Journal && index >= 1 && index <= 40 && item && item <= 1048575;
	}
	std::string Command() const
	{
		std::string out = "#clickies";
		for (auto v : {token, view, page, action, index, item, serial}) { out += " " + std::to_string(v); }
		return out;
	}
};

inline std::string Field(std::string text)
{
	for (char &ch : text) {
		if (ch < 32 || ch > 126 || ch == '|') { ch = ' '; }
	}
	return text.substr(0,95);
}

struct Row {
	uint32_t index=0, item=0, serial=0, icon=0, flags=0, cooldown=0;
	std::string name, detail, charges, state;
	std::string Encode() const
	{
		std::string data;
		for (auto v : {index,item,serial,icon,flags,cooldown}) { data += std::to_string(v) + "|"; }
		return data + Field(name) + "|" + Field(detail) + "|" + Field(charges) + "|" + Field(state);
	}
};

// A page replaces the old page atomically. Never send actions based on partial
// data, another spawn, a prior request, or a row retained through zoning.
struct Page {
	uint32_t page=0, pages=0, count=0, occupied=0, found=0;
	std::vector<Row> rows;
	bool begun=false, complete=false;
	bool Accept(const std::string &frame, uint32_t token, uint32_t spawn, const std::string &owner, unsigned view)
	{
		if (!token || !spawn || owner.empty() || frame.size()>500 || complete ||
			frame.compare(0,6,"[NCR1]")!=0) { return false; }
		std::vector<std::string> f;
		for (size_t i=6; i<=frame.size();) {
			auto pos=frame.find('|',i);
			f.push_back(frame.substr(i,pos-i));
			if (pos==std::string::npos) { break; }
			i=pos+1;
		}
		uint32_t a=0,b=0;
		if (f.size()<4 || !Number(f[0],a) || a!=token || !Number(f[1],b) || b!=spawn || f[2]!=owner) { return false; }
		if (f[3]=="B" && !begun && f.size()==9) {
			return begun=Number(f[4],page) && Number(f[5],pages) && page<pages && pages<=175001 &&
				Number(f[6],count) && count<=1048575 && Number(f[7],occupied) && occupied<=40 &&
				Number(f[8],found) && found<=6;
		}
		if (!begun) { return false; }
		if (f[3]=="E" && f.size()==5) {
			return complete=Number(f[4],a) && a==rows.size();
		}
		if (f[3]!="R" || f.size()!=14 || rows.size()>=PageSize) { return false; }
		Row row;
		if (!Number(f[4],row.index) || row.index>40 || !Number(f[5],row.item) || row.item>1048575 ||
			!Number(f[6],row.serial) || !Number(f[7],row.icon) || !Number(f[8],row.flags) || row.flags>31 ||
			!Number(f[9],row.cooldown) || (view<Journal && (!row.item || !row.index)) ||
			f[10].empty() || f[10].size()>95 || f[11].size()>95 || f[12].size()>12 || f[13].size()>24) { return false; }
		row.name=f[10]; row.detail=f[11]; row.charges=f[12]; row.state=f[13];
		rows.push_back(row);
		return true;
	}
};
}
