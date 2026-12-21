(function () {
 'use strict';
 const root=document.getElementById('loot-finder'); if(!root)return;
 const model=window.NightcapLoot, byId=id=>document.getElementById(id);
 const form=byId('loot-filters'), sort=byId('loot-sort'), moreOptions=byId('loot-more');
 const classes=['class','second','third'].map(key=>byId('loot-'+key));
 const fields={q:'query', match:'match', slot:'slot', stat:'stat', quality:'quality', level:'level', zone:'zone', sort:'sort'};
 const pageSize=20;
 let data=null, state=model.state(new URLSearchParams(location.search)), generation=0, detailController=null;
 function node(tag,text,className){const el=document.createElement(tag);if(text!==undefined)el.textContent=text;if(className)el.className=className;return el;}
 function url(value){const p=model.params(value).toString();return 'loot-finder.html'+(p?'?'+p:'');}
 function navigate(next,push=true){
  state=next;
  history[push?'pushState':'replaceState']({},'',url(state));
  sync();
  render();
  if(push&&!state.item)byId('loot-result-title').focus();
 }
 function sync(){
  classes.forEach((select,i)=>{
   select.value=state.classes[i]||'';
   select.disabled=i>state.classes.length;
   for(const option of select.options){
    option.disabled=option.value!==select.value && state.classes.includes(Number(option.value));
   }
  });
  byId('loot-match').disabled=state.classes.length<2;
  const extra=state.classes.slice(1).map(n=>model.classes[n-1]);
  if(extra.length)extra.push(state.match==='all'?'All classes':'Any class');
  if(state.level)extra.push('Level ≤ '+state.level);
  byId('loot-selection').textContent=extra.length?' · '+extra.join(' · '):'';
  sort.options[0].textContent=state.stat?'Highest '+model.stats[state.stat]:'Name';
  for(const option of sort.options){
   option.hidden=option.value==='name'?!state.stat:!!state.stat&&option.value===state.stat;
  }
  for(const [key,id] of Object.entries(fields))byId('loot-'+id).value=state[key];
  const dragon=data?.dragons?.[state.dragon];
  byId('loot-source-limit').hidden=!dragon;
  byId('loot-source-limit').querySelector('strong').textContent=dragon?dragon+' drops':'';
 }
 function showError(message){const box=byId('loot-error');box.hidden=false;box.querySelector('p').textContent=message;}
 function clearError(){byId('loot-error').hidden=true;}
 function select(event){
  if(!form.checkValidity()){form.reportValidity();return;}
  const filters={...state,page:1,item:0};
  filters.classes=classes.map(el=>Number(el.value)).filter(Boolean);
  if(event.target===classes[0]&&!classes[0].value)filters.classes=[];
  for(const [key,id] of Object.entries(fields))filters[key]=byId('loot-'+id).value;
  if(filters.classes.length<2)filters.match='any';
  if(filters.stat!==state.stat)filters.sort='';
  if(filters.zone)filters.dragon='';
  navigate(model.state(model.params(filters)),false);
 }
 form.addEventListener('submit',event=>{event.preventDefault();select(event);});
 form.addEventListener('input',select);
 sort.addEventListener('input',select);
 byId('loot-reset').addEventListener('click',()=>{
  moreOptions.open=false;
  navigate(model.state(new URLSearchParams()),false);
  byId('loot-query').focus();
 });
 byId('loot-all-sources').addEventListener('click',()=>navigate({...state,dragon:'',page:1},false));
 byId('loot-prev').addEventListener('click',()=>navigate({...state,page:state.page-1}));
 byId('loot-next').addEventListener('click',()=>navigate({...state,page:state.page+1}));
 byId('loot-back').addEventListener('click',event=>{event.preventDefault();navigate({...state,item:0});});
 function restore(){
  if(data){
   if(!Object.hasOwn(data.zones,state.zone))state.zone='';
   if(!Object.hasOwn(data.dragons||{},state.dragon)||state.zone)state.dragon='';
   if((!state.stat&&state.sort==='name')||state.stat===state.sort)state.sort='';
   if(!model.supportedStats(data).has(state.stat))state.stat='';
  }
  sync();
  render();
 }
 window.addEventListener('popstate',()=>{state=model.state(new URLSearchParams(location.search));restore();});
 byId('loot-retry').addEventListener('click',()=>load());
 function render(){
  if(!data)return;
  clearError();
  byId('loot-search-panel').hidden=!!state.item;byId('loot-detail').hidden=!state.item;
  if(state.item){renderDetail();return;}
  ++generation;if(detailController)detailController.abort();
  const rows=model.filter(data.items,state),pages=Math.max(1,Math.ceil(rows.length/pageSize));
  if(state.page>pages){state.page=pages;history.replaceState({},'',url(state));}
  byId('loot-count').textContent=`${rows.length.toLocaleString()} matching ${rows.length===1?'item':'items'}`;
  byId('loot-page').textContent=`Page ${state.page} of ${pages}`;
  root.querySelector('.loot-pagination').hidden=pages===1;
  byId('loot-prev').disabled=state.page<=1;byId('loot-next').disabled=state.page>=pages;
  const target=byId('loot-results');target.replaceChildren();target.setAttribute('aria-busy','false');
  if(!rows.length){
   target.append(node('p','No items match these filters. Clear a filter or reset the search.','notice'));
   return;
  }
  const zoneRate=state.zone&&data.zone_rates;
  const rateTitle=state.dragon?'Per kill':zoneRate?'Best in zone':state.zone?'Best overall':'Best chance';
  const table=node('table',undefined,'loot-results-table'),thead=node('thead'),head=node('tr');
  ['Item / slot',state.stat?model.stats[state.stat]:'Stats',zoneRate?'Zone':'Sources',rateTitle].forEach((label,i)=>{
   const th=node('th',label,i===3?'loot-number':'');th.scope='col';head.append(th);
  });
  thead.append(head);table.append(thead);
  const body=node('tbody');
  rows.slice((state.page-1)*pageSize,state.page*pageSize).forEach(item=>{
   const tr=node('tr'),name=node('td'),link=node('a',item.name);
   link.href=url({...state,item:item.id});
   link.addEventListener('click',event=>{
    if(event.ctrlKey||event.metaKey||event.shiftKey||event.altKey)return;
    event.preventDefault();navigate({...state,item:item.id});
   });
   name.append(link,node('small',`${model.slotNames(item)} · Level ${item.reqlevel||1} · #${item.id}`));
   const stats=node('td');
   if(state.stat)stats.append(node('strong',String(item[state.stat])));
   const summary=['ac','hp','mana'].filter(k=>item[k]&&k!==state.stat).map(k=>item[k]+' '+model.stats[k]);
   if(item.damage&&state.stat!=='damage')summary.push(item.damage+'/'+item.delay+' damage/delay');
   if(!state.stat&&summary.length<3){
    const extra=Object.keys(model.stats).filter(k=>!['ac','hp','mana','damage'].includes(k)&&item[k]>0);
    for(const k of extra.slice(0,3-summary.length))summary.push(item[k]+' '+model.stats[k]);
   }
   if(!item.slots&&!item.bagslots)summary.push(model.kind(item)==='spell'?'Spell or tome':'Other drop');
   if(summary.length)stats.append(node(state.stat?'small':'span',summary.join(' · ')));
   if(!stats.childNodes.length)stats.textContent='—';
   const sources=node('td');
   const count=item.npc_count??item.sources;
   if(zoneRate)sources.textContent=data.zones[state.zone];
   else sources.append(node('span',`${count} ${count===1?'NPC':'NPCs'}`),
                       node('small',item.zones.length===1?data.zones[item.zones[0]]:item.zones.length+' zones'));
   tr.append(name,stats,sources,node('td',model.percent(model.rate(item,state)),'loot-number'));body.append(tr);
  });
  table.append(body);target.append(table);
 }
 async function json(url,signal){const response=await fetch(url,{signal,credentials:'omit',cache:'no-cache'});if(!response.ok)throw new Error('unavailable');return response.json();}
 async function load(){
  clearError();
  byId('loot-freshness').textContent='Loading loot data…';
  try{
   const fresh=await json(root.dataset.index);
   if(fresh.schema!==1||!Array.isArray(fresh.items)||!fresh.items.length||!/^\/[a-z-]+\/[a-f0-9]{16}\/$/.test(fresh.base_url)||!Number.isFinite(Date.parse(fresh.captured_at)))throw new Error('invalid');
   data=fresh;
   const age=(Date.now()-Date.parse(data.captured_at))/60000;
   byId('loot-freshness').textContent=`${data.era_name} · ${data.items.length.toLocaleString()} items · Updated ${new Date(data.captured_at).toLocaleString()}${age>45?' · Refresh delayed. Showing the last available list.':''}`;
   const zone=byId('loot-zone');zone.replaceChildren(new Option('Any zone',''));
   Object.entries(data.zones).sort((a,b)=>a[1].localeCompare(b[1])).forEach(([key,title])=>zone.add(new Option(title,key)));
   const stat=byId('loot-stat'), supported=model.supportedStats(data);
   stat.replaceChildren(new Option('Any stat',''));
   for(const [name,group] of Object.entries(model.statGroups)){
    const options=node('optgroup');options.label=name;
    for(const [key,label] of Object.entries(group)){
     if(supported.has(key))options.append(new Option(label,key));
    }
    if(options.children.length)stat.append(options);
   }
   restore();
  }catch(error){
   byId('loot-freshness').textContent='Loot data is unavailable.';
   showError('The loot data could not be loaded. Your filters are preserved. Try again in a moment.');
   byId('loot-results').setAttribute('aria-busy','false');
  }
 }
 function statList(item){
  const fields={...model.stats,delay:'Delay'};
  const dl=node('dl',undefined,'loot-stats');
  for(const [key,label] of Object.entries(fields)){
   if(!item[key])continue;
   const cell=node('div');cell.append(node('dt',label),node('dd',String(item[key])));dl.append(cell);
  }
  return dl;
 }
 async function renderDetail(){
  const token=++generation;if(detailController)detailController.abort();detailController=new AbortController();
  const target=byId('loot-item');target.replaceChildren(node('p','Loading item and drop locations…'));target.setAttribute('aria-busy','true');
  byId('loot-back').href=url({...state,item:0});
  try{
   const item=await json(data.base_url+`item-${state.item}.json`,detailController.signal);
   if(token!==generation)return;if(item.id!==state.item||!Array.isArray(item.sources))throw new Error('invalid');
   target.replaceChildren();const title=node('h2',item.name);title.tabIndex=-1;target.append(title);
   target.append(node('p',`${model.slotNames(item)} · Required level ${item.reqlevel||1} · Recommended ${item.reclevel||1} · Item #${item.id}`));
   target.append(node('p',item.classes===65535?'All classes':model.classNames(item.classes)));
   if(item.deity)target.append(node('p','This item has a deity restriction. Check your deity in game.','notice'));
   target.append(statList(item),node('h3','Where it drops'),sourceTable(item.sources));
   title.focus();
  }catch(error){if(error.name==='AbortError'||token!==generation)return;target.replaceChildren(node('p','This item’s captured data is unavailable. It may have changed or the capture may have expired.','notice'));showError('Refresh the production data and try this item again.');}
  finally{if(token===generation)target.setAttribute('aria-busy','false');}
 }
 function range([low,high],format=String){
  const a=format(low),b=format(high);
  return a===b?a:a+'–'+b;
 }
 function locationCell(row){
  const cell=node('td',undefined,'loot-loc');
  const points=new Map();
  for(const variant of row.variants){
   for(const point of variant.locations){
    const loc=`/loc ${point.y}, ${point.x}, ${point.z}`;
    if(!points.has(loc))points.set(loc,[]);
    points.get(loc).push({variant,point});
   }
  }
  if(!points.size){
   cell.textContent='Quest encounter';
   return cell;
  }
  const details=node('details');
  const summary=node('summary',points.size===1?'1 location':points.size+' locations');
  summary.setAttribute('aria-label',summary.textContent+' for '+row.npc+' · '+row.role);
  details.append(summary);
  // Keep the table light even when an item has thousands of spawn points.
  details.addEventListener('toggle',()=>{
   if(!details.open||details.children.length>1)return;
   const list=node('ul');
   for(const [loc,entries] of points){
    const li=node('li');
    li.append(node('code',loc));
    const notes=new Set();
    for(const {variant,point} of entries){
     const info=[];
     if(row.variants.length>1)info.push('Level '+range(variant.level));
     if(row.rate[0]!==row.rate[1])info.push(range(variant.rate,model.percent)+' per kill');
     if(point.path)info.push('Path start');
     if(point.min_time&&point.max_time)info.push('Game hours '+point.min_time+'–'+point.max_time);
     if(point.condition)info.push('Condition '+point.condition+'='+point.condition_value);
     if(point.entry_filter>1)info.push('Entry filter '+point.entry_filter);
     if(point.respawn)info.push('Respawn '+Number((point.respawn/60).toFixed(1))+' min'+
         (point.variance?' ± '+Number((point.variance/120).toFixed(1))+' min':''));
     if(info.length)notes.add(info.join(' · '));
    }
    for(const note of notes)li.append(node('small',note));
    list.append(li);
   }
   details.append(list);
  });
  cell.append(details);
  return cell;
 }
 function sourceTable(sources){
  const table=node('table',undefined,'loot-sources');
  table.setAttribute('aria-label','Drop locations by zone');
  const head=table.createTHead().insertRow();
  for(const title of ['NPC','Level','Class','Per kill','Location']){
   const th=node('th',title);th.scope='col';head.append(th);
  }
  for(const zone of model.groupSources(sources,state)){
   const body=table.createTBody();
   const title=node('th',zone.name,'loot-zone-title');
   title.colSpan=5;title.scope='rowgroup';
   body.insertRow().append(title);
   for(const row of zone.rows){
    const tr=body.insertRow();
    const name=node('th',row.npc);name.scope='row';
    const limits=new Set();
    for(const source of row.variants){
     for(const [min,max] of source.looter_levels)limits.add((min||1)+'–'+(max||'max'));
    }
    if(limits.size)name.append(node('small','Loot levels '+[...limits].join(', ')));
    tr.append(name,node('td',range(row.level),'loot-npc-level'),node('td',row.role,'loot-npc-class'),
              node('td',range(row.rate,model.percent),'loot-rate'),locationCell(row));
   }
  }
  return table;
 }
 sync();load();
})();
