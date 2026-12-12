#include "common/item_data.h"
#include <cstddef>
#include <cstdio>
using Item = EQ::ItemData;
int main() {
	std::printf(R"({"size":%zu,"ID":%zu,"fields":{)", sizeof(Item), offsetof(Item, ID));
	for (int i = 0; i < 3; ++i) {
		std::printf(R"(%s"augslot%dtype":[%zu,%zu],"augslot%dvisible":[%zu,%zu])",
			i ? "," : "", i + 1, offsetof(Item, AugSlotType) + i * sizeof(Item::AugSlotType[0]),
			sizeof(Item::AugSlotType[0]), i + 1, offsetof(Item, AugSlotVisible) + i * sizeof(Item::AugSlotVisible[0]),
			sizeof(Item::AugSlotVisible[0]));
	}
	std::puts("}}");
}
