"""Test the two-way migration against a preloaded, disconnected disposable MariaDB."""
from pathlib import Path
import re
import subprocess
import sys

from test_kunark_dragon_loot import DragonLoot, program

ROOT = Path(__file__).resolve().parents[2]
SQL = (ROOT / 'server-mods/sql/2026-12-19-kunark-dragon-loot.sql').read_text()


def simulate(query):
    rows = query("""SELECT n.id,n.loottable_id,l.lootdrop_id,l.droplimit,l.mindrop,l.probability,
                           l.multiplier,e.item_id,e.chance,e.multiplier
        FROM npc_types n JOIN loottable_entries l USING(loottable_id)
        JOIN lootdrop_entries e USING(lootdrop_id) JOIN items i ON i.id=e.item_id
        WHERE n.id IN (94009,86014,91093,91090,91097,96073,96089,89154,89181,83249,91193,
                       108509,108510,108511,108512,108513,108517)
          AND (e.npc_min_level=0 OR e.npc_min_level<=n.level)
          AND (e.npc_max_level=0 OR e.npc_max_level>=n.level)
          AND e.min_expansion<=1 AND (e.max_expansion=-1 OR e.max_expansion>=1)
          AND e.content_flags IS NULL AND e.content_flags_disabled IS NULL
        ORDER BY n.id,l.lootdrop_id,e.item_id""")
    if not re.fullmatch(r'[0-9.\s]+', rows):
        raise ValueError('Expected numeric fixture')
    source = program().split('int main()')[0] + r'''
#include <iostream>
#include <sstream>
#include <set>
int main() {
	std::istringstream input(R"fixture(ROWS)fixture");
	std::map<uint32,uint32> bosses;
	std::map<uint32,std::map<uint32,Link>> links;
	std::map<uint32,std::map<uint32,Entry>> entries;
	std::set<std::pair<uint32,uint32>> unseen;
	uint32 n,t,p,cap,minimum,attempts,id,copies;
	float probability,chance;
	while (input >> n >> t >> p >> cap >> minimum >> probability >> attempts >> id >> chance >> copies) {
		bosses[n]=t;
		links[n][p]={p,uint8(cap),uint8(minimum),probability,attempts};
		entries[p][id]={id,chance,uint8(copies)};
		unseen.emplace(n,id);
	}
	assert(bosses.size()==17 && unseen.size()==817);
	for (auto &[pool,items]:entries) {
		for (auto &entry:items) { zone->entries[pool].push_back(entry.second); }
	}
	const std::set<uint32> capped={11582,11583,11602,11622,19070,19071,9240};
	const std::map<uint32,uint32> guaranteed={
		{91090,17122},{91097,69313},{89154,7276},{96073,20687},{96089,20687},
		{108517,11582},{89181,20526},{83249,77614},{91193,69935}
	};
	for (auto [boss,table]:bosses) {
		NPC dragon(boss/1000, boss, table);
		zone->links.clear();
		for (auto &link:links[boss]) { zone->links.push_back(link.second); }
		std::map<uint32,int> trophies;
		for (int i=0; i<20000; ++i) {
			dragon.roll();
			if (guaranteed.count(boss)) { assert(dragon.items.at(guaranteed.at(boss))==1); }
			for (auto [item,amount]:dragon.items) {
				unseen.erase({boss,item});
				if (capped.count(item)) { assert(amount==1); }
				if (item>=963220 && item<=963228) {
					assert(amount==1);
					++trophies[item];
				}
			}
		}
		for (auto &count:trophies) { assert(count.second>3700 && count.second<4300); }
	}
	assert(unseen.empty());
	std::cout<<"340000 simulated kills, 817 distinct NPC/item pairs, quest caps and trophies OK\n";
}
'''
    # MSVC limits the length of individual string literals.
    data = ')fixture"\nR"fixture('.join(rows[i:i+8000] for i in range(0, len(rows), 8000))
    DragonLoot().compile_run(source.replace('ROWS', data))


