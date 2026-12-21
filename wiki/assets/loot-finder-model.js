(function (root) {
 'use strict';
 const classes=['Warrior','Cleric','Paladin','Ranger','Shadow Knight','Druid','Monk','Bard','Rogue','Shaman','Necromancer','Wizard','Magician','Enchanter','Beastlord','Berserker'];
 const slots={0:'Charm',1:'Ear',2:'Head',3:'Face',4:'Ear',5:'Neck',6:'Shoulders',7:'Arms',8:'Back',9:'Wrist',10:'Wrist',11:'Range',12:'Hands',13:'Primary',14:'Secondary',15:'Finger',16:'Finger',17:'Chest',18:'Legs',19:'Feet',20:'Waist',21:'Power source',22:'Ammo'};
 const statGroups = {
  'Health and defense': {hp:'HP', mana:'Mana', endur:'Endurance', ac:'AC', regen:'HP regen', manaregen:'Mana regen'},
  'Combat and spells': {damage:'Damage', haste:'Haste', attack:'Attack', accuracy:'Accuracy', spelldmg:'Spell damage', healamt:'Heal amount'},
  'Attributes': {astr:'STR', asta:'STA', aagi:'AGI', adex:'DEX', awis:'WIS', aint:'INT', acha:'CHA'},
  'Heroic attributes': {heroic_str:'Heroic STR', heroic_sta:'Heroic STA', heroic_agi:'Heroic AGI', heroic_dex:'Heroic DEX', heroic_wis:'Heroic WIS', heroic_int:'Heroic INT', heroic_cha:'Heroic CHA'},
  'Resistances': {mr:'Magic resist', fr:'Fire resist', cr:'Cold resist', dr:'Disease resist', pr:'Poison resist'}
 };
 const stats = Object.assign({}, ...Object.values(statGroups));
 const baseStats = ['ac','hp','mana','damage'];
 function supportedStats(index) {
  return new Set([...baseStats, ...(index.extra_stats || [])].filter(key=>Object.hasOwn(stats,key)));
 }
 function state(params) {
  const unique=[...new Set((params.get('classes')||'').split(',').map(Number).filter(n=>Number.isInteger(n)&&n>=1&&n<=16))].slice(0,3);
  const level=Number(params.get('level')), page=Number(params.get('page')||1), item=Number(params.get('item')||0);
  return {classes:unique,match:params.get('match')==='all'?'all':'any',q:(params.get('q')||'').slice(0,100),
   dragon:/^[1-9]\d{0,6}$/.test(params.get('dragon'))?params.get('dragon'):'',
   slot:['bag','spell','material'].includes(params.get('slot'))||Object.hasOwn(slots,params.get('slot'))?params.get('slot'):'',
   quality:['0','1','2','3'].includes(params.get('quality'))?params.get('quality'):'',
   stat:Object.hasOwn(stats,params.get('stat'))?params.get('stat'):'',
   level:Number.isInteger(level)&&level>=1&&level<=125?level:'',zone:params.get('zone')||'',
   sort:['name','hp','mana','ac','ratio','rate'].includes(params.get('sort'))?params.get('sort'):'',
   page:Number.isInteger(page)&&page>0?Math.min(page,100000):1,item:Number.isInteger(item)&&item>0&&item<=1048575?item:0};
 }
 function params(s) {
  const p=new URLSearchParams();
  if(s.classes.length)p.set('classes',s.classes.join(','));
  for(const [key,value] of Object.entries(s))if(!['classes','item','page'].includes(key)&&value!==''&&!(key==='match'&&value==='any'))p.set(key,String(value));
  if(s.page>1)p.set('page',s.page); if(s.item)p.set('item',s.item); return p;
 }
 function quality(i) { return i.id<800000?Math.floor(i.id/200000):null; }
 function slotMask(slot) { if(slot==='')return 0; const n=Number(slot); return (1<<n)|(n===1?1<<4:n===9?1<<10:n===15?1<<16:0); }
 function kind(i) {return i.bagslots?'bag':i.slots?'gear':/^(Spell|Tome)(:| of )/i.test(i.name)?'spell':'material';}
 function rate(i,s){
  if(s.dragon)return i.dragon_rates?.[s.dragon];
  return i.zone_rates?.[s.zone] ?? i.best_rate;
 }
 function filter(items,s) {
  const mask=s.classes.reduce((v,n)=>v|(1<<(n-1)),0),q=s.q.trim().toLowerCase(),slot=slotMask(s.slot);
  const rows=items.filter(i=>(!mask||(s.match==='all'?(i.classes&mask)===mask:!!(i.classes&mask)))&&
   (!q||i.name.toLowerCase().includes(q)||String(i.id)===q)&&(!s.level||i.reqlevel<=s.level)&&
   (!s.stat||i[s.stat]>0)&&
   (['bag','spell','material'].includes(s.slot)?kind(i)===s.slot:!slot||!!(i.slots&slot))&&
   (!s.dragon||rate(i,s)>0)&&(!s.zone||i.zones.includes(s.zone))&&
   (s.quality===''||quality(i)===Number(s.quality)));
  const order=s.sort||s.stat||'name';
  const metric=i=>order==='ratio'?(i.delay>0?i.damage/i.delay:0):order==='rate'?rate(i,s):i[order]||0;
  rows.sort((a,b)=>(order==='name'?0:metric(b)-metric(a))||a.name.localeCompare(b.name)||a.id-b.id);
  return rows;
 }
 function slotNames(i){return i.bagslots?`${i.bagslots}-slot bag`:[...new Set(Object.entries(slots).filter(([bit])=>i.slots&(1<<Number(bit))).map(([,name])=>name))].join(', ')||'No equipment slot';}
 function classNames(mask){return classes.filter((_,i)=>mask&(1<<i)).join(', ')||'No listed class';}
 function percent(value){return value>0&&value<.01?'<0.01%':`${value.toFixed(2).replace(/\.00$/,'')}%`;}
 function npcClass(id){
  if(!id)return '—';
  if(id>=20&&id<=35)return classes[id-20]+' trainer';
  const roles={40:'Banker',41:'Merchant',59:'Discord merchant',60:'Adventure recruiter',
   61:'Adventure merchant',62:'Treasure',63:'Tribute master',64:'Guild tribute master',
   66:'Guild banker',67:"Norrath’s Keepers merchant",68:'Dark Reign merchant',
   69:'Fellowship master',70:'Alternate currency merchant',71:'Mercenary liaison'};
  return classes[id-1]||roles[id]||'—';
 }
 function groupSources(sources,filters){
  const zones=new Map();
  for(const source of sources){
   const {zone,zone_name,npc,npc_class,level,rate}=source;
   if(!zones.has(zone))zones.set(zone,{name:zone_name,rows:new Map(),preferred:zone===filters.zone});
   const group=zones.get(zone),key=JSON.stringify([npc,npc_class]);
   if(!group.rows.has(key)){
    group.rows.set(key,{npc,role:npcClass(npc_class),level:[...level],rate:[...rate],variants:[]});
   }
   const row=group.rows.get(key);
   row.level[0]=Math.min(row.level[0],level[0]);
   row.level[1]=Math.max(row.level[1],level[1]);
   row.rate[0]=Math.min(row.rate[0],rate[0]);
   row.rate[1]=Math.max(row.rate[1],rate[1]);
   row.variants.push(source);
   if(String(source.npc_id)===filters.dragon)group.preferred=row.preferred=true;
  }
  const preferred=(a,b)=>Number(!!b.preferred)-Number(!!a.preferred);
  return [...zones.values()].sort((a,b)=>preferred(a,b)||a.name.localeCompare(b.name)).map(group=>({
   name:group.name,
   rows:[...group.rows.values()].sort((a,b)=>preferred(a,b)||b.rate[1]-a.rate[1]||a.npc.localeCompare(b.npc)||a.role.localeCompare(b.role))
  }));
 }
 const api={classes,slots,stats,statGroups,supportedStats,state,params,filter,quality,slotNames,classNames,percent,kind,rate,groupSources};
 if(typeof module==='object'&&module.exports)module.exports=api; else root.NightcapLoot=api;
})(typeof window==='undefined'?globalThis:window);
