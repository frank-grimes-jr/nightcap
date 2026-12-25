'use strict';
// Run after build.py, optionally passing the projected index (never a private capture).
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const [api,craft]=vm.runInNewContext(['library','crafting'].map(n=>fs.readFileSync('assets/'+n+'.js','utf8')).join('\n')+'\n;[NightcapLibrary,NightcapCrafting]');
const pages=JSON.parse(fs.readFileSync('dist/search-index.json'));
const products=Array.from({length:9},(_,i)=>({id:i+1,name:'Part '+(i+1)}));
products[0].farm=[[1,'field']];
products[1].vendors=[1];
products[8].casts=[[1,[[1,2]]]];
const combine=(id,product,n,inputs,extras)=>({id,name:'Make '+product,inputs,outputs:[[product,n]],stations:['Forge'],...extras});
const sample=api.create(pages,{
  item:products,zones:{field:'Field'},npc:[{id:1,name:'Miner',zones:['field'],level:1}],spell:[{id:1,name:'Enchant',levels:[[2,10]]}],
  recipe:[
    combine(10,3,2,[[1,1],[2,1]],{returns:[[2,1]]}),
    combine(11,4,1,[[3,1],[2,1]],{returns:[[2,1]]}),
    combine(12,5,1,[[3,3],[4,1],[9,1]]),
    combine(13,6,1,[[7,1]]),combine(14,7,1,[[6,1]]),
    combine(15,8,1,[[6,1]]),combine(16,8,1,[[1,1]])
  ]});
const plan=craft.planner(sample);
assert.equal(plan(5).tree.children[0].runs,2);
assert.equal(plan(5).tree.children[1].children[0].reused,1);
assert.equal(plan(5).totals.find(n=>n.tool).amount,1);
assert.equal(plan(5).totals.find(n=>n.item.id===1).amount,4);
assert.equal(plan(8).tree.route.recipe.id,16);
assert.equal(plan(8,undefined,15).missing,1);
assert.equal(plan(6).missing,1);
assert.equal(sample.supplies.get(1)[0].id,1);
assert.equal(sample.summons.get(1)[0].id,9);
console.log('PASS batch rounding, reuse across branches, spells, cycle handling and alternative recipes');

if(process.argv[2]){
  const db=JSON.parse(fs.readFileSync(process.argv[2]));
  const c=api.create(pages,db),plan=craft.planner(c);
  const armor=db.item.filter(x=>x.grade);
  assert.equal(armor.length,944);
  const supplies=new Set();
  let combinations=0, max=0;
  for(const x of armor){
    assert(c.output.has(x.id));
    for(const r of c.output.get(x.id)){
      const p=plan(x.id,undefined,r.id);
      combinations++;max=Math.max(max,p.count);
      assert.equal(p.missing,0,x.name+' #'+r.id);
      for(const {item:v,direct} of p.totals){
        assert(direct&&(v.vendors?.length||v.farm?.length||v.gather?.length),v.name);
        supplies.add(v.id);
      }
    }
  }
  assert.equal(combinations,1041);
  const x=c.tables.item.get(623887),p=plan(x.id);
  assert.equal(c.search('Luminant Heraldic Breastplate')[0].source.id,x.id);
  const amount=k=>p.totals.find(n=>n.item.id===k)?.amount;
  assert.equal(amount(10489),1);
  assert.equal(amount(10469),6);
  assert.equal(amount(22519),3);
  assert.equal(amount(10037),1);
  assert.equal(p.tree.children[0].route.recipe.id,31508);
  assert.equal(p.tree.children[0].children[0].route.spell.id,1892);
  assert.equal(p.tree.children.at(-1).route.spell.id,1895);
  assert(p.tree.children[0].children.find(n=>n.item.id===22519).item.farm.some(([id,z])=>z==='burningwood'&&/sarnak/i.test(c.tables.npc.get(id).name)));
  const change=new Map([[p.tree.children.find(n=>n.item.id===16488).path,'r2874']]);
  const alt=plan(x.id,change);
  assert(alt.totals.some(n=>n.item.name==='Low Quality Bear Skin'));
  assert(!alt.totals.some(n=>n.item.id===16488));
  const groups=craft.matches(c,x);
  for(const [name,n] of [['Gems',12],['Raid trophies',25],['Zone Hunt',52]]){
    const g=groups.find(g=>g.title===name);
    assert.equal(g.rows.length,n);
    assert(g.rows.every(v=>v.variants.length===4));
  }
  if(db.rewardFits){
    assert.equal(Object.keys(db.rewardFits).length,500);
    const gem=groups.find(g=>g.title==='Gems').rows[0];
    const key=gem.variants[1].source.id;
    const saved=db.rewardFits[key];
    for(const replacement of [[64,4,65535],[2097152,x.slots,65535],[64,x.slots,0]]){
      db.rewardFits[key]=replacement;
      const count=n=>craft.matches(c,x,n).find(g=>g.title==='Gems').rows.length;
      assert.equal(count(0),12);
      assert.equal(count(1),11);
    }
    db.rewardFits[key]=saved;
  }
  const other=groups.find(g=>g.title==='Other augments');
  assert(other.rows.every(v=>!v.source.reqlevel||v.source.reqlevel<=60));
  const looks=groups.find(g=>g.type===21).rows;
  assert.equal(looks.length,db.ornaments.filter(v=>v[2]&x.slots).length);
  const waist=craft.matches(c,armor.find(x=>api.positions(x).includes('Waist')));
  assert(waist.every(g=>g.type===7));
  assert.equal(waist[0].rows.length,18);
  assert(waist[0].rows.every(v=>!v.title.includes('Bastion')));
  assert(!craft.matches(c,{sockets:[22],slots:4}).some(g=>g.title==='Raid trophies'));
  assert.equal(craft.matches(c,{sockets:[],slots:4}).length,0);
  console.log('PASS '+combinations+' recipes on '+armor.length+' cultural pieces, '+supplies.size+' supplies, longest tree '+max+' nodes, slots, 4 tiers, sources and shopping totals');
}
