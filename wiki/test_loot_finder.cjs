const assert=require('node:assert/strict');
const model=require('./assets/loot-finder-model.js');
const state=q=>model.state(new URLSearchParams(q));
const items=[
 {id:1,name:'Warrior sword',classes:1,slots:8192,reqlevel:1,hp:1,ac:1,mana:0,damage:10,delay:20,bagslots:0,zones:['qeynos'],best_rate:1},
 {id:2,name:'Cleric hammer',classes:2,slots:8192,reqlevel:5,hp:2,ac:2,mana:3,damage:8,delay:20,bagslots:0,zones:['qeynos'],best_rate:90},
 {id:200003,name:'Polished shared ring',classes:3,slots:65536,reqlevel:20,hp:50,ac:5,mana:5,damage:0,delay:0,bagslots:0,zones:['gukbottom'],best_rate:30},
];
assert.deepEqual(model.filter(items,state('classes=1,2')).map(i=>i.id),[2,200003,1]);
assert.deepEqual(model.filter(items,state('classes=1,2&match=all')).map(i=>i.id),[200003]);
assert.deepEqual(model.filter(items,state('slot=15')).map(i=>i.id),[200003]);
assert.deepEqual(model.filter(items,state('quality=1')).map(i=>i.id),[200003]);
assert.deepEqual(model.filter(items,state('level=4')).map(i=>i.id),[1]);
assert.deepEqual(model.filter(items,state('q=200003')).map(i=>i.id),[200003]);
assert.deepEqual(model.filter(items,state('zone=qeynos&sort=rate')).map(i=>i.id),[2,1]);
assert.deepEqual(model.filter(items,state('q=<script>')).map(i=>i.id),[]);
assert.deepEqual(state('classes=1,1,2,3,4,100').classes,[1,2,3]);
assert.equal(state('item=../secret').item,0);
assert.equal(state('level=-1').level,'');
const gear = [
 {...items[2], awis:5, zone_rates:{qeynos:2,gukbottom:28}, zones:['qeynos','gukbottom']},
 {...items[2], id:200004, awis:9, best_rate:12, reqlevel:65},
 {...items[2], id:200005, awis:-3},
 {...items[2], id:200006, awis:0},
 items[0]
];
const query='classes=1&slot=15&stat=awis&quality=1&zone=gukbottom&q=SHARED';
const ids=q=>model.filter(gear,state(q)).map(item=>item.id);
assert.deepEqual(ids(query),[200004,200003]);
assert.deepEqual(ids(query+'&level=60'),[200003]);
assert.deepEqual(ids(query+'&sort=name'),[200003,200004]);
for(const change of ['classes=3','slot=9','quality=0','zone=other','q=missing','stat=heroic_wis']){
 const params=new URLSearchParams(query);
 params.set(...change.split('='));
 assert.deepEqual(ids(params),[],change);
}
assert.equal(model.rate(gear[0],state('zone=qeynos')),2);
assert.equal(model.rate(gear[0],state('zone=gukbottom')),28);
assert.equal(model.rate(gear[0],state('')),30);
assert.deepEqual(ids('zone=gukbottom&sort=rate&stat=awis'),[200003,200004]);
assert.deepEqual(model.state(model.params(state(query))),state(query));
for(const key of ['__proto__','constructor','toString','name','best_rate'])assert.equal(state('stat='+key).stat,'');
assert.deepEqual([...model.supportedStats({})],['ac','hp','mana','damage']);
for(const key of Object.keys(model.stats)){
 const sample=[0,-1,1,2].map(value=>({...items[0],[key]:value}));
 assert.deepEqual(model.filter(sample,state('stat='+key)).map(row=>row[key]),[2,1],key);
}
for(const [slot,bit] of [[0,0],[1,4],[9,10],[15,16]]){
 assert.equal(model.filter([{...items[0],slots:1<<bit}],state('slot='+slot)).length,1);
}
const dragonItems=[
 {...items[0],id:11582,slots:0,name:'Green Dragon Scales',dragon_rates:{94009:69,108517:100},best_rate:100},
 {...items[1],id:19250,slots:0,name:'Spell: Breath of Karana',dragon_rates:{94009:72},best_rate:72},
 {...items[2],id:963221,reqlevel:55,name:"Trakanon's Heartscale",dragon_rates:{89154:20},best_rate:20},
];
const sev=state('dragon=94009&sort=rate');
assert.deepEqual(model.filter(dragonItems,sev).map(i=>i.id),[19250,11582]);
assert.equal(model.rate(dragonItems[0],sev),69);
assert.deepEqual(model.filter(dragonItems,state('dragon=89154')).map(i=>i.id),[963221]);
assert.equal(model.filter(dragonItems,state('dragon=89154&level=50')).length,0);
assert.equal(model.filter(dragonItems,state('dragon=94009&slot=material'))[0].id,11582);
assert.equal(model.filter(dragonItems,state('slot=spell'))[0].id,19250);
assert.equal(state('dragon=__proto__').dragon,'');
assert.deepEqual(model.state(model.params(sev)),sev);
const original=state('classes=1,2&match=all&q=shared&slot=15&quality=1&level=22&zone=gukbottom&sort=hp&page=3&item=200003');
assert.deepEqual(model.state(model.params(original)),original);
assert.equal(model.percent(.00001),'<0.01%');
assert.equal(model.slotNames(items[2]),'Finger');
const revenant={zone:'hateplaneb',zone_name:'The Plane of Hate',npc:'a forlorn revenant',
 npc_class:14,level:[57,57],rate:[0.1,0.1],npc_id:186031,locations:[{x:1,y:2,z:3}]};
const mobs=[revenant,{...revenant,level:[60,60],rate:[0.05,0.2],npc_id:186103},
 {...revenant,npc_class:13,level:[58,59],npc_id:186075},
 {...revenant,zone:'other',zone_name:'Another zone'}];
const [hate,other]=model.groupSources(mobs,state('zone=hateplaneb'));
assert.equal(other.name,'Another zone');
assert.equal(hate.rows.length,2);
assert.equal(hate.rows[0].role,'Enchanter');
assert.deepEqual(hate.rows[0].level,[57,60]);
assert.deepEqual(hate.rows[0].rate,[0.05,0.2]);
assert.equal(hate.rows[0].variants.length,2);
assert.equal(hate.rows[1].role,'Magician');
assert.deepEqual(revenant.level,[57,57]);
assert.equal(model.groupSources(mobs,state('dragon=186075'))[0].rows[0].role,'Magician');
assert.equal(model.groupSources([{...revenant,npc_class:undefined}],state(''))[0].rows[0].role,'—');
console.log('Loot finder filters, grouped sources, class, safety and URL checks passed');
