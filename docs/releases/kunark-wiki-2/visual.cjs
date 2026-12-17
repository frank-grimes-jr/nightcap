const {chromium}=require("playwright"),path=require("path"),fs=require("fs");
(async()=>{
const live=process.argv.includes('live'),dir=path.resolve(__dirname,'stage/wiki/dist'),b=await chromium.launch({channel:'chrome',headless:true});
try{
const page=await b.newPage({deviceScaleFactor:1});let issues=[],count=0;
const routes=['dungeon-modes','waypoints','kunark-war','kunark-pal','index','personal-progression','kunark','kunark-equipment','kunark-raids','kunark-epics','kunark-classes','kunark-clr','kunark-gear-a','kunark-travel','travel','features','recent-changes','equipment','zones','items','all-pages','loot-finder','build-lab','multiclass','ascension','tunnel'];
if(!live)routes.push(...fs.readdirSync(dir).filter(k=>k.endsWith('.html')&&!routes.includes(k.slice(0,-5))&&(!/^(item-|zone-)/.test(k)||['zone-ecommons.html','zone-kael.html','item-960420.html'].includes(k))).map(k=>k.slice(0,-5)));
for(const width of [360,768,1280,320,1024]){
await page.setViewportSize({width,height:870});
for(const r of routes){
 if(live&&!['dungeon-modes','waypoints','kunark-war','kunark-pal','kunark-travel','kunark-classes','tunnel','index','kunark','personal-progression','kunark-epics','kunark-gear-a','kunark-raids','kunark-clr','all-pages'].includes(r))continue
 const url=live?'https://wiki.nightcapgame.org/'+r+'.html':require('url').pathToFileURL(path.join(dir,r+'.html')).href;
 let res=await page.goto(url,{waitUntil:'domcontentloaded',timeout:20000});if(live && (!res.ok()||!(await page.locator('a[href="kunark.html"]').count())))throw Error(url);
 let result=await page.evaluate(()=>{
 let errors=[],d=document.documentElement,limit=d.clientWidth
 if(d.scrollWidth>limit+1)errors.push('overflow '+d.scrollWidth)
 const label=x=>x.tagName+'.'+x.className+' '+x.textContent.trim().slice(0,24)
 for(let box of document.querySelectorAll('main,article,.k-panel,.k-item,.wiki-portal,.article-list li,.layout,.masthead,.contents,nav,.k-links,.k-grid,section,.page-tabs,.title-row,aside,header,footer')){
 let rect=box.getBoundingClientRect();if(!rect.width)continue
 let style=getComputedStyle(box)
 if(box.clientHeight && box.scrollHeight>box.clientHeight+3 && ['clip','hidden'].includes(style.overflowY))errors.push('clip '+label(box))
 const children=[...box.children].filter(el=>{let s=getComputedStyle(el);return !['fixed','absolute'].includes(s.position)&&s.display!=='inline'&&el.getBoundingClientRect().width>0})
 let prev=[]
 for(const el of children){let a=el.getBoundingClientRect()
 for(const [x,c] of prev.slice(-5))if(Math.min(a.right,c.right)-Math.max(a.left,c.left)>5&&Math.min(a.bottom,c.bottom)-Math.max(a.top,c.top)>4)errors.push('overlap '+label(x)+' / '+label(el))
 prev.push([el,a])}
 }
 for(const el of document.querySelectorAll('.page-tabs a,.k-panel p,.k-item dd,article h2,article h3,.contents li,.title-row h1,.k-links a,.article-list li a,.sidebar a')){
 if(!el.getClientRects().length)continue
 if(el.clientWidth && el.scrollWidth>el.clientWidth+2&&getComputedStyle(el).overflowX==='hidden') errors.push('clipped '+label(el))
 if(el.clientHeight && el.scrollHeight>el.clientHeight+2&&getComputedStyle(el).overflowY==='hidden')errors.push('short '+label(el))
 }
 return [...new Set(errors)].slice(0,3)
 });count++;if(result.length)issues.push([width,r,result]);
 if(['kunark','personal-progression','index','kunark-gear-a'].includes(r)&&[360,1280].includes(width))await page.screenshot({path:path.join(__dirname,(live?'live':'local')+width+r+'.png')})
}
}
fs.writeFileSync(path.join(__dirname,live?'live-layout.json':'layout.json'),JSON.stringify({count,issues},null,2));console.log(count,issues.length,JSON.stringify(issues.slice(0,6)))
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
