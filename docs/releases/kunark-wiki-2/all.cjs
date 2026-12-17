const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),crypto=require('crypto');
(async()=>{
 const b=await chromium.launch({channel:'chrome',headless:true})
 try{
 const p=await b.newPage({viewport:{width:390,height:850}}),site='https://wiki.nightcapgame.org/';
 const m=JSON.parse(fs.readFileSync(path.join(__dirname,'20261217-kunark-expeditions-v2.tar.json')))
 const keys=['',...Object.keys(m)]
 await p.goto(site);let results={}
 for(let i=0;i<keys.length;i+=5){
 Object.assign(results,await p.evaluate(async keys=>Object.fromEntries(await Promise.all(keys.map(async k=>{const r=await fetch('/'+k);const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',await r.arrayBuffer()))).map(n=>n.toString(16).padStart(2,'0')).join('');return [k,{code:r.status,sha:hash}]}))),keys.slice(i,i+5)))
 }
 const diff=keys.filter(k=>results[k].sha!==m[k||'index.html']||results[k].code!==200)
 console.log(keys.length,diff.slice(0,5));fs.writeFileSync(path.join(__dirname,'public-full.json'),JSON.stringify(results,null,2))
 if(diff.length)throw Error('Public differences')
 await p.goto(site+'search.html?q=kunark');await p.locator('#search-results a').first().waitFor();console.log((await p.locator('#search-results a').allTextContents()).slice(0,5))
 await p.goto(site+'kunark.html');await p.locator('article a[href="personal-progression.html"]').first().click();console.log(p.url(),(await p.locator('article').innerText()).includes('Master Yael'))
 }finally{await b.close()}
})()
