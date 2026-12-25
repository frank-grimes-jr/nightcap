'use strict';
// The six walk-throughs and their anchors are usable without a network request.
// Only an explicit request for more recipes or sources loads the game catalog.
(() => {
  if(document.querySelector('.eq-comparison')){
    const heading=document.querySelector('.title-row');
    for(const control of document.querySelectorAll('.contents,.article-tools'))heading.append(control);
  }
  const guide=document.querySelector('.cultural-guide');
  if(!guide)return;
  const all=selector=>[...guide.querySelectorAll(selector)];
  const trades=all('[data-trade]'),examples=all('[data-examples]');
  const cards=all('[data-recipe]'),links=all('.grade-choice');
  const finder=guide.querySelector('#armor-finder');
  const api=NightcapLibrary;
  function element(tag,text,style){
    const node=document.createElement(tag);
    if(text!==undefined)node.textContent=text;
    if(style)node.className=style;
    return node;
  }
  function link(href,label){
    const a=element('a',label);
    a.href=href;
    return a;
  }
  const record=(kind,row)=>link(api.path(kind,row.id),row.name);
  function selectExample(card){
    for(const box of examples){
      box.hidden=!box.contains(card);
      trades.find(t=>t.dataset.trade===box.dataset.examples).setAttribute('aria-pressed',String(!box.hidden));
    }
    for(const panel of cards)panel.hidden=panel!==card;
    for(const a of links){
      if(a.hash==='#'+card.id)a.setAttribute('aria-current','true');
      else a.removeAttribute('aria-current');
    }
  }
  function choose(card){
    selectExample(card);
    history.replaceState(null,'','#'+card.id);
    if(window.matchMedia('(max-width: 960px)').matches){
      card.tabIndex=-1;
      card.focus({preventScroll:true});
      card.scrollIntoView({block:'nearest'});
    }
  }
  for(const t of trades)t.addEventListener('click',()=>{
    const group=examples.find(x=>x.dataset.examples===t.dataset.trade);
    const previous=examples.find(x=>!x.hidden);
    const index=[...previous.querySelectorAll('[data-recipe]')].findIndex(x=>!x.hidden);
    choose(group.querySelectorAll('[data-recipe]')[index]);
  });
  for(const a of links)a.addEventListener('click',event=>{
    if(event.ctrlKey||event.shiftKey||event.metaKey||event.altKey)return;
    event.preventDefault();
    choose(document.getElementById(a.hash.slice(1)));
  });
  guide.querySelector('.trade-switch').hidden=false;
  const builder=element('div',undefined,'recipe-browser');
  const status=element('p');
  status.setAttribute('role','status');
  const detail=element('div',undefined,'chosen-craft');
  const open=element('button','Find by class, deity or slot','book-open');
  open.type='button';
  finder.prepend(open,status,builder,detail);

  // Keep recipes with identical names distinct by testing the actual output.
  function controls(catalog,entries){
    const options=element('div',undefined,'recipe-options');
    const query=element('input');
    query.type='search';query.placeholder='Item or ingredient';
    function field(label,control){
      const wrapper=element('label',label);
      control.setAttribute('aria-label',label);
      wrapper.append(control);
      options.append(wrapper);
      return control;
    }
    function menu(label,values){
      const select=element('select');
      for(const value of ['',...values]){
        const entry=element('option',value||'Any');
        entry.value=value;
        select.append(entry);
      }
      return field(label,select);
    }
    const unique=values=>[...new Set(values)].sort();
    field('Search recipes',query);
    const cls=menu('Class',unique(entries.flatMap(e=>e.classes)));
    const faith=menu('Deity',unique(entries.map(e=>e.item.faith)));
    const slot=menu('Slot',unique(entries.flatMap(e=>e.slots)));
    const grade=menu('Grade',['Basic','Imbued','Mastercrafted']);
    const trade=menu('Trade',['Smithing','Tailoring']);
    const reset=element('button','Reset');
    reset.type='button';
    options.append(reset);
    const results=element('select');
    results.id='chosen-recipe';
    const resultField=element('label','Recipe, sorted by trivial skill');
    resultField.append(results);
    const help=element('p','A deity selection also includes unrestricted armor.','book-hint');
    builder.replaceChildren(options,help,resultField);
    function show(){
      const selected=entries.find(e=>e.recipe.id===Number(results.value));
      detail.replaceChildren();
      if(!selected)return;
      const {recipe,item,classes}=selected;
      const title=element('h3');
      title.append(record('item',item));
      const station=element('p');
      station.append(element('b',recipe.skill+' · Trivial '+recipe.trivial),' · '+recipe.stations.join(' or '));
      const info=element('p',[item.grade,item.faith,classes.join(', '),(item.ac||0)+' AC',(item.hp||0)+' HP',(item.mana||0)+' mana'].join(' · '));
      detail.append(title,info,station);
      if(Array.isArray(catalog.db.ornaments)){
        NightcapCrafting.display(detail,catalog,item,recipe.id,{element,link,record});
      }else{
        const parts=element('ul',undefined,'parts');
        for(const [id,n] of recipe.inputs){
          const row=element('li',n+' × ');
          row.append(record('item',catalog.tables.item.get(id)));
          parts.append(row);
        }
        detail.append(parts,element('p','Open an ingredient to check its recipes and merchants. Full source lists are unavailable.'));
      }
      history.replaceState(null,'','#craft-'+recipe.id);
    }
    function filter(id){
      const terms=query.value.trim().toLowerCase().split(/\s+/);
      const keep=entries.filter(e=>
        (!cls.value||e.classes.includes(cls.value))&&(!slot.value||e.slots.includes(slot.value))&&
        (!grade.value||e.item.grade===grade.value)&&(!trade.value||e.recipe.skill===trade.value)&&
        (!faith.value||e.item.faith===faith.value||e.item.faith==='Unrestricted')&&
        terms.every(t=>e.search.includes(t)));
      const nodes=document.createDocumentFragment();
      for(const {recipe,item} of keep){
        const row=element('option',recipe.trivial+' · '+recipe.name+' · '+item.faith+' · #'+recipe.id);
        row.value=String(recipe.id);
        nodes.append(row);
      }
      results.replaceChildren(nodes);
      resultField.hidden=!keep.length;
      if(!keep.length){
        detail.replaceChildren();
        history.replaceState(null,'','#recipe-book');
        status.textContent='No matching recipes. Clear a filter or try another ingredient.';
        return;
      }
      if(id)results.value=String(id);
      status.textContent=keep.length+' '+(keep.length===1?'recipe':'recipes')+' · Data from '+new Date(catalog.db.captured).toLocaleString();
      if(id&&!results.value){
        status.textContent='This recipe is unavailable. Choose another recipe below.';
        detail.replaceChildren();
        return;
      }
      show();
    }
    function start(id,saved){
      for(const field of [cls,slot,grade,trade,faith,query]){
        field.value=saved?.get(field.getAttribute('aria-label'))||'';
        if(field.selectedIndex===-1)field.value='';
      }
      filter(id);
    }
    options.addEventListener('input',()=>filter());
    reset.addEventListener('click',()=>{start();query.focus();});
    results.addEventListener('change',show);
    return start;
  }

  let request=0;
  async function browse(id,scroll=true,updated=null){
    const current=++request;
    status.textContent='Loading recipes…';
    open.disabled=true;
    if(scroll)finder.scrollIntoView({block:'start'});
    try{
      const catalog=updated||await api.load();
      if(current!==request)return;
      if(!catalog.db)throw Error('Incomplete sources');
      const entries=[];
      for(const recipe of catalog.db.recipe){
        for(const [key] of recipe.outputs){
          const item=catalog.tables.item.get(key);
          if(!item.grade)continue;
          const parts=recipe.inputs.map(([k])=>catalog.tables.item.get(k).name);
          const search=[item.name,recipe.id,item.id,recipe.skill,item.faith,...parts].join(' ').toLowerCase();
          entries.push({recipe,item,search,classes:api.classList(item),slots:api.positions(item)});
        }
      }
      if(!entries.length)throw Error('Missing armor');
      entries.sort((a,b)=>a.recipe.trivial-b.recipe.trivial||a.recipe.name.localeCompare(b.recipe.name));
      const saved=updated&&new Map([...builder.querySelectorAll('.recipe-options [aria-label]')]
        .map(el=>[el.getAttribute('aria-label'),el.value]));
      controls(catalog,entries)(id,saved);
      open.hidden=true;
      if(scroll)builder.querySelector(id?'#chosen-recipe':'input')?.focus({preventScroll:true});
    }catch(error){
      builder.replaceChildren();detail.replaceChildren();
      status.textContent='Ingredient sources are unavailable. Use the six recipes above or open the item list below.';
      open.textContent='Retry recipe search';
      open.hidden=false;
    }finally{open.disabled=false;}
  }
  open.addEventListener('click',()=>browse());
  for(const card of cards){
    card.querySelector('.full-route').addEventListener('click',event=>{
      if(event.ctrlKey||event.shiftKey||event.metaKey||event.altKey)return;
      event.preventDefault();
      browse(Number(card.dataset.recipe));
    });
  }
  function follow(initial){
    const active=cards.find(c=>location.hash==='#'+c.id);
    if(active||initial)selectExample(active||cards[0]);
    const match=/^#craft-(\d+)$/.exec(location.hash);
    if(match)browse(Number(match[1]));
    else if(location.hash==='#recipe-book'&&!open.hidden)browse();
  }
  api.watch(()=>open.hidden,updated=>{
    const id=Number(builder.querySelector('#chosen-recipe')?.value);
    browse(id,false,updated);
  });
  follow(true);
  window.addEventListener('hashchange',()=>follow(false));
})();