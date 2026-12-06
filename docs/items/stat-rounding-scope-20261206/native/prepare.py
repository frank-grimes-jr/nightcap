"""Generate native guard tests from frozen old and corrected item contracts."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re


POLICY_FIELDS = set("""AC HP Mana AStr ASta AAgi ADex AInt AWis ACha HealAmt SpellDmg
HeroicStr HeroicSta HeroicAgi HeroicDex HeroicInt HeroicWis HeroicCha
HeroicMR HeroicFR HeroicCR HeroicPR HeroicDR""".split())
FAMILIES = (("dungeon", "dungeon_contract.h", "NightcapDungeon", "i", 441),
            ("lantern", "last_lantern_catalog.h", "NightcapLantern", "item", 128))


def cases(path, variable):
    result = {}
    for identifier, guard in re.findall(r"case (\d+): return ([^\n]+)", path.read_text()):
        fields = {}
        for predicate in guard.removesuffix(";").split(" && "):
            string = re.fullmatch(r'std::strcmp\(' + variable + r'\.([\w]+),((?:"(?:\\.|[^"\\])*")+?)\)==0', predicate)
            number = re.fullmatch(variable + r"\.([\w.\[\]]+)==(-?[0-9.]+u?)", predicate)
            boolean = re.fullmatch(r"(!?)" + variable + r"\.([A-Za-z][A-Za-z0-9_]*)", predicate)
            if string:
                member, value = string.groups()
                entry = ("string", value)
            elif number:
                member, value = number.groups()
                entry = ("number", value)
            elif boolean:
                negative, member = boolean.groups()
                entry = ("boolean", "false" if negative else "true")
            else:
                raise ValueError(f"Unknown {path.name}/{identifier} predicate: {predicate}")
            if member in fields:
                raise ValueError(f"Duplicate {path.name}/{identifier}/{member}")
            fields[member] = entry
        if int(identifier) in result:
            raise ValueError("Duplicate item case " + identifier)
        result[int(identifier)] = fields
    return result


def assignment(member, entry):
    kind, value = entry
    if kind == "string":
        return f"std::strcpy(i.{member}, {value});"
    return f"i.{member} = {value};"


def prepare(before_dir, after_dir, output_dir):
    output_dir.mkdir(parents=True, exist_ok=True)
    source = [
        '#include "common/dungeon_contract.h"',
        '#include "common/last_lantern_catalog.h"',
        "#include <cstdlib>", "#include <cstring>", "#include <iostream>",
        "using Predicate = bool (*)(const EQ::ItemData&);",
        "void Require(bool condition, unsigned id, const char* field) {",
        '  if (!condition) { std::cerr << "Contract failure " << id << " / " << field << "\\n"; std::abort(); }',
        "}",
    ]
    calls = []
    ids = {}
    groups = {}
    definitions = []
    counts = Counter()
    for family, header, namespace, variable, expected_count in FAMILIES:
        before = cases(before_dir / header, variable)
        after = cases(after_dir / header, variable)
        if before.keys() != after.keys() or len(before) != expected_count:
            raise ValueError("Unexpected item identities in " + header)
        ids[family] = sorted(before)
        source.append(f"bool Accept_{family}(const EQ::ItemData& i) {{ return {namespace}::CacheMatches(i); }}")
        for identifier, old in before.items():
            new = after[identifier]
            if old.keys() != new.keys():
                raise ValueError("Changed guarded members for " + str(identifier))
            changed_members = [key for key in old if old[key] != new[key]]
            if any(key not in POLICY_FIELDS for key in changed_members):
                raise ValueError("Protected field changed for " + str(identifier))
            changed = bool(changed_members)
            counts["changed"] += changed
            fields = tuple((member, kind) for member, (kind, _) in sorted(new.items()))
            if fields not in groups:
                group = len(groups)
                groups[fields] = group
                definitions.append(f"void Mutations_{group}(const EQ::ItemData& item, Predicate matches) {{")
                definitions.append('  { auto bad = item; bad.ID = 0; Require(!matches(bad), item.ID, "ID"); }')
                for member, kind in fields:
                    alteration = f"bad.{member} = bad.{member} == 0 ? 1 : 0;"
                    if kind == "string":
                        alteration = f"bad.{member}[0] = bad.{member}[0] == 'x' ? 'y' : 'x';"
                    definitions.append(f'  {{ auto bad = item; {alteration} Require(!matches(bad), item.ID, "{member}"); }}')
                definitions.append("}")
            counts["negative_id_mutations"] += 1
            for member, kind in fields:
                counts["negative_" + kind + "_mutations"] += 1
            name = f"Check_{family}_{identifier}"
            calls.append(name + "();")
            definitions.append(f"void {name}() {{ EQ::ItemData i{{}}; i.ID = {identifier};")
            definitions.extend("  " + assignment(member, value) for member, value in old.items())
            unchanged = "false" if changed else "true"
            definitions.append(f'  Require(Accept_{family}(i) == (!AFTER || {unchanged}), i.ID, "old item");')
            definitions.extend("  " + assignment(member, new[member]) for member in changed_members)
            definitions.append(f'  Require(Accept_{family}(i) == (AFTER || {unchanged}), i.ID, "corrected item");')
            definitions.append(f"  if (AFTER) Mutations_{groups[fields]}(i, Accept_{family});")
            definitions.append("}")
    source += definitions
    source += ["int main() {"] + ["  " + call for call in calls] + ['  std::cout << "569 native item contracts passed\\n";', "}"]
    (output_dir / "contract_test.cpp").write_text("\n".join(source) + "\n")
    arrays = "\n".join("const unsigned " + name + "[] = {" + ",".join(map(str, values)) + "};" for name, values in ids.items())
    validator = r'''#include "common/dungeon_contract.h"
#include "common/last_lantern_catalog.h"
#include <cstring>
#include <fstream>
#include <iostream>
#include <vector>
ARRAYS
int main(int argc, char** argv) {
  try {
    if (argc != 2) return 2;
    std::ifstream file(argv[1], std::ios::binary);
    if (!file) return 3;
    std::vector<char> data((std::istreambuf_iterator<char>(file)), {});
    auto integer = [&](size_t offset) {
      uint32_t value;
      if (offset > data.size() || data.size() - offset < sizeof(value)) throw 1;
      std::memcpy(&value, data.data() + offset, sizeof(value));
      return value;
    };
    const auto slots = integer(4), capacity = integer(8), used = integer(12);
    if (used > capacity || data.size() != uint64_t(integer(0)) + 8 ||
        data.size() != 20 + 4ull * slots + sizeof(EQ::ItemData) * capacity) return 4;
    auto get = [&](unsigned id) {
      if (id >= slots) throw 2;
      const auto index = integer(16 + 4ull * id);
      if (index >= used) throw 3;
      const uint64_t offset = 16 + 4ull * slots + sizeof(EQ::ItemData) * index;
      if (offset > data.size() || data.size() - offset < sizeof(EQ::ItemData)) throw 4;
      EQ::ItemData item;
      std::memcpy(&item, data.data() + offset, sizeof(item));
      if (item.ID != id) throw 5;
      return item;
    };
    for (auto id : dungeon) {
      const auto item = get(id);
      if (!NightcapDungeon::CacheMatches(item)) { std::cerr << "Dungeon cache drift " << id << '\n'; return 5; }
      if (id >= 960000 && id < 960426 &&
          (!item.NoRent || !item.NoDrop || item.LoreFlag || item.Attuneable || item.Price || item.FixedSellPrice)) return 6;
    }
    for (auto id : lantern) {
      if (!NightcapLantern::CacheMatches(get(id))) { std::cerr << "Lantern cache drift " << id << '\n'; return 7; }
    }
    std::cout << "{\"status\":\"PASS\",\"dungeon\":441,\"lantern\":128,\"item_size\":" << sizeof(EQ::ItemData) << "}\n";
  } catch (...) { return 8; }
}
'''
    (output_dir / "cache_validator.cpp").write_text(validator.replace("ARRAYS", arrays))
    counts["items"] = sum(map(len, ids.values()))
    counts["negative_mutations"] = sum(value for key, value in counts.items() if key.startswith("negative_"))
    report = dict(counts) | {"families": {name: len(values) for name, values in ids.items()},
                           "positive_contracts_per_arm": len(calls), "shared_mutation_groups": len(groups)}
    (output_dir / "test-scope.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    print(json.dumps(prepare(arguments.before, arguments.after, arguments.output), indent=2))
