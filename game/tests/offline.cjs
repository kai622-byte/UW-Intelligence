// Optional development test. Requires Playwright and its Chromium browser.
// Set BROWSER_PATH to use a different local Chromium. No server is started.
const {chromium} = require('playwright');
const assert = require('node:assert/strict');
const {pathToFileURL} = require('node:url');
const path = require('node:path');
const cases = require('../cases.js');
const url=pathToFileURL(path.resolve(__dirname,'../index.html')).href;
const clean=[
  { calls:[1,3], calc:['$67,500'], p:[1,0], c:[0,2,2,1], sources:['0-1','2-0'] },
  { calls:[0,2], calc:['.40','0.80'], p:[2,2], c:[2,1,1,1], sources:['0-0','2-0'] },
  { calls:[0,1], calc:['12','25','11'], p:[2,1], c:[0,1,2,1], sources:['0-1','3-1'] }
];
async function play(browser, width, height) {
  const ctx=await browser.newContext({offline:true,viewport:{width,height},reducedMotion:'reduce'});
  const page=await ctx.newPage(), errors=[];
  page.setDefaultTimeout(3500);
  page.on('pageerror',err=>errors.push(String(err)));
  page.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())});
  page.on('requestfailed',r=>errors.push(r.url()));
  const loc=act=>page.locator('[data-act="'+act+'"]').first();
  const click=act=>loc(act).click();
  const esc=()=>page.keyboard.press('Escape');
  const shot=async(name)=>{
    if(process.env.SHOTS)await page.screenshot({path:path.join(process.env.SHOTS,'na-'+width+'-'+name+'.png'),fullPage:!await page.locator('dialog').isVisible()});
  };
  const layout=async(label)=>{
    const overflow=await page.evaluate(()=>[document.documentElement.scrollWidth-innerWidth,...[...document.querySelectorAll('dialog[open],.option,.steps,.scene-bar,.marker,.workspace,.case-head,.notes,.paper,.field')].filter(e=>!e.matches('.marker')).map(e=>e.scrollWidth-e.clientWidth)]);
    assert(Math.max(...overflow)<3,width+' '+label+' overflow '+overflow);
  };
  const checkInput=async(values)=>{
    for(let i=0;i<values.length;i++)await page.locator('[data-num="'+i+'"]').fill(values[i]);
    await page.locator('button:not([type])').click();
  };
  try {
    await page.goto(url);
    await click('guide');await layout('guide');await esc();
    await click('cases');assert(await loc('case:1').isDisabled());await esc();
    for(const [id,config] of clean.entries()){
      const c=cases[id];
      assert.equal(await page.locator('h1').innerText(),c.name);
      await layout('investigation '+id);await shot('home'+id);
      await click('definition:4'); assert((await page.locator('dialog').innerText()).includes('Attachment')); await esc();
      const overlaps = await page.evaluate(()=>{
        const a=document.querySelector('.caption').getBoundingClientRect();
        return [...document.querySelectorAll('.marker')].some(m=>{
          const b=m.getBoundingClientRect();
          return !(a.right<b.left || b.right<a.left || a.bottom<b.top || b.bottom<a.top);
        });
      });
      assert(!overlaps, 'Hint obscures marker in case '+id);
      assert(await loc('stage:1').isDisabled());
      for(let i=0;i<5;i++){
        await click('spot:'+i);
        await layout('spot '+i);
        if(i===0) {
          await click('pin:1,0-0');
          assert.equal(await loc('pin:1,0-0').getAttribute('aria-pressed'),'true');
          await layout('pin');
          await shot('pin'+id);
        }
        if(config.calls.includes(i)){
          await click('call:'+i);
          assert((await page.locator('dialog').innerText()).includes(c.spots[i].call.record.title));
          await layout('call '+i);
        }
        if(i===1){
          await page.locator('dialog button[data-act^="refs:"]').click();
          const ref=c.spots[i].refs[0];
          assert((await page.locator('dialog').innerText()).includes('Row '+(ref+5)));await shot('coach'+id);
          await esc();
          assert.equal(await page.locator('#modalTitle').innerText(),c.spots[i].name);
        }
        await esc();
      }
      await click('log');await page.locator('dialog [data-act="spot:2"]').click();await click('back');await esc();
      await click('begin');
      const calc=async()=>{
        await checkInput(config.calc);
        assert((await page.locator('.solution').innerText()).includes('20/20'));
        await page.locator('#slider0').press('ArrowRight');await click('baseline');
        if(id===2) {
          await page.locator('#slider0').press('ArrowLeft');
          await page.locator('#slider0').press('ArrowLeft');
          await page.locator('#slider0').press('ArrowLeft');
          assert((await page.locator('#sandbox').innerText()).includes('$25M'));
          await click('baseline');
        }
        await layout('sliders');await shot('calc'+id);await click('next');
      };
      if(id!==1)await calc();
      const choose=async(picks,source)=>{
        for(const n of picks){
          await layout('terms');
          await click('choose:'+n);
          await click('next');
        }
        await click('cite:'+source);await layout('cite');await shot('cite'+id);
        await click('next');
      };
      await choose(config.p,config.sources[0]);
      await page.reload();
      assert.equal(await page.locator('[aria-current="step"]').first().innerText().then(s=>s.includes('Casualty')),true);
      if(id===1)await calc();
      await shot('casualty'+id);
      await choose(config.c,config.sources[1]);
      await layout('summary');await shot('review'+id);
      await click('file');
      assert((await page.locator('.total').innerText()).startsWith('100'));
      await layout('debrief');await shot('debrief'+id);
      if(id===0){
        await click('revise:2');await click('choose:1');
        await click('page:4');await click('cite:1-0');await click('next');await click('file');
        assert((await page.locator('.total').innerText()).startsWith('86'));
      }
      if(id<2)await click('case:'+(id+1));
    }
    assert((await page.locator('.campaign').innerText()).includes('300/300'));
    await click('cases');await click('case:0');
    await click('restart');await click('reset');
    await click('begin');await click('call:0');await esc();
    for(let i=1;i<5;i++){await click('spot:'+i);await click('call:'+i);await esc();}
    await click('begin');
    await checkInput(['81000']);
    assert((await page.locator('#feedback').innerText()).includes('Retry'));
    await checkInput(['67500']);
    assert((await page.locator('.solution').innerText()).includes('16/20'));
    await click('restart');await page.locator('dialog summary').click();await click('resetAll');
    await page.reload();assert(await loc('stage:1').isDisabled());
    await click('cases');assert(await loc('case:1').isDisabled());await esc();
    await loc('spot:3').focus();await page.keyboard.press('Enter');await esc();
    assert.equal(await page.evaluate(()=>document.activeElement.dataset.act),'spot:3');
    await click('begin');await click('solution');assert((await page.locator('.solution').innerText()).includes('8/20'));
    await click('stage:0');await click('spot:4');
    await page.locator('dialog .definition').first().click();await esc();
    assert((await page.locator('dialog').innerText()).includes('Front office'));await esc();
    await click('begin');await click('page:1');await click('choose:1');await click('next');await click('choose:0');await click('next');
    await click('cite:4-0');await click('next');
    for(const n of [1,0,2,0]){await click('choose:'+n);await click('next');}
    await click('cite:3-0');await click('next');await click('file');
    assert((await page.locator('main').innerText()).includes('unread'));
    assert((await page.locator('main').innerText()).includes('never obtained'));
    await click('revise:2');await click('review');
    await page.locator('dialog [data-act="edit:2,2"]').click();
    assert.equal(await page.locator('.workspace h2').innerText(),'Commercial auto');
    await click('review');await click('file');
    assert.deepEqual(errors,[]);
    console.log(width+'×'+height+' passed all three cases offline, reload, revision, restart, solution and keyboard checks.');
  }catch(e){
    console.error('Browser errors',errors);
    await shot('failure');
    throw e;
  }finally{await ctx.close()}
}
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.BROWSER_PATH||undefined});
  try {
    for(const [width,height] of [[1366,768],[980,920],[390,844],[320,640]]) await play(browser,width,height);
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
