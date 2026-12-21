'use strict';
(() => {
  const one = id => document.querySelector('#'+id);
  const list = one('search-results');
  if (!list) return;
  const api=NightcapLibrary, status=one('search-status'), input=one('wiki-search');
  let params, q, kind, id, filters, generation=0;
  function element(tag,text,style){
    const el=document.createElement(tag);
    if(text!==undefined)el.textContent=text;
    if(style)el.className=style;
    return el;
  }
  function link(href,text){
    const a=element('a',text);
    a.href=href;
    return a;
  }
  function url(values){
    const p=new URLSearchParams();
    for(const [name,value] of Object.entries(values))if(value)p.set(name,value);
    return 'search.html?'+p;
  }
  function record(kind,obj){
    return link(api.path(kind,obj.id),obj.name);
  }
  function related(parent,label,kind,objects,source=parent.dataset.id){
    if(!objects?.length)return;
    const row=element('div',undefined,'related-results');
    row.append(element('b',label));
    for(const obj of objects.slice(0,8))row.append(record(kind,obj));
    if(objects.length>8)row.append(link(url({kind,related:label==='Stock'?'vendor':label==='Ingredient in'?'ingredient':label==='Merchants'?'merchants':label==='Scrolls and tomes'?'scroll':'output',source}),'All '+objects.length));
    parent.append(row);
  }
  function recipe(parent,r,catalog,showParts=false){
    const el=element('div',undefined,'recipe-info');
    el.append(link(api.path('recipe',r.id),r.skill+' · Recipe '+r.id+' · Trivial '+r.trivial));
    if(r.required||r.learn)el.append(element('p',[r.required?'Required skill '+r.required:'',r.learn?'Learning restrictions apply':''].filter(Boolean).join(' · ')));
    if(r.stations.length)el.append(element('p',r.stations.join(' or ')));
    for(const [label,parts] of [['Combine',r.inputs],['Produces',r.outputs]]){
      const line=element('p');
      line.append(element('b',label+'  '));
      parts.forEach(([key,count],i)=>{
        const x=catalog.tables.item.get(key);
        line.append((i?' · ':'')+count+' × ',record('item',x));
        if(x.faith)line.append(' ('+x.faith+')');
      });
      el.append(line);
    }
    parent.append(el);
    if(showParts){
      for(const [key] of r.inputs){
        const supplies=(catalog.output.get(key)||[]).filter(other=>other!==r);
        const kunark=supplies.find(other=>other.id>=31500&&other.id<31514);
        if(kunark){
          parent.append(element('b','Make '+catalog.tables.item.get(key).name));
          recipe(parent,kunark,catalog);
        }else if(supplies.length)related(parent,'Make '+catalog.tables.item.get(key).name,'recipe',supplies,key);
      }
    }
  }
  function show(recordRow,catalog){
    const {title,href,kind,source:x,summary,variants}=recordRow;
    const li=element('li');
    li.append(link(href,title));
    if(summary)li.append(element('small',summary));
    li.append(element('span',api.labels[kind]+(x?.id?' · #'+x.id:''),'record-meta'));
    if(variants){
      const line=element('div',undefined,'variants');
      if(x.reward)line.append(element('b',x.reward.fit+' · '+(recordRow.gem?'Enemy level ':'')+x.reward.hunting));
      else line.append('Compare ');
      for(const other of variants){
        const tier=other.title.match(/\(([^)]+)\)$/)?.[1]||(/base/i.test(other.summary)?'Base':'Original');
        if(x.reward){
          const values=element('div',undefined,'tier-values');
          values.append(link(other.href,other.source.reward.tier),element('span',other.source.reward.bonus));
          line.append(values);
        }else line.append(link(other.href,tier));
      }
      li.append(line);
    }
    if(!x||x.article)return li;
    li.dataset.id=String(x.id);
    const {tables,ingredient,output,stock,scroll}=catalog;
    if(kind==='item'){
      const stats=['ac','hp','mana','damage','delay'].filter(k=>x[k]).map(k=>x[k]+' '+k.toUpperCase());
      for(const [name,value] of Object.entries(x.stats||{}))stats.push(value+' '+api.statName(name));
      if(stats.length)li.append(element('p',stats.join(' · ')));
      if(x.classes&&x.classes!==65535)li.append(element('p',api.classList(x).join(', ')));
      if(x.sockets?.length){
        const row=element('p','Sockets  ');
        for(const type of x.sockets){
          const target=type===7?url({kind:'item',gem:1,slot:api.positions(x)[0]}):type===22?'raid-trophies.html':[20,21].includes(type)?'ornaments.html':'equipment.html';
          row.append(link(target,'Type '+type),'  ');
        }
        li.append(row);
      }
      if(x.grade)li.append(link('cultural-armor.html#cultural-sets','Deity bonuses and armor progression'));
      if(x.drops)li.append(link('loot-finder.html?item='+x.id,'NPC drops, locations and chances'));
      if(x.spell)related(li,'Teaches','spell',[tables.spell.get(x.spell)]);
      const crafts=output.get(x.id)||[];
      for(const r of crafts.slice(0,3))recipe(li,r,catalog,!!id);
      if(crafts.length>3)related(li,'Recipes','recipe',crafts);
      related(li,'Ingredient in','recipe',ingredient.get(x.id));
      related(li,'Merchants','npc',(x.vendors||[]).map(n=>tables.npc.get(n)));
    }else if(kind==='recipe'){
      recipe(li,x,catalog,!!id);
    }else if(kind==='npc'){
      if(x.dragon)li.append(link('loot-finder.html?dragon='+x.id,'Dragon drops and chances'));
      for(const zone of x.zones){
        if(catalog.hasPage('zone-'+zone))li.append(link('zone-'+zone+'.html',catalog.db.zones[zone]+' guide'));
      }
      related(li,'Stock','item',stock.get(x.id));
      if(catalog.search(x.name,{kind:'mechanic'}).length)li.append(link(url({kind:'mechanic',q:x.name}),'Find related guides'));
    }else if(kind==='spell'){
      li.append(element('p','Base cost '+x.mana+' mana · '+x.cast/1000+' s cast · '+x.reuse/1000+' s reuse · '+x.distance+' range'));
      related(li,'Scrolls and tomes','item',scroll.get(x.id));
      li.append(link('spells.html','Scribing and class restrictions'));
    }
    return li;
  }

  const kinds=one('kinds'), pager=one('pager'), info=one('freshness');

  function select(key,label,values,display={}){
    const node=element('label',label), menu=element('select');
    menu.name=key;
    for(const name of ['',...new Set(values)]){
      const option=element('option',key==='grade'&&name==='All'?'All cultural grades':display[name]||name||'Any');
      option.value=name;
      if(params.get(key)===name)option.selected=true;
      menu.append(option);
    }
    filters[key]=menu.value;
    menu.addEventListener('change',()=>visit(url({...filters,q,[key]:menu.value,id:''})));
    node.append(menu);
    one('filters').append(node);
  }
  function controls(catalog){
    if(!kinds)return;
    for(const [k,label] of Object.entries({'':'All',...api.labels})){
      const a=link(url({kind:k,q}),label);
      if(k===kind)a.setAttribute('aria-current','page');
      kinds.append(a);
    }
    if(filters.gem)one('filters').append(link(url({kind,q}),'Type 7 gems ×'));
    if(kind==='item'||kind==='spell')select('class','Class',kind==='item'?api.classes.slice(0,16):api.classes);
    if(kind==='item'){
      select('slot','Position',api.slots);
      select('grade','Cultural grade',['All','Basic','Imbued','Mastercrafted']);
      select('faith','Deity',(catalog.db?.item||[]).map(x=>x.faith).filter(Boolean).sort());
    }
    if(kind==='npc'&&catalog.db){
      const zones=catalog.db.zones;
      select('zone','Zone',[...new Set(catalog.db.npc.flatMap(n=>n.zones))]
        .sort((a,b)=>zones[a].localeCompare(zones[b])),zones);
    }
    if(kind==='recipe')select('skill','Tradeskill',(catalog.db?.recipe||[]).map(x=>x.skill).sort());
    if(kind||q||id)one('filters').append(link('search.html','Clear search'));
    info.className='';
    if(catalog.db){
      const age=Date.now()-Date.parse(catalog.db.captured);
      const format=stamp=>new Date(stamp).toLocaleString();
      info.textContent='Game data · '+format(catalog.db.captured)+'    •    Loot · '+format(catalog.db.lootCaptured);
      if(age>45*60*1000){info.className='warning';info.textContent+=' · Refresh overdue. Showing the last available data.';}
      if(!catalog.guides)info.textContent+=' · Guide search unavailable.';
    }else{
      info.className='warning';
      info.textContent='Game data is unavailable. You can still search guides and published rewards.';
    }
  }
  async function run(){
    const current=++generation;
    params=new URLSearchParams(location.search);
    q=(params.get('q')||'').trim().slice(0,160);
    kind=Object.hasOwn(api.labels,params.get('kind'))?params.get('kind'):'';
    id=/^[1-9]\d{0,7}$/.test(params.get('id'))?params.get('id'):'';
    filters={kind,id,gem:kind==='item'&&params.get('gem')==='1'?'1':''};
    input.value=q;
    if(kinds)for(const el of [kinds,one('filters'),list,pager])el.replaceChildren();
    status.textContent='Searching…';
    const catalog=await api.load();
    if(current!==generation)return;
    controls(catalog);
    if(!kind&&!q&&!id){status.textContent='Choose a category or enter a search above.';return;}
    const rel=params.get('related'), source=Number(params.get('source'));
    let rows=catalog.search(q||id,filters);
    if(source&&rel){
      const rels=rel==='vendor'?catalog.stock:rel==='ingredient'?catalog.ingredient:rel==='scroll'?catalog.scroll:catalog.output;
      const allowed=new Set(rel==='merchants'?(catalog.tables.item?.get(source)?.vendors||[]).map(n=>catalog.tables.npc.get(n)):rels.get(source)||[]);
      rows=rows.filter(r=>allowed.has(r.source));
    }
    const size=20;
    const page=Math.max(1,Math.min(Math.ceil(rows.length/size),Number.parseInt(params.get('page'),10)||1));
    const start=(page-1)*size;
    status.textContent=rows.length===1?'1 result':rows.length?(start+1)+'–'+Math.min(start+size,rows.length)+' of '+rows.length+' results':
      'No results. Try a shorter name, a different category or fewer filters.';
    if(pager&&rows.length>size){
      for(const [offset,label] of [[-1,'← Previous'],[1,'Next →']]){
        if(page+offset>=1&&(page+offset-1)*size<rows.length){
          const target=new URLSearchParams(params);
          target.set('page',String(page+offset));
          pager.append(link('search.html?'+target,label));
        }
      }
    }
    for(const row of rows.slice(start,start+size))list.append(show(row,catalog));
  }
  function render(){
    run().catch(()=>{status.textContent='Search could not load. Retry or browse the system guides.';});
  }
  function visit(href){
    history.pushState(null,'',href);
    render();
    window.scrollTo(0,0);
  }
  if(kinds){
    // Keep the index in memory for filters, detail links, pagination and Back.
    window.addEventListener('popstate',render);
    for(const owner of [list,pager,one('library')]){
      owner.addEventListener('click',event=>{
        if(event.defaultPrevented||event.button!==0||event.metaKey||event.ctrlKey||event.shiftKey||event.altKey)return;
        const a=event.target.closest('a[href^="search.html"]');
        if(!a)return;
        event.preventDefault();
        visit(a.href);
      });
    }
    input.form.addEventListener('submit',event=>{
      event.preventDefault();
      visit(url({...filters,id:'',q:input.value.trim()}));
    });
  }
  render();
})();
