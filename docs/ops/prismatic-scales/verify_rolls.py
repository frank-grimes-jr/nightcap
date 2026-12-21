"""Replay public loot weights against the native roll loop, without a game server."""
from collections import defaultdict
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'tools/tests'))
from test_kunark_dragon_loot import program
from test_free_trade import FreeTradeTests

# Expected material, input rows, whether duplicate picks are suppressed.
sources = {
    73057: (11602, 37, False), 32040: (11622, 43, False),
    86014: (11602, 78, True), 91093: (11622, 114, True), 91090: (11622, 13, True),
    39205: (11622, 4, False),
}


def fixture(path):
    links, weights = defaultdict(dict), defaultdict(dict)
    tables = {}
    for row in path.read_text().splitlines():
        n, table, pool, limit, minimum, prob, item, chance, copies = row.split()
        npc, pool, item = int(n), int(pool), int(item)
        assert tables.setdefault(npc, int(table)) == int(table)
        link = f'{pool},{int(limit)},{int(minimum)},{float(prob)}f'
        assert links[npc].setdefault(pool, link) == link
        assert item not in weights[pool]
        weights[pool][item] = f'{item},{float(chance)}f,{int(copies)}'
    assert tables.keys() == sources.keys()
    code = [program().split('int main()')[0], '#include <cstdio>', 'int main() {']
    for npc, (material, count, unique) in sources.items():
        assert sum(len(weights[p]) for p in links[npc]) == count
        code.extend(['{', f'NPC boss({npc//1000},{npc},{tables[npc]});',
                     'zone->links.clear(); zone->entries.clear();'])
        for pool, link in links[npc].items():
            code.append('zone->links.push_back({' + link + '});')
            for entry in weights[pool].values():
                code.append(f'zone->entries[{pool}].push_back({{' + entry + '});')
        code.extend([f'const uint32 material={material};',
                     f'const bool unique={str(unique).lower()};', r"""
        const int trials = 20000;
        int hits = 0, maximum = 0;
        for (int i=0; i<trials; ++i) {
            boss.roll();
            assert(!boss.HasItem(9602) && !boss.HasItem(9603) && !boss.HasItem(9607));
            assert(!boss.HasItem(material == 11602 ? 11622 : 11602));
            if (boss.HasItem(material)) {
                ++hits;
                maximum = std::max(maximum, boss.items.at(material));
            }
        }
        assert(hits > 0 && hits < trials && (unique ? maximum == 1 : maximum > 1));
        std::printf("%u %u %d %d %d\n", boss.npc, material, hits, trials, maximum);
    }"""])
    return '\n'.join(code + ['}'])


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print('npc item hits trials maximum', flush=True)
    FreeTradeTests.compile_run(unittest.TestCase(), fixture(Path(sys.argv[1])))
