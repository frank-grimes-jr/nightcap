#include "zone/nightcap_aa_execute.h"
#include "common/nightcap_thj_behaviors.h"
#include <cassert>

struct Mob {
	bool client = false, bot = false, raid = false, rare = false, owned = false, swarm = false;
	int level = 1;
	int64_t hp = 1000;
	bool IsClient() const { return client; }
	bool IsNPC() const { return !client && !bot; }
	bool IsOfClientBot() const { return client || bot; }
	bool IsRaidTarget() const { return raid; }
	bool IsRareSpawn() const { return rare; }
	int GetOwnerID() const { return owned ? 42 : 0; }
	Mob *CastToNPC() { return this; }
	Mob *GetSwarmInfo() { return swarm ? this : nullptr; }
	int GetLevel() const { return level; }
	int64_t GetMaxHP() const { return hp; }
};

int main() {
	Mob caster;
	caster.client = true;
	for (int level : {1, 20, 35, 50}) {
		caster.level = level;
		for (int raw : {16000, 32000, 60280, 153514}) {
			for (int target_level = 1; target_level <= level + 1; ++target_level) {
				Mob target;
				target.level = target_level;
				const auto n = NightcapAAExecute::Damage(&caster, &target, raw);
				if (target_level > level) { assert(n == 0); continue; }
				assert(n >= 1 && n <= 150 && n <= std::max(1, level * level * 15 / 100));
				for (auto flag : {&Mob::raid, &Mob::rare, &Mob::owned, &Mob::swarm, &Mob::client, &Mob::bot}) {
					target.*flag = true;
					assert(NightcapAAExecute::Damage(&caster, &target, raw) == 0);
					target.*flag = false;
				}
			}
		}
	}
	Mob target;
	caster.client = false;
	assert(NightcapAAExecute::Damage(&caster, &target, 32000) == 32000);
	assert(NightcapTHJ::WarlordsTenacity(5938) && !NightcapTHJ::WarlordsTenacity(5935));
	assert(NightcapTHJ::TenacityValue(5000, 1) == 20);
	assert(NightcapTHJ::TenacityValue(5000, 50) == 1000);
	assert(NightcapTHJ::TenacityValue(5680, 50) == 1136);
	assert(NightcapTHJ::TenacityValue(-680, 50) == -136);
	for (int i = 0; i < 3; ++i) {
		const auto spell = static_cast<uint16_t>(11068 + i);
		assert(NightcapTHJ::ResourcePercent(spell) == 40);
		assert(NightcapTHJ::ManaBurnDamage(spell, 400) == 1600 + 160*i);
	}
}
