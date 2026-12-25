'use strict';
// One ranker for the search page and the keyboard dialog. Nothing typed here
// reaches MariaDB. Build postings only when someone opens search.
const NightcapLibrary = (() => {
  const classes = ['Warrior','Cleric','Paladin','Ranger','Shadow Knight','Druid','Monk','Bard',
    'Rogue','Shaman','Necromancer','Wizard','Magician','Enchanter','Beastlord','Berserker','Cairnwright'];
  const slots = ['Charm','Ear','Head','Face','Ear','Neck','Shoulders','Arms','Back','Wrist','Wrist',
    'Range','Hands','Primary','Secondary','Finger','Finger','Chest','Legs','Feet','Waist'];
  const labels = {mechanic:'Game mechanics',item:'Items',recipe:'Recipes',npc:'NPCs',spell:'Spells',guide:'Guides'};
  const keywords = {
    'augments':['how do augments evolve','augment progression','augment system','upgrade augments','augments','type 7 vs type 22'],
    'cultural-armor':['cultural armor','cultural armor system','cultural armor sets','deity bonuses','mastercrafted armor','cultural armor progression'],
    'zone-hunt':['#zoneforge','zone hunt'], 'pets':['pets','multiple pets'],
    'multiclass':['aa','classes','multiclass'], 'classes':['extra classes','third class','choose classes','how do I add a class'],
    'alternate-advancement':['earn aa','aa at 0%','how do i earn aa','passive AA'],
    'item-training':['#itemxp','power source','train gear'], 'equipment-quality':['upgrade gear','duplicate gear','duplicate items'],
    'personal-progression':['how do i get to kunark','unlock kunark','level 50','road to kunark'],
    'dungeon-modes':['raid vs grind','raid or grind','dungeon modes'],
    'getting-started':['where do i start','join','getting started'], 'recall':['get back to the tunnel','return to tunnel','recall'],
    'inventory':['sell junk','sell all','sale satchel'], 'recent-changes':['fixes','latest changes','patch notes','what changed'],
    'systems':['what is different','game systems'], 'raid-trophies':['upgrade a trophy','raid trophies','type 22 chest'],
    'type-7-augments':['type 7','type 7 gems','type 7 augments','dragonstones']
  };
  const names = {wisdom:'wis',strength:'str',dexterity:'dex',intelligence:'int',stamina:'sta',agility:'agi',charisma:'cha',augs:'augment',aug:'augment',augments:'augment',augmentation:'augment',armour:'armor',
    types:'type',type7:'7',type22:'22',gems:'gem',sockets:'socket',bonuses:'bonus',deities:'deity',
    trophies:'trophy',dragonstones:'dragonstone',waistband:'waist',belt:'waist',belts:'waist',wrists:'wrist',
    rings:'ring',fingers:'finger',ears:'ear',recipes:'recipe',spells:'spell',classes:'class',npcs:'npc',
    upgrades:'upgrade',upgrading:'upgrade',evolves:'evolve',evolution:'evolve',evolving:'evolve',ingredients:'ingredient',
    sk:'shadow',shd:'shadow',clr:'cleric',pal:'paladin',enc:'enchanter',wiz:'wizard',mag:'magician',nec:'necromancer',
    brd:'bard',mnk:'monk',rng:'ranger',bst:'beastlord',shm:'shaman',rog:'rogue',ber:'berserker',dru:'druid',war:'warrior'};
  const noise = new Set('the is it my your for an a i can where how do does get by to from when and or about what with in on at using of which work are vs find show me please understand explain new newly implemented system'.split(' '));
  const norm = text => String(text).normalize('NFKD').replace(/[\u0300-\u036f'’\x60]/g,'').toLowerCase().replace(/[^a-z0-9#]+/g,' ').trim();
  const words = text => [...new Set(norm(text).split(' ').filter(t=>t&&!noise.has(t)).map(t=>Object.hasOwn(names,t)?names[t]:t))];
  const armorName = text => norm(text).replace(/ ascended$/,'');
  const key = text => words(text).join(' ');
  const classList = item => classes.slice(0,16).filter((_,n)=>item.classes & (1<<n));
  const positions = item => item.fit||[...new Set(slots.filter((_,n)=>item.slots & (1<<n)))];
  const path = (kind,id) => 'search.html?kind='+kind+'&id='+Number(id);
  const safe = href => /^[a-z0-9-]+\.html(#[a-zA-Z0-9_-]+)?$/.test(href);
  const stats={astr:'STR',asta:'STA',aagi:'AGI',adex:'DEX',awis:'WIS',aint:'INT',acha:'CHA',manaregen:'Mana regen',spelldmg:'Spell damage',healamt:'Healing amount',mr:'Magic resist',fr:'Fire resist',cr:'Cold resist',pr:'Poison resist',dr:'Disease resist'};
  const statName = k => stats[k]||(k.startsWith('heroic_')?'Heroic '+k.slice(7).toUpperCase():k.toUpperCase());
  const categories = ['item','recipe','npc','spell'];
  function create(articles, db) {
    const rows=[], postings=new Map(), exact=new Map(), tables={}, output=new Map(), ingredient=new Map(), stock=new Map(), scroll=new Map();
    const track = (map,k,v) => { if(!map.has(k))map.set(k,[]); map.get(k).push(v); };
    const add = (kind,title,href,summary,meta,source,aliases=[]) => {
      const row={kind,title,href,summary,source,head:key(title),aliases:aliases.map(key).filter(Boolean)};
      rows.push(row);
      for(const t of words([title,summary,meta,...aliases].join(' ')))track(postings,t,row);
      if(source?.id)track(exact,String(source.id),row);
      return row;
    };
    const families=new Map(), supplies=new Map(), summons=new Map();
    const fits={ears:'Ear',fingers:'Finger',wrists:'Wrist'};
    for(const a of articles){
      const id=/^item-(\d+)$/.exec(a.slug)?.[1];
      const kind=id?'item':(a.slug.startsWith('zone-')&&a.slug!=='zone-hunt')||['index','recent-changes','about','unreleased'].includes(a.slug)?'guide':'mechanic';
      if(!safe(a.slug+'.html'))continue;
      const gem=a.reward?.socket===7;
      const fit=a.reward?norm(a.reward.fit).split(' ').map(t=>fits[t]||t[0].toUpperCase()+t.slice(1)).filter(s=>slots.includes(s)):null;
      const row=add(kind,a.title,a.slug+'.html',a.summary,
        [a.text,a.reward?.hunting,...(a.keywords||[])].join(' '),id?{id:Number(id),article:true,fit,reward:a.reward,hunt:a.hunt}:null,keywords[a.slug]||[]);
      if(id){
        const family=a.title.replace(/ \((?:Polished|Exalted|Ascension|Ascended)\)$/,'');
        track(families,a.reward?.family||family,row);
        row.family=family;
        row.gem=gem;
        row.trophy=a.reward?.socket===22;
      }
      for(const [url,title,text] of a.sections||[]){
        if(!safe(url))continue;
        add('mechanic',title,url,text,a.title,null);
      }
    }
    for(const family of families.values())if(family.length===4)for(const row of family)row.variants=family;
    if(db){
      for(const k of categories)tables[k]=new Map(db[k].map(x=>[x.id,x]));
      const areas = x => x.zones.map(k=>db.zones[k]||k);
      for(const x of db.item){
        const pos=positions(x), cls=classList(x);
        const info=[x.grade,x.faith,...pos,x.reqlevel?'Level '+x.reqlevel:''].filter(Boolean);
        const tags=[...(x.zones?areas(x):[]),...cls,x.grade?'cultural armor deity':'',
          ...Object.keys(x.stats||{}).map(k=>statName(k)),
          ...(x.sockets||[]).map(n=>'socket type '+n),...['mana','hp','ac','damage'].filter(k=>x[k])];
        add('item',x.name,path('item',x.id),info.join(' · '),tags.join(' '),x);
        for(const npc of x.vendors||[])track(stock,npc,x);
        if(x.spell)track(scroll,x.spell,x);
        for(const id of new Set((x.farm||[]).map(([id])=>id)))track(supplies,id,x);
        for(const [id] of x.casts||[])track(summons,id,x);
      }
      for(const x of db.recipe){
        const products=x.outputs.map(([id])=>tables.item.get(id));
        const parts=x.inputs.map(([id])=>tables.item.get(id).name);
        const faith=products.find(v=>v.faith)?.faith;
        const hint=[x.skill,'Trivial '+x.trivial,faith].filter(Boolean).join(' · ');
        const row=add('recipe',x.name,path('recipe',x.id),hint,
          [...parts,...products.map(v=>v.name),...x.stations].join(' '),x);
        row.ingredients=parts.map(key);
        for(const [id] of x.outputs)track(output,id,x);
        for(const [id] of x.inputs)track(ingredient,id,x);
      }
      for(const x of db.npc)add('npc',x.name,path('npc',x.id),
        'Level '+x.level+(x.high>x.level?'–'+x.high:'')+' · '+areas(x).join(', '),[...x.zones,...(stock.get(x.id)||[]).map(i=>i.name),...(supplies.get(x.id)||[]).map(i=>i.name)].join(' '),x);
      for(const x of db.spell)add('spell',x.name,path('spell',x.id),x.levels.map(([i,n])=>classes[i-1]+' '+n).join(' · '),'',x);
    }
    const guides=new Set(articles.map(a=>a.slug));
    const order = new Map(rows.map((r,i)=>[r,i]));
    function search(query='', filters={}) {
      if(/[<>]/.test(query)||query.trim()&&!norm(query))return [];
      const raw=norm(query), phrase=key(query);
      const number=raw.match(/^(?:(?:item|recipe|npc|spell|id) )?#?(\d+)$/)?.[1];
      const terms=words(query);
      const tier=terms.find(t=>['original','polished','exalted','ascended'].includes(t));
      const sets=[];
      for(const t of terms){
        if(postings.has(t))sets.push(postings.get(t));
        else if(t.length>=3){
          const matching=[];
          for(const [token,list] of postings)if(token.startsWith(t))matching.push(...list);
          sets.push([...new Set(matching)]);
        }else sets.push([]);
      }
      sets.sort((a,b)=>a.length-b.length);
      let candidates = sets[0]||rows;
      if(number&&exact.has(number))candidates=exact.get(number);
      else if(raw&&!terms.length)return [];
      else if(sets.length>1){
        const rest=sets.slice(1).map(list=>new Set(list));
        candidates=candidates.filter(r=>rest.every(s=>s.has(r)));
      }
      const picked=new Map(), matchedFamilies=new Set();
      for(const row of candidates){
        const {source:x,kind}=row;
        if(filters.kind&&kind!==filters.kind)continue;
        if(filters.gem&&!row.gem)continue;
        if(row.gem&&terms.includes('trophy')||row.trophy&&terms.includes('dragonstone'))continue;
        if(row.gem&&terms.includes('dragonstone')&&!row.head.includes('dragonstone'))continue;
        if(filters.id&&String(x?.id)!==filters.id)continue;
        if(filters.slot&&(!x||!positions(x).includes(filters.slot)))continue;
        if(filters.grade&&(filters.grade==='All'?!x?.grade:x?.grade!==filters.grade))continue;
        if(filters.faith&&x?.faith!==filters.faith)continue;
        if(filters.zone&&!x?.zones?.includes(filters.zone))continue;
        if(filters.skill&&x?.skill!==filters.skill)continue;
        if(filters.class){
          const idx=classes.indexOf(filters.class)+1;
          if(!idx||!(kind==='spell'?x.levels.some(([c])=>c===idx):kind==='item'&&x?.classes&(1<<(idx-1))))continue;
        }
        if(x?.reward&&row.variants&&!number&&!filters.id){
          if(tier&&x.reward.tier.toLowerCase()!==tier)continue;
          if(matchedFamilies.has(x.reward.family))continue;
          matchedFamilies.add(x.reward.family);
        }
        const score=!raw?0:number&&String(x?.id)===number?2000:row.aliases.includes(phrase)?1500:
          (x?.grade&&armorName(row.title)===raw?1100:norm(row.title)===raw?1000:row.head===phrase?920:row.head.startsWith(phrase)?610:row.head.includes(phrase)?430:0)+
          (row.ingredients?.includes(phrase)?390:0)+(x?.id>=31500&&x?.id<31514&&kind==='recipe'?12:0)+terms.filter(t=>row.head.split(' ').includes(t)).length*30+
          (row.href.includes('#')?-8:0)+(kind==='item'&&x?.faith&&key(x.faith)===phrase?410:0)+(kind==='mechanic'?10:0);
        const dest=kind==='mechanic'?row.href.split('#')[0]+'|'+row.head:row.href;
        if(!picked.has(dest)||picked.get(dest).score<score)picked.set(dest,{row,score});
      }
      return [...picked.values()].sort((a,b)=>b.score-a.score||order.get(a.row)-order.get(b.row)).map(x=>x.row);
    }
    return {search,db,tables,supplies,summons,families:[...families.values()].map(group=>group[0]),stock,output,ingredient,scroll,hasPage:slug=>safe(slug+'.html')&&guides.has(slug)};
  }
  const interval=15*60*1000;
  let cached, validUntil=0;
  // Keep open crafting views current. No polling on static guides. Hidden
  // tabs catch up on return and a failed fetch leaves the last tree usable.
  function watch(active,update){
    let pending=false;
    async function refresh(){
      if(document.hidden||pending||!active()||Date.now()<validUntil)return;
      pending=true;
      try{
        const before=await cached;
        const after=await load();
        if(active()&&after.db&&after.guides&&after.db.captured!==before?.db?.captured)update(after);
      }catch{
        // Network failure. The next check can retry without clearing the page.
      }finally{pending=false;}
    }
    window.setInterval(refresh,60000);
    document.addEventListener('visibilitychange',refresh);
  }
  function load(){
    if(cached&&Date.now()<validUntil)return cached;
    validUntil=Date.now()+interval;
    const read=async url=>{
      const response=await fetch(url,{cache:'no-cache',signal:typeof AbortSignal!=='undefined'&&AbortSignal.timeout?AbortSignal.timeout(15000):undefined});
      if(!response.ok)throw Error('Search index unavailable');
      return response.json();
    };
    cached=Promise.allSettled([read('search-index.json'),read('library-data/index.json')]).then(([pages,game])=>{
      const docs=Array.isArray(pages.value)?pages.value:[];
      const db=game.value;
      const valid=db?.schema===1&&categories.every(k=>Array.isArray(db[k])&&db[k].length);
      if(!docs.length&&!valid)throw Error('No index');
      if(!docs.length||!valid)validUntil=Date.now()+30000;
      try {return {...create(docs,valid?db:null),guides:!!docs.length};}
      catch(error){
        if(!docs.length)throw error;
        validUntil=Date.now()+30000;
        return {...create(docs,null),guides:true};
      }
    }).catch(error=>{cached=null;throw error});
    return cached;
  }
  return {create,load,watch,path,armorName,classes,slots,labels,positions,classList,statName};
})();
