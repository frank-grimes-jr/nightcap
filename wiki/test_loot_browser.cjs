// Run against the built wiki and a local Kunark loot_refresh.py --output directory.
const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs'), path=require('node:path');
const [site,preview,output]=process.argv.slice(2);
const index=JSON.parse(fs.readFileSync(path.join(preview,'loot-data/current/index.json')));
const url='https://wiki.nightcapgame.org/loot-finder.html';
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});
 try{
  const page=await browser.newPage(), errors=[];
  page.setDefaultTimeout(6000);
  page.on('pageerror',e=>errors.push(e.message));
  page.on('console',m=>{if(m.type()==='error')errors.push(m.text());});
  let fail=false, legacy=false;
  await page.route('**/*',route=>{
   const {origin,pathname}=new URL(route.request().url());
   assert.equal(origin,new URL(url).origin);
   if(pathname==='/loot-data/current/index.json'){
    if(fail)return route.fulfill({json:{schema:99}});
    if(legacy)return route.fulfill({json:{...index,extra_stats:undefined,zone_rates:undefined}});
   }
   const file=path.join(pathname.startsWith('/loot-data/')?preview:site,pathname.slice(1));
   return route.fulfill({path:file});
  });
  const input=id=>page.locator('#loot-'+id);
  const select=(id,value)=>input(id).selectOption(value);
  const results=page.locator('#loot-results tbody tr');
  const load=async (suffix='')=>{
   await page.goto(url+suffix);
   if(fail)await input('retry').waitFor();
   else if(new URL(page.url()).searchParams.has('item'))await page.waitForSelector('#loot-item[aria-busy=false]');
   else await page.waitForSelector('#loot-results[aria-busy=false]');
  };
  const checkWidth=async width=>{
   const overflow=await page.evaluate(()=>document.documentElement.scrollWidth-document.documentElement.clientWidth);
   assert.ok(overflow<=1,'page overflow at '+width+' by '+overflow);
   for(const name of ['query','class','slot','stat','quality','zone']){
    const box=await input(name).boundingBox();
    assert.ok(box && box.x>=0 && box.x+box.width<=width,name+' '+width);
   }
  };
  await load();
  assert.equal(await page.locator('select#loot-dragon').count(),0);
  assert.equal(await input('dragon').getAttribute('href'),'kunark-raids.html#dragon-loot');
  assert.equal(await page.locator('#loot-stat option').count(),32);
  assert.equal(await results.count(),20);
  await input('query').focus();
  for(const id of ['class','slot','stat','quality','zone']){
   await page.keyboard.press('Tab');
   assert.equal(await page.evaluate(()=>document.activeElement.id),'loot-'+id);
  }
  await select('class','3');
  await select('slot','15');
  await select('stat','awis');
  await select('quality','3');
  await select('zone','hateplaneb');
  await input('query').fill('RiNg');
  assert.ok(await results.count()>=2);
  assert.match(await input('results').innerText(),/Ring of Pureblood/);
  for(const width of [1440,1024,768,390,320]){
   await page.setViewportSize({width,height:900});
   await checkWidth(width);
   await page.screenshot({path:path.join(output,'finder-'+width+'.png')});
  }
  await page.setViewportSize({width:1440,height:920});
  const shared=page.url();
  await page.reload();
  await results.first().waitFor();
  assert.equal(await input('stat').inputValue(),'awis');
  await results.first().locator('a').click();
  await page.waitForSelector('#loot-detail .loot-sources');
  assert.equal(await page.locator('.loot-zone-title').first().innerText(),index.zones.hateplaneb);
  await input('back').click();
  assert.equal(page.url(),shared);
  await input('query').fill('No such item 999');
  assert.equal(await results.count(),0);
  assert.match(await input('results').innerText(),/No items/);
  await input('reset').click();
  for(const id of ['query','class','slot','stat','quality','zone'])assert.equal(await input(id).inputValue(),'');
  await select('stat','haste');
  const scores=(await page.locator('#loot-results tbody strong').allTextContents()).map(Number);
  assert.equal(scores.length,20);
  assert.ok(scores.every((v,i)=>v>0 && (!i||scores[i-1]>=v)));
  await input('next').click();
  assert.match(page.url(),/stat=haste&page=2/);
  await input('query').fill('1365');
  assert.equal(await results.count(),1);
  assert.equal(await results.locator('strong').innerText(),'21');
  assert.ok(!page.url().includes('page='));
  await input('reset').click();
  await select('class','3');
  await page.locator('#loot-more summary').click();
  await select('second','2');
  await select('third','1');
  await select('match','all');
  await input('level').fill('30');
  assert.match(page.url(),/classes=3%2C2%2C1&match=all&level=30/);
  await input('reset').click();
  await load('?dragon=94009&sort=rate');
  assert.match(await input('source-limit').innerText(),/Severilous/);
  await input('all-sources').click();
  assert.ok(!page.url().includes('dragon='));
  await load('?classes=3&slot=20&stat=haste&quality=0&zone=gukbottom&q=silk');
  assert.match(await input('results').innerText(),/Flowing Black Silk Sash/);
  const single=await results.count();
  assert.equal(single,1);
  await select('zone','guktop');
  assert.equal(await results.count(),0);
  await load('?item=601541');
  const drops=page.locator('.loot-sources');
  await drops.waitFor();
  const revenants=drops.locator('tr').filter({hasText:'a forlorn revenant'});
  assert.equal(await revenants.count(),2);
  const enc=revenants.filter({hasText:'Enchanter'});
  assert.equal(await enc.locator('.loot-npc-level').innerText(),'56–60');
  assert.equal(await enc.locator('.loot-rate').innerText(),'0.10%');
  assert.equal(await enc.locator('details[open]').count(),0);
  assert.equal(await drops.locator('.loot-zone-title').count(),1);
  assert.ok(!(await drops.innerText()).includes('NPC #'));
  for(const width of [1440,768,390,320]){
   await page.setViewportSize({width,height:930});
   await drops.scrollIntoViewIfNeeded();
   await page.screenshot({path:path.join(output,'drops-'+width+'.png')});
   await enc.locator('summary').focus();
   await page.keyboard.press('Enter');
   await enc.locator('code').first().waitFor();
   assert.match(await enc.locator('code').first().innerText(),/^\/loc /);
   const coords=await enc.locator('code').allInnerTexts();
   assert.equal(new Set(coords).size,coords.length);
   assert.ok(coords.length>=9);
   assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth-window.innerWidth),0);
   await page.keyboard.press('Enter');
   await enc.locator('code').first().waitFor({state:'hidden'});
  }
  await load('?item=1029&zone=butcher');
  await drops.waitFor();
  assert.equal(await drops.locator('.loot-zone-title').count(),4);
  assert.equal(await drops.locator('.loot-zone-title').first().innerText(),index.zones.butcher);
  await load('?item=17122');
  await drops.waitFor();
  assert.match(await drops.innerText(),/Quest encounter/);
  assert.ok(!(await drops.innerText()).includes('/loc 0, 0, 0'));
  fail=true;
  await load('?stat=haste&q=sash');
  fail=false;
  await input('retry').click();
  await results.first().waitFor();
  assert.equal(await input('stat').inputValue(),'haste');
  legacy=true;
  await load('?zone=gukbottom');
  assert.equal(await page.locator('#loot-stat option').count(),5);
  assert.match(await input('results').innerText(),/Best overall/);
  assert.deepEqual(errors,[]);
  console.log('Passed desktop, tablet, phone, keyboard, combined search, stat ranking, paging, history, grouped NPCs, location disclosures, raid links, retries and legacy index');
 }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
