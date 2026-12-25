const assert = require('node:assert/strict');
const {chromium}=require('playwright');
// Keep preview tests on loopback. Opt into read-only checks of the official wiki explicitly.
const production=process.argv[2]==='--production';
const base=new URL(production?'https://wiki.nightcapgame.org/':process.argv[2]||'http://127.0.0.1:8789/');
if(!production)assert.equal(base.hostname,'127.0.0.1');
(async()=>{
  const browser=await chromium.launch({channel:'chrome',headless:true});
  try{
    const page=await browser.newPage({viewport:{width:1360,height:900}});
    const errors=[];
    let requests=0;
    page.on('pageerror',e=>errors.push(e.message));
    page.on('request',r=>{if(r.url().endsWith('/library-data/index.json'))requests++;});
    const go=async route=>{
      const r=await page.goto(new URL(route,base).href);
      assert.equal(r.status(),200);
      assert.equal(new URL(r.url()).origin,base.origin);
      if(route.startsWith('search'))await page.waitForSelector('#search-results>li',{timeout:21000});
      const width=await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth);
      assert(width<=1,route+' overflows by '+width+'px');
    };
    const first=page.locator('#search-results>li').first();
    await go('');
    assert.equal(requests,0);
    await page.keyboard.press('/');
    await page.fill('#quick-query','how do augments evolve');
    await page.waitForSelector('#quick-results li');
    assert.equal(await page.locator('#quick-results a').first().getAttribute('href'),'augments.html');
    await page.keyboard.press('Escape');
    await go('search.html?kind=item&id=623887');
    assert.match(await first.innerText(),/Heroic WIS/);
    assert.match(await first.innerText(),/3 × Infused High Quality Rings/);
    assert.match(await first.innerText(),/Sarnak Blood/);
    // The richer reader and its UI release separately from the older projection.
    if(await first.locator('.craft-layout').count()){
      assert.match(await first.innerText(),/Enchant Steel.*Enchanter 46/);
      assert.match(await first.innerText(),/Imbue Diamond.*Cleric 29/);
      assert.match(await first.innerText(),/Haldra.*East Commonlands/);
      const source=first.locator('.craft-line').filter({hasText:'3 × Sarnak Blood'}).first();
      await source.locator('summary').click();
      await source.getByRole('searchbox').fill('Burning');
      await source.locator('.source-list .supply:visible').first().waitFor();
      assert.match(await source.innerText(),/Burning/);
      await source.locator('summary').click();
      await first.getByRole('button',{name:'Shopping list'}).click();
      assert.equal(await first.getByText('1 × Smithy Hammer',{exact:true}).count(),1);
      assert.match(await first.innerText(),/6 × Large Brick of High Quality Ore/);
      await first.getByRole('button',{name:'Crafting tree'}).click();
      await first.getByLabel('Source for Leather Padding').selectOption('r2874');
      assert.match(await first.innerText(),/Low Quality Bear Skin/);
      const fits=first.locator('.fits');
      await fits.getByRole('searchbox').fill('Bastion');
      assert.match(await fits.innerText(),/Prismatic Dragonstone of Bastion/);
      assert.doesNotMatch(await fits.innerText(),/of Embers/);
      await fits.getByLabel('Augment quality').selectOption({index:3});
      assert.match(await fits.innerText(),/Bastion \(Ascended\)/);
      await fits.getByRole('searchbox').fill('Cinder of the Ashen');
      assert.match(await fits.innerText(),/Cinder of the Ashen Compact \(Ascension\)/);
      await fits.getByRole('searchbox').fill('ornaments');
      assert.match(await fits.innerText(),/Type 21/);
      console.log('PASS farm filter, spell levels, route switch, tools, shopping totals and matching augments');
    }
    const before=requests;
    await first.getByText('Type 7',{exact:true}).click();
    await page.waitForSelector('.tier-values');
    assert.equal(await page.locator('select[name=slot]').inputValue(),'Chest');
    await page.selectOption('select[name=slot]','Waist');
    assert.equal(await page.locator('#search-results>li').count(),18);
    assert.equal(await first.locator('.tier-values').count(),4);
    await page.goBack();
    await page.waitForFunction(()=>document.querySelector('select[name=slot]')?.value==='Chest');
    await page.goBack();
    await page.waitForFunction(()=>document.querySelector('#search-results')?.textContent.includes('Sarnak Blood'));
    assert.equal(before,requests);
    await go('search.html?kind=mechanic&q=how+do+augments+evolve');
    assert.equal(await first.locator('a').first().getAttribute('href'),'augments.html');
    await go('search.html?kind=item&faith=Mithaniel+Marr');
    assert.match(await page.locator('#search-status').innerText(),/24 results/);
    await page.locator('#pager a').last().click();
    await page.waitForFunction(()=>document.querySelector('#search-status').textContent.includes('21–24'));
    await go('search.html?kind=item&id=623887');
    assert.match(await first.innerText(),/86 AC.*155 HP.*105 MANA/i);
    console.log('PASS full mechanics search, 24 deity-filtered results, pagination, tuned armor and socket navigation');
    await page.setViewportSize({width:375,height:800});
    for(const route of ['','systems.html','augments.html','cultural-armor.html','search.html?kind=item&id=623887','search.html?kind=spell&q=Complete+Heal','search.html?kind=npc&q=Artisan+Veyra','search.html?kind=recipe&q=Sarnak+Blood+Kunark']){
      await go(route);
      if(route.includes('spell'))assert.match(await first.innerText(),/Cleric 39/);
      if(route.includes('npc'))assert.match(await first.innerText(),/Artisan Veyra/);
      if(route.includes('recipe'))assert.equal(await page.locator('#search-results>li').count(),14);
    }
    if(!production){
      await go('search.html?kind=recipe&id=5411');
      assert.match(await first.innerText(),/Sarnak Blood/);
      await first.getByText('Augments ↓',{exact:true}).click();
      await page.waitForFunction(()=>location.hash==='#fits');
      await first.locator('.fits button:visible').first().click();
      assert(await first.locator('.fit-list').first().locator('.fit-row').count()>=12);
      await go('search.html?kind=item&id=22519');
      assert.match(await first.innerText(),/Farm.*Sarnak/i);
      await first.locator('.supply a[href*="kind=npc"]').first().click();
      await page.waitForFunction(()=>document.querySelector('#search-results')?.textContent.includes('Drops'));
      await page.fill('#wiki-search','Luminant Heraldic Breastplate');
      await page.press('#wiki-search','Enter');
      await page.waitForFunction(()=>document.querySelector('#search-results a')?.href.includes('id=623887'));
      await page.waitForSelector('.craft-main');
      await go('search.html?kind=spell&id=1895');
      assert.match(await first.innerText(),/Creates.*Imbued Diamond/s);
    }
    await go('search.html?kind=npc&q=Phara+Dar');
    await page.selectOption('select[name=zone]','veeshan');
    assert.equal(await first.locator('a[href*="dragon="]').first().getAttribute('href'),'loot-finder.html?dragon=108510');
    if(production){
      const label=page.locator('#freshness');
      assert.doesNotMatch(await label.innerText(),/unavailable|overdue/i);
      console.log('Live capture label',await label.innerText());
    }
    await page.route('**/library-data/index.json',route=>route.abort());
    await go('search.html?q=cultural+armor');
    assert.equal(await first.locator('a').first().getAttribute('href'),'cultural-armor.html');
    assert.match(await page.locator('#freshness').innerText(),/unavailable/);
    assert.deepEqual(errors,[]);
    console.log('PASS desktop, phone, quick search, tiers, subcombines, Back, filter reuse and guide fallback');
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
