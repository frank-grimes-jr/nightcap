#pragma once
#include "common/treasure_policy.h"
class Mob;
class NPC;
namespace NightcapTreasure {
bool Guardian(Mob *mob);
bool Blocked(Mob *one, Mob *two);
void Tick(NPC *guardian);
void Defeat(NPC *guardian, Mob *killer);
}
