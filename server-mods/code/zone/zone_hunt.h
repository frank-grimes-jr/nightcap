#pragma once
class Client;
class NPC;
class Zone;
namespace NightcapHunt {
void LoadOrnaments();
unsigned TreasureOrnament();
void Load(Zone &zone);
void AwardType7(NPC &npc, bool excluded, bool &rolled);
void AwardOrnament(NPC &npc, bool owned, bool &rolled);
void Award(NPC &npc, bool owned_before_death, bool &rolled);
bool CanDropAugment(NPC &npc, bool owned_before_death);
int OutputHeadroom(Client &client, bool healing);
int OutputShieldBlock(Client &client);
}
