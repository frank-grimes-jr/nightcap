'use strict';
// A route is usable when its components and at least one station are reachable.
// Resolve from known supplies outward. A reversible combine cannot prove its own supply.
const NightcapCrafting = (() => {
  const cached=new WeakMap();
  function planner(catalog){
    if(cached.has(catalog))return cached.get(catalog);
    const {db,tables}=catalog;
    const costs=new Map(), paths=new Map();
    const cost=id=>costs.get(id)??Infinity;
    const needsKit=r=>r.kits?.length&&!Object.keys(r.places||{}).length;
    function offer(id,route){
      if(!paths.has(id))paths.set(id,[]);
      paths.get(id).push(route);
    }
    for(const x of db.item){
      if(x.vendors?.length||x.farm?.length||x.gather?.length||x.zones?.length)costs.set(x.id,0);
      for(const [id,inputs] of x.casts||[])offer(x.id,{key:'s'+id,spell:tables.spell.get(id),inputs,yield:1});
    }
    for(const r of db.recipe){
      const route={key:'r'+r.id,recipe:r,inputs:r.inputs};
      if(needsKit(r))route.kits=r.kits;
      for(const [id,n] of r.outputs)offer(id,{...route,yield:n});
    }
    const rank=route=>1+Math.max(0,...route.inputs.map(([id])=>cost(id)),
      route.kits?Math.min(...route.kits.map(cost)):0);
    let changed=true;
    while(changed){
      changed=false;
      for(const [id,routes] of paths){
        if(cost(id)<=1)continue;
        const best=Math.min(...routes.map(rank));
        if(best<cost(id)){costs.set(id,best);changed=true;}
      }
    }
    for(const routes of paths.values()){
      for(const route of routes){
        route.depth=rank(route);
        if(route.kits)route.kit=route.kits.slice().sort((a,b)=>cost(a)-cost(b))[0];
      }
      routes.sort((a,b)=>a.depth-b.depth||Number(!!b.spell)-Number(!!a.spell));
    }

    function plan(id,choices=new Map(),forced=null){
      const totals=new Map(), surplus=new Map(), tools=new Map();
      let count=0,missing=0;
      function visit(id,amount,path,ancestors,tool=false){
        const item=tables.item.get(id);
        const node={path,item,amount,tool,children:[],direct:cost(id)===0};
        if(++count>500||ancestors.size>20){node.issue='Tree limit reached';missing++;return node;}
        const routes=paths.get(id)||[];
        node.routes=routes;
        const first=path==='root';
        const chosen=first&&forced?'r'+forced:choices.get(path);
        // Prefer direct supplies for purchasable subparts. Offer their recipes inline.
        const selected=routes.find(r=>r.key===chosen);
        const route=selected||(!node.direct||first&&chosen!=='supply'&&routes[0]?.depth<Infinity?routes[0]:null);
        if(ancestors.has(id)&&!node.direct){node.issue='Needs an earlier ingredient';missing++;return node;}
        const available=tool?tools:surplus;
        const used=Math.min(amount,available.get(id)||0);
        if(tool)tools.set(id,Math.max(amount,available.get(id)||0));
        else surplus.set(id,(surplus.get(id)||0)-used);
        node.reused=used;
        if(used===amount)return node;
        if(!route||ancestors.has(id)){
          if(!node.direct){node.issue='No indexed source';missing++;}
          const key=(tool?'tool':'part')+id;
          const prior=totals.get(key)?.amount||0;
          totals.set(key,{...node,amount:prior+amount-used});
          return node;
        }
        node.route=route;
        node.runs=Math.ceil((amount-used)/route.yield);
        const extra=node.runs*route.yield-(amount-used);
        if(extra&&!tool)surplus.set(id,extra);
        const chain=new Set(ancestors).add(id);
        function child(key,n,keep){
          if(n>0&&count<=500)node.children.push(visit(key,n,path+'/'+route.key+'/'+key+(keep?'t':''),chain,keep));
        }
        if(route.kit)child(route.kit,1,true);
        for(const [key,n] of route.inputs){
          const keep=route.recipe?.returns?.find(([k])=>k===key)?.[1]||0;
          child(key,(n-keep)*node.runs,false);
          child(key,keep,true);
        }
        return node;
      }
      const tree=visit(id,1,'root',new Set());
      return {tree,totals:[...totals.values()],missing,count};
    }
    plan.reachable=id=>Number.isFinite(cost(id));
    cached.set(catalog,plan);
    return plan;
  }
  function matches(catalog,item,quality=0){
    const sockets=item.sockets||[], slots=NightcapLibrary.positions(item);
    const groups=[];
    function fits(row,type){
      const table=catalog.db.rewardFits;
      // A previous-generation reader only supplies the published family rules.
      if(!table)return row.source.hunt||row.source.fit?.some(slot=>slots.includes(slot));
      const variant=row.variants?.[quality]||row;
      const [mask,positions,classes]=table[variant.source.id]||[];
      return !!((mask & (1<<(type-1))) && (positions & item.slots) &&
        (!item.classes || (classes & item.classes)));
    }
    const armor=slots.some(s=>['Head','Arms','Hands','Chest','Legs','Feet'].includes(s));
    function add(type,title,rows,href){
      if(sockets.includes(type)&&rows.length)groups.push({type,title,rows,href});
    }
    const families=catalog.families;
    add(7,'Gems',families.filter(v=>v.gem&&fits(v,7)),'type-7-augments.html');
    add(22,'Raid trophies',families.filter(v=>v.trophy&&fits(v,22)),'raid-trophies.html');
    if(armor)add(22,'Zone Hunt',families.filter(v=>v.source.hunt&&fits(v,22)),'zone-hunt.html');
    if(sockets.includes(7)){
      const extras=catalog.db.item.filter(x=>x.augment&64&&x.slots&item.slots&&
        (!x.classes||!item.classes||x.classes&item.classes)&&planner(catalog).reachable(x.id)&&!catalog.hasPage('item-'+x.id));
      add(7,'Other augments',extras.map(x=>({title:x.name,href:NightcapLibrary.path('item',x.id),source:x})),'augments.html');
    }
    if(sockets.includes(21)){
      const designs=(catalog.db.ornaments||[]).filter(([,name,mask])=>mask&item.slots);
      add(21,'Ornaments',designs.map(([id,title])=>({title,source:{id}})),'ornaments.html');
    }
    return groups;
  }

  let view;
  function display(parent,catalog,item,forced,ui){
    // Keep alternate routes, shopping mode and filters on a scheduled update.
    if(view?.id!==item.id||view.forced!==forced){
      view={id:item.id,forced,choices:new Map(),shopping:false,filter:'',quality:0};
    }
    const state=view;
    const {element:el,link,record}=ui;
    const {db,tables}=catalog;
    const api=NightcapLibrary;
    const div=style=>el('div',undefined,style);
    function button(label,action){
      const b=el('button',label);
      b.type='button';
      b.addEventListener('click',action);
      return b;
    }
    function zone(k){
      if(!k)return 'Any zone';
      const label=db.zones[k]||k;
      return catalog.hasPage('zone-'+k)?link('zone-'+k+'.html',label):label;
    }
    function sources(owner,x){
      // Keep long merchant and spawn lists out of the DOM until requested.
      const spots=[];
      for(const id of x.vendors||[]){
        for(const area of tables.npc.get(id).zones)spots.push(['Buy',id,area]);
      }
      for(const [id,area] of x.farm||[])spots.push(['Farm',id,area]);
      for(const [how,area] of x.gather||[])spots.push([how,0,area]);
      if(!x.farm&&x.zones)for(const area of x.zones)spots.push(['Loot',0,area]);
      if(!spots.length)return;
      const seen=new Set(), shown=new Set(), more=[];
      function entry([how,id,area]){
        const part=el('span',undefined,'supply');
        part.append(el('b',how+' '));
        if(id)part.append(record('npc',tables.npc.get(id)),' · ');
        if(how==='Loot')part.append(link('loot-finder.html?item='+x.id,db.zones[area]||area));
        else part.append(zone(area));
        return part;
      }
      for(const spot of spots){
        const [how,id,area]=spot;
        const key=[how,tables.npc.get(id)?.name,area].join('|');
        if(seen.has(key))continue;
        seen.add(key);
        if(shown.has(how))more.push(spot);
        else {owner.append(entry(spot));shown.add(how);}
      }
      if(more.length){
        const fold=el('details',undefined,'more-sources');
        fold.append(el('summary','+'+more.length+' sources'));
        fold.addEventListener('toggle',()=>{
          if(!fold.open||fold.children.length>1)return;
          const box=div('source-list');
          if(more.length>10){
            const filter=el('input');
            filter.type='search';filter.placeholder='Filter by zone or NPC';
            filter.setAttribute('aria-label','Filter sources of '+x.name);
            filter.addEventListener('input',()=>{
              for(const row of box.children)row.hidden=!row.textContent.toLowerCase().includes(filter.value.toLowerCase());
            });
            fold.append(filter);
          }
          for(const spot of more)box.append(entry(spot));
          fold.append(box);
        });
        owner.append(fold);
      }
    }

    const choices=state.choices, plan=planner(catalog);
    const shell=div('craft-layout'), left=el('section',undefined,'craft-main');
    const groups=matches(catalog,item);
    shell.append(left);
    parent.append(shell);
    const heading=div('craft-heading'), tree=div('craft-tree');
    left.append(heading,tree);
    const craft=forced||catalog.output.has(item.id)||item.casts;
    heading.append(el('h2',craft?'Crafting tree':'Sources'));
    let shopping=state.shopping;
    const toggle=button('Shopping list',()=>{state.shopping=shopping=!shopping;draw();});
    if(craft)heading.append(toggle);
    if(groups.length)heading.append(link('#fits','Augments ↓'));
    function station(container,r){
      const entries=Object.entries(r.places||{});
      if(entries.length){
        entries.forEach(([i,zones],n)=>{
          if(n)container.append(' or ');
          container.append(r.stations[i]);
          if(zones.length<=2)zones.forEach((z,m)=>container.append(m?', ':' · ',zone(z)));
        });
      }else container.append(r.stations.join(' or '));
    }
    function describe(row,node){
      const {recipe:r,spell:s,yield:batch}=node.route;
      const detail=el('span',undefined,'combine');
      if(s){
        detail.append('Cast ',record('spell',s),' · '+s.levels.map(([i,n])=>api.classes[i-1]+' '+n).join(' / '));
        if(s.name.startsWith('Imbue '))detail.append(' · check deity');
      }else{
        detail.append(link(api.path('recipe',r.id),r.skill+' '+r.trivial+(r.name.includes('(Kunark)')?' · Kunark':'')));
        if(r.required)detail.append(' · skill '+r.required+' required');
        if(r.learn)detail.append(' · must learn');
        if(r.stations.length){detail.append(' · ');station(detail,r);}
      }
      if(node.runs>1||batch>1)detail.append(' · '+node.runs+(s?' casts':node.runs===1?' combine':' combines')+(batch>1?' → '+batch*node.runs+' total':''));
      row.append(detail);
    }
    function alternatives(row,node){
      if(node.routes.length+Number(node.direct)<2||node.path==='root'&&forced)return;
      const menu=el('select',undefined,'choose-route');
      menu.setAttribute('aria-label','Source for '+node.item.name);
      function option(value,label){
        const opt=el('option',label);
        opt.value=value;opt.selected=value===(node.route?.key||'supply');
        menu.append(opt);
      }
      if(node.direct)option('supply','Use listed sources');
      for(const route of node.routes){
        const r=route.recipe;
        const names=route.inputs.map(([id])=>tables.item.get(id).name);
        const label=r?'#'+r.id+' · '+names.join(' + '):route.spell.name;
        option(route.key,label+(route.depth===Infinity?' (incomplete)':''));
      }
      const wrap=el('label',String(menu.children.length)+' routes', 'route-picker');
      wrap.append(menu);row.append(wrap);
      menu.addEventListener('change',()=>{
        choices.set(node.path,menu.value);
        draw(node.path);
      });
    }
    function branch(box,node,flat=false){
      const block=div('craft-part'), row=div('craft-line');
      box.append(block);
      block.append(row);
      const root=node.path==='root'&&!flat;
      if(!root){
        const name=link(api.path('item',node.item.id),node.amount+' × '+node.item.name);
        name.className='part-name';row.append(name);
        if(node.tool)row.append(el('span','Reusable','keep'));
        if(!flat&&node.reused){
          row.append(el('span',node.tool?'Already listed':node.reused+' from earlier batch','keep'));
          if(node.reused===node.amount)return;
        }
      }
      if(node.issue)row.append(el('span',node.issue,'missing'));
      if(!flat&&!node.issue){
        alternatives(row,node);
        if(node.route)describe(row,node);
      }
      if(!node.route||node.direct)sources(row,node.item);
      if(node.children.length&&!flat){
        const next=div('craft-branches');
        block.append(next);
        for(const child of node.children)branch(next,child);
      }
      if(node.path===focusPath)row.querySelector('select')?.focus({preventScroll:true});
    }
    let focusPath;
    function draw(focus){
      focusPath=focus;
      const data=plan(item.id,choices,forced);
      tree.replaceChildren();
      toggle.textContent=shopping?'Crafting tree':'Shopping list';
      heading.firstChild.textContent=shopping?'Shopping list':craft?'Crafting tree':'Sources';
      if(craft){
        const note=el('div',shopping?'Reusable tools count once. Assumes successful combines.':'Trivial skills shown. Assumes successful combines.','craft-note');
        if(data.missing)note.append(el('b',' Some sources are unknown.','missing'));
        tree.append(note);
      }
      if(shopping){
        for(const n of data.totals.sort((a,b)=>Number(a.tool)-Number(b.tool)||a.item.name.localeCompare(b.item.name)))branch(tree,n,true);
      }else branch(tree,data.tree);
    }
    draw();
    if(!groups.length)return;
    shell.classList.add('with-fits');
    const right=el('section',undefined,'fits');
    right.id='fits';
    shell.append(right);
    const head=div('craft-heading');
    head.append(el('h2','Compatible augments'),link('augments.html','Upgrade guide'));
    right.append(head);
    if(item.grade==='Mastercrafted'&&groups.some(g=>g.title==='Gems')){
      const note=div('peak-rule');
      const robe=/^(Fulvous|Serene|Neriad.s) Woven Platinum Robe/.test(item.name);
      note.append(link('cultural-armor.html#kunark-cultural','Peak bonus'),
        ' · At 60 in Kunark, pair a Prismatic Dragonstone here with a Peak trophy in your chest for '+
        (robe?'125 HP, 2 AC and 130 mana':'25 HP, 2 AC and '+(item.mana?'20 mana':'4 ATK'))+'.');
      right.append(note);
    }
    const filter=el('input');
    filter.type='search';
    filter.placeholder='Filter by name, stat or source';
    filter.setAttribute('aria-label','Filter compatible augments');
    const tier=el('select');
    tier.setAttribute('aria-label','Augment quality');
    for(const label of ['Original / Base','Polished','Exalted','Ascended / Ascension'])tier.append(el('option',label));
    tier.selectedIndex=state.quality;
    filter.value=state.filter;
    const line=div('fits-controls');
    line.append(filter,tier);
    right.append(line);
    const results=div('fit-results');
    right.append(results);
    function option(row){
      const v=row.variants?.[tier.selectedIndex]||row;
      const {reward,hunt}=v.source;
      const name=v.title.replace(/ Ornament$/,'');
      let origin='',bonus='';
      if(reward){
        origin=(v.summary.match(/^Level \d+/)?.[0]||'')+' · '+(row.gem?'Enemy level ':'')+reward.hunting;
        bonus=reward.bonus;
      }else if(hunt){
        origin='Level '+hunt.level+' · '+hunt.zone;
        bonus=hunt.bonus;
      }else if(row.href){
        const x=v.source;
        origin=x.reqlevel?'Level '+x.reqlevel:'';
        bonus=['ac','hp','mana',...Object.keys(x.stats||{})].map(k=>[k,x[k]||x.stats?.[k]]).filter(([,value])=>value).map(([k,value])=>value+' '+api.statName(k)).join(' · ');
      }else origin='#'+v.source.id;
      return {name,origin,bonus,href:v.href,peak:name.includes('Prismatic Dragonstone')||!!row.trophy&&origin.includes('Veeshan')};
    }
    function showFits(){
      state.filter=filter.value;
      state.quality=tier.selectedIndex;
      results.replaceChildren();
      const query=filter.value.toLowerCase().trim().split(/\s+/);
      for(const group of tier.selectedIndex?matches(catalog,item,tier.selectedIndex):groups){
        const rows=group.rows.map(option).filter(x=>{
          const words=[x.name,x.origin,x.bonus,group.title,'type '+group.type].join(' ').toLowerCase();
          return query.every(w=>words.includes(w));
        });
        if(!rows.length)continue;
        if(item.grade==='Mastercrafted')rows.sort((a,b)=>Number(b.peak)-Number(a.peak));
        const title=el('h3');
        title.append(link(group.href,'Type '+group.type+' · '+group.title),el('span',String(rows.length)));
        results.append(title);
        if(group.type===21)results.append(el('div','Appearance only · Ornament Artisan, East Commonlands','craft-note'));
        const box=div('fit-list');
        let end=0;
        function render(limit){
          const chunk=rows.slice(end,end+limit);
          for(const {name,href,origin,bonus} of chunk){
            const row=div('fit-row');
            row.append(href?link(href,name):el('b',name));
            if(origin)row.append(el('span',origin));
            if(bonus)row.append(el('div',bonus));
            box.append(row);
          }
          end+=chunk.length;
          more.hidden=end>=rows.length;
          more.textContent='Show '+Math.min(20,rows.length-end)+' more';
        }
        const more=button('',()=>render(20));
        const less=button('Show fewer',()=>{box.replaceChildren();end=0;render(initial);less.hidden=true;more.focus();});
        const initial=group.type===7?4:3;
        less.hidden=true;
        more.addEventListener('click',()=>{less.hidden=false;});
        render(initial);
        results.append(box,more,less);
      }
      if(!results.children.length)results.append(el('p','No matches. Try a different name or stat.'));
    }
    filter.addEventListener('input',showFits);
    tier.addEventListener('change',showFits);
    showFits();
  }
  return {planner,matches,display};
})();
