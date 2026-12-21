/* Manual, URL-addressable presentation using the same events and drawing as the walkthrough. */
(() => {
 const plan=window.swimlanePlan
 const tour=plan?.tour
 if(!tour)return
 const chapters=[...document.querySelectorAll('.track a')]
 const roles=[...document.querySelectorAll('.lane-names text')].slice(1).map(t=>t.textContent)
 const data=new Map(plan.events.map(([id,step,lane,label,trigger,result,kind])=>
  [id,{id,step,lane,label:label.replace('|',' '),trigger,result,kind}]))
 const slides=tour.route.map(([id,from,title],i)=>{
  const sources=from?from.split(' ').map(k=>data.get(k)):[]
  return {...data.get(id),title,sources,index:i}
 })
 const byId=new Map(slides.map(s=>[s.id,s]))
 const stops=slides.filter(s=>s.kind==='failure')
 const pad=n=>String(n).padStart(2,'0')
 const chapter=s=>chapters[s.step-1].lastChild.textContent
 const ns='http://www.w3.org/2000/svg'
 const deck=document.createElement('dialog')
 deck.id='presentation'
 deck.setAttribute('aria-label',plan.title+' presentation')
 deck.innerHTML=`
  <div class="screen">
   <div class="deck-top">
    <div class="deck-brand"><span></span><strong></strong></div>
    <div class="deck-options">
     <button id="overview" aria-pressed="false" title="Switch diagram view (M)">Full map</button>
     <button id="expand" title="Toggle full screen (F)">Full screen</button>
     <button id="leave" title="Return to this event in the walkthrough (Esc)">Exit ×</button>
    </div>
   </div>
   <div class="deck-chapters" role="group" aria-label="Jump to chapter"></div>
   <div class="deck-body">
    <div class="deck-figure" aria-label="Highlighted swimlane diagram">
     <div class="deck-graphic"></div>
    </div>
    <div class="deck-script" aria-live="polite" aria-atomic="true">
     <div class="deck-tag"></div>
     <h2 id="deck-title"></h2>
     <div class="deck-handoff"></div>
     <div class="deck-block"><h3>Trigger</h3><p id="deck-trigger"></p></div>
     <div class="deck-block lesson"><h3></h3><p id="deck-outcome"></p></div>
    </div>
   </div>
   <div class="deck-bottom">
    <button id="jump-stop" title="Jump to the next QA stop (R)">↺ Next QA stop</button>
    <span class="deck-hint">← → Navigate &nbsp; · &nbsp; Esc Exit</span>
    <div class="deck-controls">
     <button id="deck-back" title="Previous handoff (←)">← Back</button>
     <span id="deck-count"></span>
     <button id="deck-next" title="Next handoff (→)">Next →</button>
    </div>
   </div>
  </div>`
 document.body.append(deck)
 const find=q=>deck.querySelector(q)
 const on=(id,fn)=>find('#'+id).onclick=fn
 find('.deck-brand span').textContent=tour.context
 find('.deck-brand strong').textContent=plan.title
 const diagram=find('.deck-graphic')
 const steps=chapters.map((a,i)=>{
  const btn=document.createElement('button')
  const label=document.createElement('span')
  label.textContent=a.lastChild.textContent
  btn.append(pad(i+1),label)
  btn.setAttribute('aria-label','Chapter '+(i+1)+' · '+label.textContent)
  btn.onclick=()=>go(slides.find(s=>s.step===i+1).index)
  find('.deck-chapters').append(btn)
  return btn
 })
 let current=0,overview=false,startedFullscreen=false,chart,field,side,trace
 const tiles=new Map()
 function shape(name,attrs,parent){
  const el=document.createElementNS(ns,name)
  for(const [k,v] of Object.entries(attrs))el.setAttribute(k,v)
  parent.append(el)
  return el
 }
 // Keep the original diagram untouched, including its event links and print rendering.
 function buildChart(){
  chart=shape('svg',{role:'group','aria-label':'Handoffs by role'},diagram)
  side=document.querySelector('#swimlanes .lane-names').cloneNode(true)
  field=document.querySelector('#swimlanes .lane-field').cloneNode(true)
  for(const svg of [side,field]){
   svg.removeAttribute('class')
   svg.setAttribute('height',720)
   chart.append(svg)
  }
  side.setAttribute('width',160)
  field.setAttribute('x',160)
  field.setAttribute('overflow','hidden')
  field.querySelectorAll('marker').forEach(m=>{m.id='deck-'+m.id})
  field.querySelectorAll(':scope > path').forEach(p=>{
   p.setAttribute('marker-end',p.getAttribute('marker-end')?.replace('#to-','#deck-to-')||'none')
   p.classList.add('base-wire')
  })
  const firstNode=field.querySelector('[data-event]')
  trace=shape('g',{'aria-hidden':'true','pointer-events':'none'},field)
  field.insertBefore(trace,firstNode)
  for(const a of field.querySelectorAll('[data-event]')){
   const s=byId.get(a.dataset.event)
   const pos=a.transform.baseVal.getItem(0).matrix
   const hh=Number(a.querySelector('rect').getAttribute('height'))/2
   tiles.set(s.id,{a,x:pos.e,y:pos.f,hh})
   a.removeAttribute('data-event')
   a.removeAttribute('aria-current')
   a.setAttribute('class','deck-node')
   a.setAttribute('href','#present-'+s.id)
   a.setAttribute('tabindex','-1')
   a.onclick=e=>{e.preventDefault();overview=false;go(s.index)}
  }
  // A short heading stays within the focused view even when the approval line spans chapters.
  field.querySelectorAll(':scope > text').forEach(t=>{
   if(+t.getAttribute('y')>46)t.classList.add('wide-label')
  })
 }
 function frame(){
  if(!chart||!deck.open)return
  const s=slides[current]
  const ratio=diagram.clientWidth/Math.max(1,diagram.clientHeight)
  const columns=overview?8:diagram.clientWidth<480?3:Math.min(5,Math.max(3,Math.round((720*ratio-160)/176)))
  const start=Math.max(0,Math.min(8-columns,s.step-1-Math.floor(columns/2)))
  const width=columns*176
  chart.setAttribute('viewBox',`0 0 ${160+width} 720`)
  field.setAttribute('viewBox',`${start*176} 0 ${width} 720`)
  field.setAttribute('width',width)
  side.querySelectorAll('text').forEach((t,i)=>t.classList.toggle('role-on',i===s.lane+1))
  field.querySelectorAll(':scope > text').forEach((t,i)=>t.classList.toggle('role-on',i===s.step-1))
 }
 new ResizeObserver(frame).observe(diagram)
 function connect(source,dest,s){
  const a=tiles.get(source.id),b=tiles.get(dest.id)
  const feedback=source.kind==='failure'
  const color=feedback||s.kind==='failure'?'#b63823':s.kind==='decision'?'#9e5906':'#007568'
  const dir=b.y>a.y?1:-1
  let path
  if(a.x===b.x){
   const blocked=[...tiles.values()].some(p=>p.x===a.x&&(p.y-a.y)*(p.y-b.y)<0)
   if(feedback||blocked||Math.abs(a.y-b.y)<a.hh+b.hh+17){
    const edge=feedback||dir<0?-1:1
    path=`M${a.x+edge*72} ${a.y} H${a.x+edge*85} V${b.y} H${b.x+edge*73}`
   }else{
    path=`M${a.x} ${a.y+dir*a.hh} V${b.y-dir*(b.hh+1)}`
   }
  }else{
   const sign=b.x>a.x?1:-1
   path=`M${a.x+sign*72} ${a.y} H${a.x+sign*88} V${b.y} H${b.x-sign*73}`
  }
  shape('path',{d:path,stroke:'#fff','stroke-width':8,'stroke-linejoin':'round',fill:'none'},trace)
  const line=shape('path',{d:path,stroke:color,'stroke-width':4,'stroke-linejoin':'round',fill:'none',
   'stroke-dasharray':feedback?'10 5':'none','data-from':source.id,'data-to':s.id,
   'marker-end':`url(#deck-to-${feedback||s.kind==='failure'?'redo':s.kind==='decision'?'decision':'path'})`},trace)
  if(line.getTotalLength()>35&&!matchMedia('(prefers-reduced-motion: reduce)').matches){
   const dot=shape('circle',{r:5,fill:color},trace)
   const motion=shape('animateMotion',{path,dur:'0.52s',begin:'indefinite',fill:'remove'},dot)
   if(motion.beginElement)motion.beginElement()
   dot.setAttribute('visibility','visible')
   setTimeout(()=>dot.remove(),540)
  }
 }
 function displayRole(n){
  if(n.lane===4)return n.label.includes('auditor')?n.label:n.label+' agent'
  if(n.lane===2||n.lane===3)return n.label
  return roles[n.lane]
 }
 function paint(){
  const s=slides[current]
  const rework=s.sources.some(n=>n.kind==='failure')
  const stop=s.kind==='failure'
  const tag=stop?'QA stop · Discuss':rework?'Rework · Back to Codex':s.kind==='decision'?'Owner decision':
   s.kind==='open'?'Open check':s.kind==='fallback'?'Tool unavailable':s.kind==='redo'?'Evidence rework':
   tour.parallel.includes(s.id)?'Parallel review':current?'Handoff':'Original request'
  deck.dataset.tone=stop||rework||s.kind==='redo'?'red':s.kind==='decision'||s.kind==='open'?'gold':'teal'
  deck.dataset.current=s.id
  deck.dataset.stop=String(stop)
  deck.classList.toggle('wide-map',overview)
  steps.forEach((btn,i)=>{
   if(i===s.step-1)btn.setAttribute('aria-current','step')
   else btn.removeAttribute('aria-current')
   btn.classList.toggle('past',i<s.step-1)
  })
  find('.deck-tag').textContent=pad(s.step)+' · '+chapter(s)+'   /   '+tag
  find('#deck-title').textContent=s.title
  const who=s.sources.length>1?s.sources.length+' reviewers':s.sources.length?displayRole(s.sources[0]):''
  const badge=find('.deck-handoff')
  badge.replaceChildren()
  const to=document.createElement('b')
  to.textContent=displayRole(s)
  if(who){
   const arrow=document.createElement('span')
   arrow.textContent=rework?'↺':'→'
   badge.append(who,arrow)
  }
  badge.append(to)
  find('#deck-trigger').textContent=s.trigger
  find('.lesson h3').textContent=stop?'Ask the team':rework?'Correction':s.kind==='open'?'Still needed':'What happened'
  find('#deck-outcome').textContent=stop?tour.discussions[s.id]:s.result
  find('.deck-script').scrollTop=0
  if(!overview)find('.deck-body').scrollTo(0,0)
  if(current===0&&document.activeElement===find('#deck-back'))find('#deck-next').focus({preventScroll:true})
  find('#deck-back').disabled=current===0
  find('#deck-next').textContent=current===slides.length-1?'Finish ✓':stop?'Show rework →':'Next →'
  find('#deck-count').textContent=pad(current+1)+' / '+slides.length
  find('#jump-stop').textContent=stops.some(n=>n.index>current)?'↺ Next QA stop':'↺ First QA stop'
  find('#overview').textContent=overview?'Focus':'Full map'
  find('#overview').setAttribute('aria-pressed',String(overview))
  trace.replaceChildren()
  for(const n of slides){
   const {a}=tiles.get(n.id)
   a.setAttribute('class','deck-node '+(n===s?'receiver':s.sources.some(x=>x.id===n.id)?'sender':n.index<s.index?'visited':'later'))
   if(n===s)a.setAttribute('aria-current','step')
   else a.removeAttribute('aria-current')
  }
  for(const src of s.sources)connect(src,s,s)
  frame()
  if(overview){
   const pane=find('.deck-body')
   const x=tiles.get(s.id).a.getBoundingClientRect().left-pane.getBoundingClientRect().left
   if(x<100||x>pane.clientWidth-145)pane.scrollLeft+=x-pane.clientWidth/2
  }
 }
 function go(i){
  if(i<0||i>=slides.length)return
  current=i
  if(slides[i].kind==='failure')overview=false
  const id=slides[i].id
  // Replace the current cue so the browser Back button leaves the presentation in one step.
  try{history.replaceState(history.state,'','#present-'+id)}
  catch{location.replace('#present-'+id)}
  paint()
 }
 const leaveScreen=()=>{
  if(startedFullscreen&&document.fullscreenElement)document.exitFullscreen().catch(()=>{})
  startedFullscreen=false
 }
 function finish(){
  leaveScreen()
  location.replace('#swim-'+slides[current].id)
 }
 function sync(){
  const hash=location.hash
  const s=hash==='#present'?slides[0]:hash.startsWith('#present-')?byId.get(hash.slice(9)):null
  if(!s){
   if(deck.open){
    leaveScreen()
    deck.close()
    if(hash.startsWith('#swim-'))document.querySelector('.move[aria-current]')?.focus({preventScroll:true})
   }
   return
  }
  current=s.index
  if(!deck.open){
   overview=false
   if(!chart)buildChart()
   deck.showModal()
   find('#deck-next').focus({preventScroll:true})
  }
  paint()
 }
 const forward=()=>current===slides.length-1?finish():go(current+1)
 const jump=()=>go((stops.find(n=>n.index>current)||stops[0]).index)
 const toggle=()=>{overview=!overview;paint()}
 async function expand(){
  try{
   if(document.fullscreenElement)await document.exitFullscreen()
   else{await document.documentElement.requestFullscreen();startedFullscreen=true}
  }catch{find('#expand').hidden=true}
 }
 if(!document.fullscreenEnabled)find('#expand').hidden=true
 document.addEventListener('fullscreenchange',()=>{
  find('#expand').textContent=document.fullscreenElement?'Windowed':'Full screen'
  if(!document.fullscreenElement)startedFullscreen=false
 })
 on('deck-next',forward)
 on('deck-back',()=>go(current-1))
 on('jump-stop',jump)
 on('leave',finish)
 on('expand',expand)
 on('overview',toggle)
 deck.addEventListener('cancel',e=>{e.preventDefault();finish()})
 deck.addEventListener('keydown',e=>{
  if(e.altKey||e.ctrlKey||e.metaKey)return
  const actions={
   ArrowRight:forward,PageDown:forward,' ':forward,ArrowLeft:()=>go(current-1),PageUp:()=>go(current-1),
   Home:()=>go(0),End:()=>go(slides.length-1),r:jump,m:toggle,f:expand
  }
  if(Object.hasOwn(actions,e.key)){
   e.preventDefault()
   if(!e.repeat)actions[e.key]()
  }
 })
 window.addEventListener('hashchange',sync)
 sync()
})()
