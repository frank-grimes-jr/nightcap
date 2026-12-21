/* Compose the presentation from the same illustrations, decision map and handoffs as the workshop. */
function createStory(panel, visit) {
 const journey=window.journey, plan=window.swimlanePlan
 const labels=window.journeyLabels
 const journeyIntro={
  id:'journey',section:'journey',tag:journey.name+' · '+journey.edition,
  title:'Engineering evolves. So should your AI-DLC.',
  badge:'The engineering journey',prompt:'Where we started',trigger:journey.intro,
  lesson:'Ask the team',result:'What did you have to explain twice this week? Keep that example in mind as we follow one change from request to release.'
 }
 const stages=journey.stages.map((stage,i)=>({
  id:'journey-'+['manual','skill','plugin','agent','coordinator','fleet'][i],
  section:'journey',tab:labels[i],art:i,tag:journey.edition+' · '+stage.caption,
  title:stage.title,badge:stage.owner,prompt:'What triggered the change',trigger:stage.problem,
  lesson:'How the team adapted',result:stage.change
 }))
 const flowIntro={
  id:'flow',section:'flow',tag:journey.name+' · Standard workflow',
  title:'How does one change reach release?',badge:'10 steps · 3 decisions',
  prompt:'From capabilities to work',trigger:'We now have a choice of skills, tools and reviewers. Start with the request and bring each one in when a specific question calls for it.',
  lesson:'Follow the return arrows',result:'At each decision, ask who can say yes, what evidence they need and where the work goes if they say no.'
 }
 const caseIntro={
  id:'case',section:'case',tag:plan.edition,title:plan.title,badge:plan.tour.context,
  prompt:'From the model to the walkthrough',trigger:document.querySelector('.hero p').textContent,
  lesson:'Watch the release decision',result:plan.note
 }
 const discussion={
  id:'discussion',section:'case',tag:'Team discussion · '+plan.title,
  title:'What should change in our AI-DLC?',badge:'From one case to the next',
  prompt:'One lesson from the walkthrough',trigger:plan.lesson,
  lesson:'Try this with your team',result:'Return to the task you had to explain twice. Choose the smallest change that would help. Who will test it, and what result would convince you to keep it?'
 }
 const map=document.createElement('div')
 map.className='story-map'
 map.innerHTML=window.workflowMap
 const svg=map.querySelector('svg')
 const groups=[...svg.querySelectorAll('g.node')]
 const lines=g=>[...g.querySelectorAll('text')].map(t=>t.textContent.trim())
 const nodes=groups.slice(0,13).sort((a,b)=>+a.firstElementChild.getAttribute('y')-b.firstElementChild.getAttribute('y'))
 const evidence=groups.slice(13).map(lines)
 const [request,lookup,build,tests,review,accept,release,learn]=evidence
 const proof=([label,...body])=>[label,body.join(' ')]
 // Presenter cues supply the reason to move. The map supplies the steps, evidence and return paths.
 const cues={
  '01':['A user describes a problem. Ask what would change for them if the team solved it.',...proof(request)],
  '02':['A fact could change the design. The skill chooses a lookup. The plugin connects the client to the tool that can answer it.',lookup[0],
   lookup[1]+' → '+lookup[3]+' → '+lookup[5]+'. '+lookup[6]+' '+lookup[8]],
  '03':['Turn the evidence into one observable success and a counterexample. What result would prove the implementation wrong?','Acceptance rule',null],
  '04':['The rule is testable. Identify which tasks share state and which can run independently.','Before assigning work','Name the owner of each change, the check that proves it and the recovery step if it fails.'],
  '05':['The owner and team agree on scope. Reproduce the problem before changing the smallest piece that could fix it.',...proof(build)],
  '06':['A candidate exists. Match the checks to the risk and rerun the original control alongside the fix.',tests[0],tests.slice(1).join('. ')+'.'],
  '07':['A passing test supports a claim. Give a reviewer the inputs and ask what the test might have missed.',...proof(review)],
  '08':['The automated evidence holds. Give a person the exact setup, expected behavior and a way to record a blocked check.',...proof(accept)],
  '09':['In the standard workflow, owner sign-off allows promotion. Confirm deployment authority separately before changing a running system.',...proof(release)],
  '10':['Record what changed, what the team verified and what still needs a person. Which lesson should become a new check?',...proof(learn)]
 }
 const gates=[
  ['scope','Scope','Build the smallest agreed change.'],
  ['evidence','Evidence','Hand the verified candidate to a user.'],
  ['approval','Approval','Confirm release authority and verify the target.']
 ]
 let gate=0
 const flow=nodes.map((node,i)=>{
  const [number,title,...action]=lines(node)
  const decision=number==='?'
  const [key,tab,yes]=decision?gates[gate++]:[number,title]
  const label=node.nextElementSibling
  const [trigger,lesson,result]=decision
   ?[yes,label.textContent,label.nextElementSibling.textContent]:cues[number]
  const s={
   id:'flow-'+key,section:'flow',tab,node,decision,title,
   tag:'Standard workflow · '+(decision?'Decision '+gate+' of 3':'Step '+number+' of 10'),
   badge:decision?'Decision · '+tab:'Step '+number,prompt:decision?'If yes':'Trigger',trigger,
   lesson:decision?'If no · '+lesson:lesson,result:result||action.join(' ')
  }
  node.classList.add('interactive')
  node.onclick=()=>visit(s)
  return s
 })
 for(const g of groups){
  g.removeAttribute('tabindex')
  g.removeAttribute('data-route')
  g.removeAttribute('role')
  g.removeAttribute('aria-label')
 }
 svg.setAttribute('role','img')
 svg.setAttribute('aria-label','Request to release with three return paths')
 const tiles=document.createElement('div')
 tiles.className='story-tiles'
 stages.forEach((s,i)=>{
  const btn=document.createElement('button')
  btn.innerHTML=window.journeyArt(i)+'<strong>'+s.tab+'</strong>'
  btn.onclick=()=>visit(s)
  tiles.append(btn)
 })
 const focus=document.createElement('div')
 focus.className='story-focus'
 const outline=document.createElement('div')
 outline.className='story-outline'
 for(const [start,range,title,checkpoint] of [
  [0,'01–04','Define the change','Do we agree on the spec and plan?'],
  [5,'05–07','Build and verify','Does the evidence support the claim?'],
  [9,'08','Test with a person','Does the owner accept the result?'],
  [11,'09–10','Release and learn','What should change next time?']
 ]){
  const btn=document.createElement('button')
  btn.innerHTML=`<b>${range}</b><span><strong>${title}</strong>${checkpoint}</span>`
  btn.onclick=()=>visit(flow[start])
  outline.append(btn)
 }
 const overview=document.createElement('div')
 overview.className='story-preview'
 const preview=document.querySelector('#swimlanes .lane-field').cloneNode(true)
 preview.querySelectorAll('marker').forEach(m=>{m.id='preview-'+m.id})
 preview.querySelectorAll('[marker-end]').forEach(p=>p.setAttribute('marker-end',p.getAttribute('marker-end').replace('#to-','#preview-to-')))
 preview.querySelectorAll('[data-event]').forEach(a=>{
  a.removeAttribute('href')
  a.removeAttribute('data-event')
  a.removeAttribute('aria-current')
  a.removeAttribute('tabindex')
 })
 preview.removeAttribute('class')
 overview.append(preview)
 const key=document.createElement('p')
 key.textContent='Read across eight chapters. Pause at each red QA stop before revealing the correction.'
 overview.append(key)
 function draw(s,wide){
  if(s.section==='journey'||s===discussion){
   if(wide||s===journeyIntro||s===discussion){
    Array.from(tiles.children).forEach((b,i)=>b.classList.toggle('selected',s===stages[i]))
    panel.replaceChildren(tiles)
   }else{
    const stage=journey.stages[s.art]
    focus.innerHTML=window.journeyArt(s.art)+'<h3></h3><p></p>'
    focus.querySelector('h3').textContent=stage.question
    focus.querySelector('p').textContent=stage.keep
    panel.replaceChildren(focus)
   }
  }else if(s.section==='flow'){
   if(s===flowIntro&&!wide){panel.replaceChildren(outline);return}
   for(const n of nodes)n.classList.toggle('selected',s.node===n)
   map.classList.toggle('cropped',!wide)
   if(wide)svg.setAttribute('viewBox','0 0 1410 2120')
   else{
    // Frame complete rows on either side of the active step.
    const first=Math.max(0,Math.min(nodes.length-4,nodes.indexOf(s.node)-1))
    const start=nodes[first].firstElementChild, end=nodes[first+3].firstElementChild
    const top=+start.getAttribute('y')-12
    const bottom=+end.getAttribute('y') + +end.getAttribute('height')+12
    svg.setAttribute('viewBox','0 '+top+' 905 '+(bottom-top))
   }
   panel.replaceChildren(map)
   if(wide){
    const box=map.getBoundingClientRect(), row=s.node?.getBoundingClientRect()
    map.scrollTop=row?map.scrollTop+row.top-box.top+(row.height-box.height)/2:0
    map.scrollLeft=0
   }
  }else panel.replaceChildren(overview)
 }
 return {
  lead:[journeyIntro,...stages,flowIntro,...flow,caseIntro],draw,discussion,
  sections:[journeyIntro,flowIntro,caseIntro],
  chapters:{journey:stages,flow}
 }
}
