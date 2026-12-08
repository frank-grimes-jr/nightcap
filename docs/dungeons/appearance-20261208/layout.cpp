#include "common/item_data.h"
#include <cstdio>
#include <cstddef>
using Item = EQ::ItemData;
int main() {
	std::printf(R"({"size":%zu,"ID":%zu,"fields":{"icon":[%zu,%zu],"material":[%zu,%zu],"idfile":[%zu,%zu]}})",
		sizeof(Item), offsetof(Item, ID), offsetof(Item, Icon), sizeof(Item::Icon),
		offsetof(Item, Material), sizeof(Item::Material), offsetof(Item, IDFile), sizeof(Item::IDFile));
}
