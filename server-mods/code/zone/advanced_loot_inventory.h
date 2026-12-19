#pragma once
#include "common/advanced_loot_policy.h"
#include <string>
#include <vector>
#include <utility>

class Client;
namespace EQ { class ItemInstance; }

namespace NightcapLoot {
enum class ClaimStatus { Available, Claimed, Unavailable };
enum class Destination { Inventory, Cursor, InventoryOrCursor, CorpseInventory };
std::string NewDropID();
// Called inside the AA ownership transaction. The inventory preimage must match
// even for reusable books, which stay in the character's inventory.
bool StudyLearningItem(Client *client, int16_t slot);
bool ValidDropID(const std::string &id);
ClaimStatus ReadClaim(const std::string &id);

// One durable receipt per physical source item, in the same transaction as all
// inventory destinations. No cursor overflow or auto-equip side effects.
TransferResult ReceiveItem(Client *client, const EQ::ItemInstance &item, const std::vector<std::string> &drop_ids, bool quiet = false,
	Destination destination = Destination::Inventory);
using ForgeInput = std::pair<int16_t, uint32_t>; // slot and current runtime serial
std::vector<int16_t> ForgeSlots(Client *client);
bool PlainForgeItem(const EQ::ItemInstance *item);
TransferResult ForgeItems(Client *client, const std::vector<ForgeInput> &inputs, const std::string &request_id);
// Uses the four slots in a carried reusable reforging box.
TransferResult CombineUpgrade(Client *client, int16_t container_slot, const std::string &request_id);
// A campaign refit preserves the complete instance and commits its operation
// receipt with the saved inventory replacement. Targets come from native policy.
TransferResult RefitLanternItem(Client *client, int16_t slot, uint32_t target_id, const std::string &request_id);
// Additional, non-consuming combat progression in the Power Source slot.
TransferResult ConvertOrnament(Client *client);
bool CanTrainItem(Client *client, const EQ::ItemInstance *item);
TransferResult AwardItemExperience(Client *client, uint64_t full_combat_experience);
void AttuneItem(Client *client);
TransferResult ConsumeTrainingCopy(Client *client);
// After a completed swap, resend items whose client copy no longer matches its slot:
// stats stripped inside the Power Source slot, full stats everywhere else.
void RefreshTrainingDisplay(Client *client, int16_t from_slot, int16_t to_slot);
}
