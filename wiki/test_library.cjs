// Run after build.py. The optional path exercises a projected capture, never the raw data.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const api = require('node:vm').runInNewContext(fs.readFileSync(path.join(__dirname,'assets/library.js'),'utf8')+'\nNightcapLibrary');
const pages = JSON.parse(fs.readFileSync(path.join(__dirname,'dist/search-index.json')));
const local = {
  zones:{town:'Town'}, item:[{id:21,name:'Fire Opal',vendors:[39]}, {id:22,name:'Band',slots:32768,classes:2,faith:'Brell',grade:'Basic',spell:12}],
  recipe:[{id:15,name:'Band',skill:'Smithing',trivial:58,inputs:[[21,2]],outputs:[[22,1]],stations:['Forge']}],
  npc:[{id:39,name:'The Smith',level:20,zones:['town']}],
  spell:[{id:12,name:'Kindle',levels:[[2,10]]}]
};
const c=api.create(pages,local);
for(const [query,target] of [['how do augments evolve?','augments'],['cultural armour','cultural-armor'],['#zoneforge','zone-hunt'],['where do I start','getting-started']]){
  assert.equal(c.search(query)[0].href,target+'.html');
}
assert.equal(c.search('#zoneforge',{kind:'mechanic'})[0].href,'zone-hunt.html');
assert.equal(c.search('fire opal',{kind:'recipe'})[0].source.id,15);
assert.equal(c.search('fire opal',{kind:'npc'})[0].source.id,39);
assert.equal(c.search('band',{kind:'item',grade:'All',slot:'Finger',class:'Cleric',faith:'Brell'}).length,1);
assert.equal(c.search('band',{kind:'item',grade:'Imbued'}).length,0);
assert.equal(c.search('12',{kind:'spell',class:'Warrior'}).length,0);
assert.equal(c.search('12',{kind:'spell',class:'Cleric'})[0].title,'Kindle');
assert.equal(c.stock.get(39)[0].id,21);
assert.equal(c.ingredient.get(21)[0].id,c.output.get(22)[0].id);
assert.equal(c.scroll.get(12)[0].id,22);
assert.equal(c.search('<tag>').length,0);
assert.equal(c.search('!?!?!').length,0);
const gems=c.search('',{kind:'item',gem:'1'});
assert.equal(gems.length,48);
assert(gems.every(g=>g.variants.length===4&&g.variants.every(t=>t.source.reward.bonus)));
assert.equal(c.search('',{kind:'item',gem:'1',slot:'Waist'}).length,18);
assert.equal(c.search("Veeshan's Peak trophy",{kind:'item'}).length,6);
assert.equal(c.search('Frostbound Pearl',{kind:'item'})[0].variants[3].source.reward.tier,'Ascended');
assert(c.search('Frostbound Pearl (Polished)',{kind:'item'}).some(r=>r.title.includes('Polished')));
assert.equal(c.search('963264',{kind:'item'})[0].source.reward.tier,'Exalted');
if(process.argv[2]){
  const full=api.create(pages,JSON.parse(fs.readFileSync(process.argv[2])));
  assert.equal(full.search('',{kind:'item',grade:'All'}).length,944);
  assert.equal(full.search('Sarnak Blood Kunark',{kind:'recipe'}).length,14);
  assert.equal(full.search('',{kind:'item',faith:'Mithaniel Marr'}).length,24);
  assert.equal(full.search('Complete Heal')[0].source.id,13);
  assert.equal(full.search('Artisan Veyra')[0].source.id,999820);
  assert(full.search('Phara Dar',{kind:'npc',zone:'veeshan'}).some(row=>row.source.dragon));
  assert(!full.db.recipe.some(r=>r.stations.some(s=>s.startsWith('Container type'))));
  assert.equal(full.search('',{kind:'spell',class:'Cairnwright'}).length,2);
  assert(full.search('heroic wisdom',{kind:'item'}).some(x=>x.source.id===623887));
  const chest=full.tables.item.get(623887);
  assert.deepEqual([chest.ac,chest.hp,chest.mana],[86,155,105]);
  assert(pages.find(p=>p.slug==='cultural-armor').text.includes('125 HP, 2 AC and 130 mana'));
  assert(full.output.get(623887).some(r=>r.inputs.some(([id,n])=>id===23853&&n===3)));
  assert(full.output.get(23853).some(x=>x.id===31508));
  for(const table of [full.db.item,full.db.recipe,full.db.npc,full.db.spell]){
    assert(table.every(x=>x.name.length&&x.id>0));
  }
}
console.log('PASS guide intent, family comparisons, aliases, facets, supplies, merchants, scrolls and record links');
