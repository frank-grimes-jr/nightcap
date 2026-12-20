#pragma once
#include <cstdint>

namespace NightcapRaidAug {
constexpr uint32_t First = 963200;
constexpr uint32_t Aegis = First + 13;
constexpr uint32_t Heart = First + 14;
constexpr uint32_t Prism = First + 15;
constexpr int Chest = 17, SocketType = 22, Level = 50;
constexpr uint32_t KunarkFirst = 963220, KunarkLast = 963228;
// Preserve existing IDs and the holes between the two catalogs at every quality.
constexpr uint32_t TierStep = 32, Last = KunarkLast + 3 * TierStep;
constexpr uint32_t Original(uint32_t id)
{
	if (id < First || id > Last) { return 0; }
	const auto base = First + (id - First) % TierStep;
	return base <= Prism || (base >= KunarkFirst && base <= KunarkLast) ? base : 0;
}
constexpr bool IsReward(uint32_t id) { return Original(id) != 0; }
constexpr int Tier(uint32_t id) { return IsReward(id) ? int((id - First) / TierStep) : -1; }
constexpr bool IsHost(uint32_t slots) { return slots == (1u << Chest); }

// A host which also fits another equipment position would give a second active slot.
template<class Item>
bool CanInsert(const Item &host, int socket, bool replacing)
{
	if (socket < 0 || socket >= 6 || !IsHost(host.GetItem()->Slots) ||
		host.GetItem()->AugSlotType[socket] != SocketType) { return false; }
	for (int i = 0; i < 6; ++i) {
		if (IsReward(host.GetAugmentItemID(i)) && !(replacing && i == socket)) { return false; }
	}
	return true;
}
}