def rehearse(container):
    if not re.fullmatch('nc-dragon-qa-[a-f0-9]{10}', container):
        raise ValueError('Expected a disposable dragon fixture')
    identity = subprocess.check_output([
        'docker', 'inspect', '--format',
        '{{.Id}} {{.HostConfig.NetworkMode}} {{index .HostConfig.Tmpfs "/var/lib/mysql"}}', container
    ], text=True).split()
    if len(identity) != 3 or identity[1] != 'none' or not identity[2].startswith('rw,'):
        raise ValueError('Require a network-disabled tmpfs fixture')

    def query(text, reject=None):
        p = subprocess.run(['docker', 'exec', '-i', identity[0], 'mariadb', '-uroot', '-BN', 'peq'],
                           input=text.encode(), capture_output=True)
        if reject:
            assert p.returncode and reject in p.stderr.decode(errors='replace'), p.stderr[-600:]
        elif p.returncode:
            raise RuntimeError(p.stderr[-600:])
        return p.stdout.decode().strip()

    def snapshot():
        return query('CHECKSUM TABLE npc_types,loottable,loottable_entries,lootdrop,lootdrop_entries,'
                     'items,rule_values,spawn_conditions,tradeskill_recipe,tradeskill_recipe_entries;')

    apply = "SET @dragon_loot_action='apply';\n" + SQL
    undo = "SET @dragon_loot_action='rollback';\n" + SQL
    assert query('SELECT COUNT(*) FROM tradeskill_recipe_entries WHERE recipe_id=10061;') == '4'
    initial = snapshot()
    query(SQL, 'explicitly')
    query(undo)
    assert snapshot() == initial
    query(apply)
    installed = snapshot()
    assert initial != installed
    query(apply)
    assert snapshot() == installed
    print('Apply, no-op rollback, repeat and explicit gate OK', flush=True)

    def ids(pool):
        return {int(x) for x in query(f'SELECT item_id FROM lootdrop_entries WHERE lootdrop_id={pool} '
                                      'AND min_expansion=1 AND chance>0 AND multiplier=1;').split()}
    for pool in (8662, 175129, 175130, 175131, 175132, 8554, 175049, 175050, 175051, 175133):
        assert ids(pool) == {17702}
    assert ids(2172) == {11622, 17701, 11624}
    assert ids(23434) == {6636, 6668, 6671}
    assert ids(23436) == {1605, 24633, 24618}
    assert ids(23437) == {6671} and ids(23438) == {24618} and ids(23439) == {6667}
    assert ids(23433) == {19405}
    assert ids(8663) == {19250, 19222, 19370, 19331, 19363, 19256}
    assert ids(5986) == {19250, 19360, 19307, 19311, 19370}
    assert ids(765) == {19278, 19222, 19396, 19344, 19288, 19256, 19258, 19285, 19246}
    assert query('SELECT COUNT(*) FROM lootdrop_entries e JOIN loottable_entries l USING(lootdrop_id) '
                 'WHERE l.loottable_id=89987 AND e.min_expansion=1 AND '
                 '(npc_max_level=0 OR npc_max_level>=70);') == '0'
    for bag in (17122, 217122, 417122, 617122, 17702):
        match = query(f'SELECT COUNT(*) FROM tradeskill_recipe_entries WHERE recipe_id=10061 '
                      f'AND iscontainer=1 AND item_id IN (13,{bag}) AND componentcount=0;')
        assert match == ('0' if bag == 17702 else '1')
    assert query('SELECT item_id,componentcount,successcount FROM tradeskill_recipe_entries '
                 'WHERE recipe_id=10061 AND iscontainer=0 ORDER BY item_id;').splitlines() == [
        '24997\t1\t0', '28019\t0\t1', '28059\t1\t0']
    print('43 weighted additions, Fabled exclusion, four Hearts, exact ingredients and result OK', flush=True)
    query('UPDATE lootdrop_entries SET chance=8 WHERE lootdrop_id=8662 AND item_id=17702;')
    damaged = snapshot()
    for operation in (apply, undo):
        query(operation, 'Partial or modified')
        assert snapshot() == damaged
    query('UPDATE lootdrop_entries SET chance=9 WHERE lootdrop_id=8662 AND item_id=17702;')
    assert snapshot() == installed
    query(undo)
    assert snapshot() == initial
    # Force failure after the loot inserts and before recipe delivery.
    query("CREATE TRIGGER nc_reject BEFORE INSERT ON tradeskill_recipe_entries FOR EACH ROW "
          "SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Injected recipe failure';")
    query(apply, 'Injected recipe failure')
    query('DROP TRIGGER nc_reject;')
    assert snapshot() == initial
    query(apply)
    print('Drift rejection, 10-table logical rollback, injected failure rollback and reapply OK')
    simulate(query)


if __name__ == '__main__':
    rehearse(sys.argv[1])
