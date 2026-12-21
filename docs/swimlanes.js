/* Both diagrams use one grid. Each column corresponds to a walkthrough chapter. */
(() => {
 const plan=window.swimlanePlan
 const map=document.getElementById('swimlanes')
 const stages=[...document.querySelectorAll('.track a')]
 const names=['You / owner','Codex','Skills','Plugins / MCP','Agents','QA']
 const y=[46,132,218,344,448,594,720]
 const colors=['#815111','#133f50','#006a61','#275d89','#604586','#226348']
 const papers=['#ffedbd','#123d50','#d5f2e9','#e1eefb','#eee6fa','#e1f0df']
 const icons=[
  'M12 12a5 5 0 1 0 0-10 5 5 0 1 0 0 10M3 23a9 9 0 0 1 18 0',
  'M7 6l-6 6 6 6M17 6l6 6-6 6M14 3l-4 18',
  'M4 2h16v20H4zM8 8h8M8 13l3 3 5-5',
  'M8 2v6m8-6v6M5 8h14v3a7 7 0 0 1-14 0zM12 18v5',
  'M9 2h6v6H9zM12 8v5H4v4m8-4h8v4M1 17h6v6H1zM17 17h6v6h-6z',
  'M12 1L2 5v6q0 7 10 12 10-5 10-12V5zM7 11l4 4 6-7'
 ]
 const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
 const number=i=>String(i).padStart(2,'0')
 const W=1408, H=y.at(-1), unit=W/8, rw=160
 const events=plan.events.map(([id,step,lane,label,trigger,answer,kind])=>({id,step,lane,label,trigger,answer,kind}))
 const nodes=new Map(events.map(n=>[n.id,n]))
 const rect=(x,top,w,h,fill,other='')=>`<rect x="${x}" y="${top}" width="${w}" height="${h}" fill="${fill}" ${other}/>`
 const label=(x,top,s,color,size=16,other='')=>`<text x="${x}" y="${top}" fill="${color}" font-size="${size}" font-weight="600" text-anchor="middle" ${other}>${esc(s)}</text>`
 const middle=r=>(y[r]+y[r+1])/2
 for(const n of events){
  const cell=events.filter(x=>x.step===n.step&&x.lane===n.lane)
  const count=cell.length
  const gap=count===4?33:count===3?42:n.lane===3?46:58
  n.cx=(n.step-.5)*unit
  n.cy=middle(n.lane)+(cell.indexOf(n)-(count-1)/2)*gap
  n.hh=count===1?29:gap/2-4
  n.group=count>2
 }
 let side=rect(0,0,rw,H,'#123340')+label(rw/2,29,'ROLE','#99dcca',14,'letter-spacing="2"')
 let grid=rect(0,0,W,H,'#123340')
 names.forEach((name,i)=>{
  side+=rect(0,y[i],rw,y[i+1]-y[i],i%2?'#112f3d':'#173c4b')
  side+=`<path d="${icons[i]}" transform="translate(67 ${middle(i)-27})" stroke="${i?'#84e4d1':'#ffcf79'}" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.9"/>`
  side+=label(rw/2,middle(i)+19,name,'#fff9eb',17)
  grid+=rect(0,y[i],W,y[i+1]-y[i],['#fff9e9','#e9f0f1','#f6fcf8','#edf4fb','#faf7fd','#f0f5ed'][i])
 })
 stages.forEach((a,i)=>{
  grid+=label((i+.5)*unit,29,number(i+1)+'  '+a.lastChild.textContent,'#fffdf3',16)
  grid+=`<path d="M${i*unit} 46 V${H}" stroke="#d0dcdd" stroke-dasharray="3 6"/>`
 })
 const ink={path:'#35716f',redo:'#b33d28',decision:'#975807',open:'#765b33'}
 let paths='<defs>'
 for(const [type,color] of Object.entries(ink)){
  paths+=`<marker id="to-${type}" markerWidth="9" markerHeight="9" refX="8" refY="4.5" orient="auto" markerUnits="userSpaceOnUse"><path d="M0 0L9 4.5 0 9Z" fill="${color}"/></marker>`
 }
 paths+='</defs>'
 function draw(d,type='path',arrow=true){
  const dashed=type==='redo'?'7 4':type==='open'?'4 5':'none'
  paths+=`<path d="${d}" stroke="${ink[type]}" stroke-width="${type==='redo'?2.7:2.1}" fill="none" stroke-dasharray="${dashed}" stroke-linejoin="round" ${arrow?'marker-end="url(#to-'+type+')"':''}/>`
 }
 function pairs(groups,connect){
  for(const ids of groups){
   const chain=ids.split(' ').map(k=>nodes.get(k))
   for(let i=1;i<chain.length;i++)connect(chain[i-1],chain[i])
  }
 }
 pairs(plan.down,(a,b)=>{
  if(b.kind==='failure'||a.kind==='failure')return
  const bottom=a.cy+a.hh, end=b.cy-b.hh-2
  draw(`M${a.cx} ${bottom} V${end}`,a.kind==='decision'?'decision':b.kind==='open'?'open':'path',end-bottom>=11)
 })
 pairs(plan.across,(a,b)=>{
  const x=a.cx+72, x2=b.cx-74
  draw(`M${x} ${a.cy} H${(x+x2)/2} V${b.cy} H${x2}`,b.kind==='decision'?'decision':b.kind==='open'?'open':'path')
 })
 for(const [source,dest] of plan.blocked){
  const a=nodes.get(source),b=nodes.get(dest)
  const yy=b.cy+12
  draw(`M${a.cx+72} ${yy} H${b.cx-74}`)
 }
 // A return travels up the left side. The verified repeat travels down the right.
 for(const [from,to,type='redo'] of plan.returns){
  const a=nodes.get(from),b=nodes.get(to),x=a.cx-85
  if(type==='open'){
   draw(`M${a.cx+72} ${a.cy} H${a.cx+84} V${b.cy+12} H${b.cx+74}`,type)
   continue
  }
  draw(`M${a.cx-72} ${a.cy-6} H${x} V${b.cy+12} H${b.cx-74}`,type)
  if(type==='redo'){
   const pass=events.find(n=>n.step===a.step&&n.lane===5&&n!==a)
   const source=events.filter(n=>n.step===a.step&&n.lane<5&&n.lane>0).at(-1)
   if(source.lane===2)draw(`M${a.cx} ${source.cy+source.hh} V${a.cy-a.hh-2}`)
   draw(`M${source.cx+72} ${source.cy+12} H${source.cx+84} V${pass.cy} H${pass.cx+74}`)
  }
 }
 for(const [first,last,dest] of plan.split){
  const a=nodes.get(first),b=nodes.get(last),c=nodes.get(dest)
  const x=a.cx+85
  draw(`M${a.cx+72} ${b.cy} H${x} V${c.cy+13} H${c.cx-74}`)
  events.filter(n=>n.step===a.step&&n.lane===a.lane&&n!==b).forEach(n=>draw(`M${n.cx+72} ${n.cy} H${x}`,'path',false))
 }
 if(plan.approved){
  const [first,last,text]=plan.approved,a=nodes.get(first),b=nodes.get(last)
  draw(`M${a.cx+72} ${a.cy} H${b.cx-10} Q${b.cx} ${a.cy} ${b.cx} ${a.cy+10} V${b.cy-b.hh-2}`,'decision')
  grid+=label((a.cx+b.cx)/2+35,a.cy-10,text,ink.decision,16)
 }
 if(plan.signoff){
  const [a,b]=plan.signoff.map(id=>nodes.get(id))
  draw(`M${a.cx+72} ${a.cy+12} H${a.cx+94} V${b.cy+12} H${b.cx+74}`,'decision')
 }
 function tile(n){
  const isAlert=n.kind==='failure'||n.kind==='redo'
  const fill=isAlert?'#ffe3d8':n.kind==='fallback'?'#fff0d8':n.kind==='open'?'#fffcf3':papers[n.lane]
  const border=isAlert?'#b23d25':n.kind==='open'||n.kind==='fallback'?'#966320':colors[n.lane]
  const color=n.lane===1&&!isAlert?'#fff':isAlert?'#912b18':n.lane===0||n.kind==='fallback'||n.kind==='open'?'#754309':colors[n.lane]
  const lines=n.label.split('|')
  const text=lines.map((line,i)=>label(0,5.5+(i-(lines.length-1)/2)*18,line,color,line.length>15?14.5:16)).join('')
  const status=n.kind==='decision'?'◆':n.kind==='open'?'?':isAlert?'↺':''
  const mark=status?`<circle cx="-66" cy="${-n.hh+3}" r="10" fill="${border}"/>`+label(-66,-n.hh+8,status,'#fff',14):''
  const aria=`${n.step}. ${names[n.lane]} · ${n.label.replace('|',' ')}`
  return `<a class="move" href="#swim-${n.id}" data-event="${n.id}" tabindex="0" aria-label="${esc(aria)}" transform="translate(${n.cx} ${n.cy})">
    ${rect(-72,-n.hh,144,n.hh*2,fill,`rx="7" stroke="${border}" stroke-width="1.5" ${n.kind==='open'||n.kind==='fallback'?'stroke-dasharray="5 4"':''}`)}
    ${text}${mark}</a>`
 }
 const svg=(w,content,attrs)=>`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${H}" ${attrs}>${content}</svg>`
 map.querySelector('.lane-sheet').innerHTML=svg(rw,side,'class="lane-names" aria-hidden="true" preserveAspectRatio="none"')+svg(W,grid+paths+events.map(tile).join(''),'class="lane-field" role="group" aria-label="Select an event in a swimlane"')
 const $=q=>map.querySelector(q)
 $('.poster-title').textContent=plan.title+' · '+plan.edition
 $('.lane-note').textContent=plan.note
 const tray=$('.lane-scroll'), next=$('.lane-next'), prev=$('.lane-prev')
 let selected, column=1
 function position(step){
  const start=$('.lane-field').getBoundingClientRect().width/8
  tray.scrollLeft=Math.max(0,(step-1)*start)
  column=step
  $('.lane-page').textContent=number(step)+' / 08'
  next.disabled=step===8
  prev.disabled=step===1
 }
 function choose(step){
  const event=events.find(n=>n.step===step)
  if(event)location.hash='swim-'+event.id
 }
 prev.onclick=()=>choose(column-1)
 next.onclick=()=>choose(column+1)
 tray.addEventListener('focusin',e=>{
  const n=nodes.get(e.target.dataset.event)
  if(n&&e.target.matches(':focus-visible'))position(n.step)
 })
 const header=document.querySelector('body>header')
 function update(){
  const hash=location.hash
  const event=hash.startsWith('#swim-')?nodes.get(hash.slice(6)):null
  map.hidden=!!hash&&hash!=='#swimlanes'&&!event
  if(map.hidden)return
  const n=event||events[0]
  const active=$('[data-event="'+n.id+'"]')
  if(selected)selected.removeAttribute('aria-current')
  active.setAttribute('aria-current','true')
  selected=active
  $('.lane-selection').textContent=number(n.step)+' / '+names[n.lane]+' · '+n.label.replace('|',' ')
  $('.lane-trigger').textContent=n.trigger
  $('.lane-result').textContent=n.answer
  $('.present-here').href='#present-'+n.id
  $('.lane-read').href=stages[n.step-1].hash
  $('.lane-read').textContent='Read step '+number(n.step)+' →'
  const target=active.getBoundingClientRect()
  position(n.step)
  if(event||hash==='#swimlanes'){
   const detail=$('.lane-details').getBoundingClientRect()
   if(!event||detail.top<0||map.getBoundingClientRect().top>innerHeight*.6||target.top<0)map.scrollIntoView()
   else if(detail.bottom>innerHeight)window.scrollBy(0,Math.min(detail.bottom-innerHeight+12,Math.max(0,target.top-24)))
  }
 }
 window.addEventListener('hashchange',update)
 update()
 window.addEventListener('beforeprint',()=>document.body.prepend(map))
 window.addEventListener('afterprint',()=>header.after(map))
})()
