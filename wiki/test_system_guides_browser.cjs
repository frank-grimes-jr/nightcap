// Exercise the guide on loopback with the enhanced public projection.
'use strict';
const assert=require('node:assert/strict');
const {chromium}=require('playwright');
const production=process.argv[2]==='--production';
const url=new URL('cultural-armor.html',production?'https://wiki.nightcapgame.org/':process.argv[2]||'http://127.0.0.1:8795/');
if(!production)assert.equal(url.hostname,'127.0.0.1');

(async()=>{
  const browser=await chromium.launch({channel:'chrome',headless:true});
  try{
    const page=await browser.newPage();
    const errors=[];
    page.setDefaultTimeout(15000);
    page.on('pageerror',e=>errors.push(e.message));
    let downloads=0;
    page.on('request',req=>{if(req.url().endsWith('/library-data/index.json'))downloads++;});
    const screenFits=async()=>{
      const widths=await page.evaluate(()=>[document.documentElement.scrollWidth,innerWidth]);
      assert(widths[0]<=widths[1]+1,'Overflow '+widths.join(' > '));
    };
    const current=page.locator('.waist-recipe:visible');
    for(const width of [1360,375,320]){
      await page.setViewportSize({width,height:850});
      const before=downloads;
      await page.goto(url.href);
      assert.equal(await current.count(),1);
      assert.match(await current.innerText(),/Field Plate Girdle.*#4375/);
      await screenFits();
      await page.locator('.grade-choice:visible').nth(1).click();
      assert.match(await current.innerText(),/Imbued Diamond/);
      await page.getByRole('button',{name:'Tailoring',exact:true}).click();
      assert.match(await current.innerText(),/Imbued Plains Pebble/);
      await page.locator('.grade-choice:visible').last().click();
      assert.match(await current.innerText(),/Infused Vale Boning/);
      assert.equal(downloads,before);
      await screenFits();
      await page.reload();
      assert.match(await current.innerText(),/Stormreaper Boned Belt/);
      await current.getByText('Full crafting tree and sources').click();
      await page.waitForSelector('.craft-tree');
      assert.match(await page.locator('.chosen-craft').innerText(),/Vale Sewing Kit/);
      assert.equal(await page.locator('#chosen-recipe option').count(),1041);
      await screenFits();
      const input=page.locator('.recipe-options input');
      await input.fill('luminant heraldic breastplate');
      assert.equal(await page.locator('#chosen-recipe').inputValue(),'5411');
      assert.match(await page.locator('.craft-tree').innerText(),/Sarnak Blood/);
      await page.getByRole('button',{name:'Shopping list'}).click();
      assert.match(await page.locator('.craft-tree').innerText(),/6 × Large Brick of High Quality Ore/);
      await page.getByLabel('Trade',{exact:true}).selectOption('Tailoring');
      assert.equal(await page.locator('.craft-tree').count(),0);
      await page.getByRole('button',{name:'Reset',exact:true}).click();
      await page.getByLabel('Class',{exact:true}).selectOption('Druid');
      await page.getByLabel('Deity',{exact:true}).selectOption('Karana');
      await page.getByLabel('Slot',{exact:true}).selectOption('Waist');
      await page.getByLabel('Grade',{exact:true}).selectOption('Mastercrafted');
      await page.getByLabel('Trade',{exact:true}).selectOption('Tailoring');
      assert((await page.locator('#chosen-recipe option').allTextContents()).every(s=>/Karana|Unrestricted/.test(s)));
      await page.locator('#chosen-recipe').selectOption('3311');
      assert.match(await page.locator('.chosen-craft').innerText(),/Karana/);
      await screenFits();
      await page.goto(url.href+'#kunark-cultural');
      await page.waitForSelector('#kunark-cultural[open]');
      assert.match(await page.locator('#kunark-cultural').innerText(),/125 HP/);
      await screenFits();
    }
    await page.goto('about:blank');
    await page.goto(url.href+'#craft-27826');
    await page.waitForSelector('.craft-tree');
    assert.match(await page.locator('.chosen-craft').innerText(),/Mithaniel Marr/);
    // A static release can overlap the previous reader during an update.
    await page.route('**/library-data/index.json',async route=>{
      const response=await route.fetch();
      const json=await response.json();
      delete json.ornaments;
      await route.fulfill({json});
    },{times:1});
    await page.goto(url.href+'?previous=1#craft-27826');
    await page.waitForSelector('.chosen-craft .parts');
    assert.match(await page.locator('.chosen-craft').innerText(),/Imbued Diamond/);
    assert.equal(await page.locator('.craft-tree').count(),0);
    await page.route('**/library-data/index.json',route=>route.abort());
    await page.goto(url.href+'?offline=1');
    await page.locator('.book-open').click();
    await page.waitForFunction(()=>document.body.textContent.includes('Ingredient sources are unavailable'));
    assert.match(await current.innerText(),/Sea Temper/);
    const plain=await browser.newPage({javaScriptEnabled:false});
    await plain.goto(url.href);
    assert.equal(await plain.locator('.waist-recipe:visible').count(),6);
    assert.deepEqual(errors,[]);
    console.log('PASS six recipes, 1041 choices, mobile and desktop, route changes, shopping totals, deep links, missing catalog and no-script reading');
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
