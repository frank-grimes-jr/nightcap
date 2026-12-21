const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('fs'),path=require('path'),{pathToFileURL}=require('url')
;(async()=>{
const b=await chromium.launch({channel:'chrome',headless:true})
try{
const d='docs/',base=process.env.WORKSHOP_URL||pathToFileURL(path.resolve(d)+'/').href,render=process.argv.includes('--render')
// Give printed links their public URLs while rendering only the checked-out HTML.
if(render||process.argv.includes('--case-pdf')){
 const handout=await b.newPage({offline:true})
 const url='https://frank-grimes-jr.github.io/nightcap/case.html'
 await handout.route(url,route=>route.fulfill({path:d+'case.html',contentType:'text/html; charset=utf-8'}))
 for(const asset of ['swimlanes-data.js','swimlanes.js','swimlanes.css']){
  await handout.route(new URL(asset,url).href,route=>route.fulfill({path:d+asset}))
 }
 await handout.setViewportSize({width:1640,height:912})
 await handout.goto(url)
 await handout.emulateMedia({media:'print'})
 assert.equal(await handout.locator('article:visible').count(),8)
 const printOptions={printBackground:true,preferCSSPageSize:true,tagged:true}
 await handout.locator('.lane-field').waitFor()
 assert(await handout.locator('#swimlanes').evaluate(el=>el.scrollHeight<=912))
 await handout.locator('#swimlanes').screenshot({path:d+'swimlanes.png'})
 await handout.pdf({...printOptions,path:d+'case.pdf'})
 await handout.pdf({...printOptions,path:d+'swimlanes.pdf',pageRanges:'1'})
 await handout.close()
}
const p=await b.newPage({viewport:{width:1440,height:1000},deviceScaleFactor:1.5})
p.setDefaultTimeout(process.env.WORKSHOP_URL?18000:6500)
const errors=[]
p.on('pageerror',err=>errors.push(err.stack||err.message))
const fit=async label=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),label)
const home=process.env.WORKSHOP_URL||base+'index.html'
const linked=href=>p.locator('nav a[href="'+href+'"]')
const active=s=>p.locator('[data-section="'+s+'"][aria-pressed="true"]').waitFor()
const journey=async()=>{
 await p.locator('#detail h2').waitFor()
 assert.match(await p.locator('h1').innerText(),/Engineering evolves/)
 assert.equal(await p.locator('#road button').count(),6)
}
await p.goto(home)
await journey()
assert.equal(p.url(),home)
await p.locator('.echo a[href="case.html"]').click()
await p.locator('.modes:visible').waitFor()
await p.locator('article:visible h2').waitFor()
assert.equal(await p.locator('article:visible').count(),1)
const chapters=p.locator('.track a')
assert.equal(await chapters.count(),8)
const ids=await p.locator('article').evaluateAll(list=>list.map(a=>'#'+a.id))
assert.deepEqual(await chapters.evaluateAll(list=>list.map(a=>a.hash)),ids)
const sheet=p.locator('#swimlanes')
await sheet.waitFor()
const events=await p.evaluate(()=>window.swimlanePlan.events)
assert.equal(new Set(events.map(e=>e[0])).size,events.length)
assert.equal(new Set(events.map(e=>e[2])).size,6)
assert.equal(await p.locator('.move').count(),events.length)
assert.equal(await p.locator('[data-event="receipt"],[data-event="links"]').count(),1)
for(const [id,step,lane,label,trigger,answer] of events){
 const node=p.locator('[data-event="'+id+'"]')
 await node.click()
 await p.locator('[data-event="'+id+'"][aria-current]').waitFor()
 assert.equal(await p.locator('.lane-trigger').textContent(),trigger)
 assert.equal(await p.locator('.lane-result').textContent(),answer)
 assert.equal(await p.locator('.lane-read').getAttribute('href'),ids[step-1])
 await p.locator(ids[step-1]).waitFor()
 assert.equal(new URL(p.url()).hash,'#swim-'+id)
}
for(const width of [1340,980,760,375,320]){
 await p.setViewportSize({width,height:910})
 await fit('swimlanes '+width)
 assert(await p.locator('.lane-sheet').evaluate(el=>{
  const [left,right]=el.children
  return Math.abs(left.getBoundingClientRect().height-right.getBoundingClientRect().height)<1 &&
    [...right.querySelectorAll('.move')].every(node=>[...node.querySelectorAll('text')].every(t=>t.getComputedTextLength()<142))
 }))
}
await p.locator('.lane-prev').click()
await p.locator('.move[aria-current][data-event="'+events.find(e=>e[1]===7)[0]+'"]').waitFor()
await p.locator('.lane-next').click()
await p.locator('[aria-current][data-event="'+events.find(e=>e[1]===8)[0]+'"]').waitFor()
const failed=events.find(e=>e[1]===7&&e[6]==='failure')
await p.goto(base+'case.html#swim-'+failed[0])
await p.reload()
await p.locator('[data-event="'+failed[0]+'"][aria-current]').waitFor()
await p.locator('.lane-read').click()
await p.locator(ids[6]+':visible').waitFor()
await sheet.waitFor({state:'hidden'})
await p.locator('.modes a[href="#swimlanes"]').click()
await sheet.waitFor()
await p.locator('[data-event="'+events[1][0]+'"]').focus()
await p.keyboard.press('Enter')
await p.locator('[data-event="'+events[1][0]+'"][aria-current]').waitFor()
await p.setViewportSize({width:1440,height:1000})
console.log('passed',events.length,'swimlane events, mobile navigation, deep links and keyboard')
for(const width of [1340,980,760,375,320]){
 await p.setViewportSize({width,height:910})
 for(let i=0;i<ids.length;i++){
  await chapters.nth(i).click()
  const part=p.locator(ids[i])
  await part.waitFor()
  assert.equal(await chapters.nth(i).getAttribute('aria-current'),'step')
  assert(await part.locator('.action').count()>=2)
  assert(await part.locator('.proof a').count()>=2)
  await fit('walkthrough '+width+' '+i)
 }
}
await p.locator('#mode').click()
assert.equal(await p.locator('article:visible').count(),8)
await fit('full walkthrough')
const choice=p.locator('.choice button')
assert.equal(await choice.count(),2)
const replies=new Set()
for(let i=0;i<2;i++){
 await choice.nth(i).click()
 replies.add(await p.locator('.reply').innerText())
}
assert.equal(replies.size,2)
await p.locator('#mode').click()
await p.goto(base+'case.html'+ids[3])
await p.reload()
await p.locator(ids[3]+':visible').waitFor()
await p.locator(ids[3]+' a.advance').click()
await p.locator(ids[4]+':visible').waitFor()
await p.goBack()
await p.locator(ids[3]+':visible').waitFor()
await p.emulateMedia({media:'print'})
assert.equal(await p.locator('article:visible').count(),8)
await p.emulateMedia({media:'screen'})
await p.setViewportSize({width:1440,height:1000})
const proof=p.locator('article .proof a[href="explorer.html#view=6,1"]').first()
await chapters.nth(ids.indexOf(await proof.evaluate(a=>'#'+a.closest('article').id))).click()
await proof.click()
await active(6)
await p.locator('[data-index="1"][aria-pressed="true"]').waitFor()
await p.goBack()
await p.locator('nav a[href="explorer.html"]').click()
await active(0)
await p.locator('a[href="case.html"]').click()
await p.locator('nav a[href="flow.html"]').click()
await p.locator('a[href="case.html"]').click()
await p.locator('nav a[href="index.html"]').click()
await journey()
console.log('passed eight walkthrough chapters, release decision, links, history and print mode')
const topics=['#skills','#plugins','#agents','#view=1,0'].map(hash=>'explorer.html'+hash)
assert.deepEqual(await p.locator('#explore .topics a').evaluateAll(list=>list.map(a=>a.getAttribute('href'))),topics)
await linked('flow.html').click()
await p.locator('[data-route]').first().waitFor()
await p.locator('a[href="index.html"]').click()
for(const width of [1280,320]){
 await p.setViewportSize({width,height:900})
 for(const [i,kind] of ['Skill','Plugin','Agent','QA'].entries()){
  await journey()
  await fit('home '+width)
  await linked(topics[i]).click()
  await active(i===3?1:3)
  await fit(kind+' '+width)
  if(i===3){
   await p.locator('[data-index="0"][aria-pressed="true"]').waitFor()
  }else{
   assert.equal(await p.locator('#kind').inputValue(),kind)
   assert.equal(await p.locator('#catalogHeading').innerText(),kind+'s')
   const entries=p.locator('#results button')
   assert(await entries.count()>0)
   assert.deepEqual(await entries.evaluateAll(list=>[...new Set(list.map(e=>catalog.find(c=>c.id===e.dataset.entry).kind))]),[kind])
   await entries.first().click()
   await p.locator('dialog[open] h2').waitFor()
   assert.match(await p.locator('dialog[open]').innerText(),/Why it helps/i)
   await p.locator('#close').click()
   if(kind==='Plugin'){
    await p.locator('#amount [data-go="2,0"]').click()
    await active(2)
   }
  }
  await p.locator('a[href="index.html"]').click()
 }
}
await p.goto(base+'journey.html#record')
await journey()
assert(p.url().endsWith('/index.html#record'))
await p.goto(base+'index.html#view=6,4')
await active(6)
await p.locator('[data-index="4"][aria-pressed="true"]').waitFor()
await p.goto(home+'#view=1,2')
await active(1)
await p.locator('[data-index="2"][aria-pressed="true"]').waitFor()
await p.goto(home)
await linked('explorer.html').click()
await active(0)
console.log('passed home, filtered catalogs, QA and old bookmarks')
for (const w of [1280,360,320]){
 await p.setViewportSize({width:w,height:950})
 for(let i=0;i<8;i++){
  await p.locator('[data-section="'+i+'"]').click()
  await fit([w,i].join(','))
  if(i===3)assert.equal(await p.locator('.catalog button').count(),80)
  if(i===6)assert.equal(await p.locator('.rail button').count(),9)
  if(i===7)assert.equal(await p.locator('[data-case]').count(),7)
 }
}
await p.setViewportSize({width:1440,height:1000})
await p.locator('a[href="index.html"]').click()
await p.locator('#detail h2').waitFor()
console.log(await p.title())
if(render){
 await p.emulateMedia({media:'print'})
 await p.setViewportSize({width:1600,height:1050})
 const foot=await p.locator('#footnote').boundingBox()
 assert(foot.y+foot.height<=1050,'Journey exceeded the page')
 await p.screenshot({path:d+'journey.png'})
 await p.pdf({path:d+'journey.pdf',preferCSSPageSize:true,printBackground:true,tagged:true})
 await p.emulateMedia({media:'screen'})
}
for (const w of [1440,980,760,375,320]){
 await p.setViewportSize({width:w,height:970})
 await p.evaluate(()=>scrollTo(0,0))
 for(const [selector,result,expected] of [['#road','#detail',6],['#lablist','#case',3],['#options','#recommend',7]]){
 const els=p.locator(selector+' button')
 assert.equal(await els.count(),expected)
 const states=new Set()
 for(let i=0;i<expected;i++){
 await els.nth(i).click()
 const text=await p.locator(result).innerText()
 assert(!text.includes('undefined')&&text.length>60)
 states.add(text);await fit([w,i].join(','))
 }
 assert.equal(states.size,expected)
 }
 await p.locator('#see').click()
 assert.equal(await p.locator('#road [aria-pressed=true] small').innerText(),'A one-off task')
 await p.locator('#next').click()
 assert.equal(await p.locator('#road [aria-pressed=true] small').innerText(),'Repeated procedure')
 await p.locator('#prev').click()
}
await p.setViewportSize({width:1340,height:880})
await p.locator('#road button').nth(2).click()
await p.locator('#detail a[href^="explorer.html"]').click()
await p.locator('[data-section="2"][aria-pressed="true"]').waitFor()
await p.locator('a[href="flow.html"]').click()
if(render){
 await p.setViewportSize({width:1410,height:2120})
 await p.emulateMedia({media:'print'})
 await p.pdf({path:d+'flow.pdf',printBackground:true,preferCSSPageSize:true,tagged:true})
 await p.locator('#flow').screenshot({path:d+'flow.png'})
 await p.emulateMedia({media:'screen'})
 await p.setViewportSize({width:1340,height:880})
}
const nodes=p.locator('[data-route]');assert.equal(await nodes.count(),21)
for(let i=0;i<21;i++){
 const node=nodes.nth(i), [s,j]=(await node.getAttribute('data-route')).split(',')
 await node.click()
 const frame=p.frameLocator('iframe')
 await frame.locator('[data-section="'+s+'"][aria-pressed="true"]').waitFor()
 if(!['3','7'].includes(s))await frame.locator('[data-index="'+j+'"][aria-pressed="true"]').waitFor()
 await p.locator('#go-back').click()
}
await p.locator('a[href="index.html"]').click()
await p.locator('#road button').nth(5).click()
assert((await p.locator('#detail').innerText()).includes('auditor'))
assert.deepEqual(errors,[])
console.log('passed',21,'flow links and all stages at 5 widths')
await p.close()
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
