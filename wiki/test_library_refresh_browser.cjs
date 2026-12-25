'use strict';
// Simulate a new generation entirely inside a loopback test browser.
const assert=require('node:assert/strict');
const {chromium}=require('playwright');
const base=new URL(process.argv[2]||'http://127.0.0.1:8796/');
assert.equal(base.hostname,'127.0.0.1');

(async()=>{
  const browser=await chromium.launch({channel:'chrome',headless:true});
  try{
    const page=await browser.newPage({viewport:{width:1360,height:900}});
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    page.setDefaultTimeout(20000);
    await page.clock.install();
    for(const path of ['cultural-armor.html#craft-5411','search.html?kind=item&id=623887']){
      let requests=0;
      await page.route('**/library-data/index.json',async route=>{
        requests++;
        const response=await route.fetch();
        if(requests===1)return route.fulfill({response});
        const json=await response.json();
        json.captured=new Date(Date.parse(json.captured)+900000).toISOString();
        const recipe=json.recipe.find(r=>r.id===5411);
        recipe.inputs.find(([key])=>key===23853)[1]=4;
        const blood=json.item.find(x=>x.id===22519);
        const npc=json.npc.find(x=>x.id===blood.farm[0][0]);
        npc.name='Changed farmer';
        for(const fit of Object.values(json.rewardFits))if(fit[0]===64)fit[1]=4;
        return route.fulfill({json});
      });
      await page.goto(new URL(path,base).href);
      await page.waitForSelector('.craft-tree');
      assert.match(await page.locator('.craft-tree').innerText(),/3 × Infused High Quality Rings/);
      assert.match(await page.locator('.fit-results').innerText(),/Type 7 · Gems/);
      if(path.startsWith('cultural'))await page.getByLabel('Search recipes').fill('luminant heraldic breastplate');
      await page.getByRole('button',{name:'Shopping list'}).click();
      await page.getByLabel('Augment quality').selectOption({index:1});
      assert.match(await page.locator('.craft-tree').innerText(),/6 × Large Brick of High Quality Ore/);
      assert.match(await page.locator('.craft-tree').innerText(),/3 × Blue Diamond/);
      await page.clock.fastForward(13*60*1000);
      assert.equal(requests,1);
      await page.clock.fastForward(3*60*1000);
      await page.waitForFunction(()=>document.querySelector('.craft-tree')?.textContent.includes('Changed farmer'));
      assert.equal(requests,2);
      assert.match(await page.locator('.craft-tree').innerText(),/4 × Blue Diamond/);
      assert.doesNotMatch(await page.locator('.fit-results').innerText(),/Type 7 · Gems/);
      assert.equal(await page.getByLabel('Augment quality').evaluate(el=>el.selectedIndex),1);
      if(path.startsWith('cultural'))assert.equal(await page.getByLabel('Search recipes').inputValue(),'luminant heraldic breastplate');
      await page.unroute('**/library-data/index.json');
    }
    await page.goto(new URL('build-lab.html',base).href);
    const spells=await page.locator('#lab-actions').innerText();
    assert.match(spells,/Heat Blood[\s\S]*Instant/);
    assert.match(spells,/Light Healing[\s\S]*113 healing/);
    await page.locator('#lab-ha').fill('100');
    await page.locator('#lab-ha').press('Tab');
    assert.match(await page.locator('#lab-actions').innerText(),/190 healing/);
    assert.deepEqual(errors,[]);
    console.log('PASS open item and recipe refresh, updated quantities, farm and fits, retained choices and Build Lab');
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
