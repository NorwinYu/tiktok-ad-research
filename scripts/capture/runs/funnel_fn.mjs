import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire('/Users/binghong/Documents/deepseek-harness/default-workspace/ai-relearn-3d/package.json');
const { chromium } = require('playwright-core');
const OUT=new URL('../../../data/raw/captures/us-funnel/fashionnova', import.meta.url).pathname;
const ev=[]; let step='init';
const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:false});
const ctx=await b.newContext({locale:'en-US',timezoneId:'America/Los_Angeles',viewport:{width:1366,height:900}});
const p=await ctx.newPage();
p.on('request',r=>{ const u=r.url(); if(/ldpsh\.fashionnova\.com\/tag|analytics\.tiktok\.com\/api\/v2\/pixel/.test(u)){ const pd=r.postData()||''; let name=null, eid=null; try{ if(u.includes('/tag')){ const m=u.match(/name=([^&]+)/); name=m?decodeURIComponent(m[1]):null; const j=JSON.parse(pd); eid=j.eventId||j.event_id||null; } else { const j=JSON.parse(pd); name=j.event; eid=j.event_id||null; } }catch(e){} ev.push({step,t:new Date().toISOString(),kind:u.includes('ldpsh')?'server_tag':'pixel',name,eid,raw:pd.slice(0,300)}); } });
async function shot(tag){ await p.screenshot({path:`${OUT}/${tag}.png`}).catch(()=>{}); console.log(tag,'url=',p.url(),'events=',ev.map(e=>e.step+':'+e.name).join(',')); }
await p.goto('https://www.fashionnova.com/?utm_source=tiktok&utm_medium=paid_social&utm_campaign=se_research_test&ttclid=E.C.P.TESTCLICKID123',{waitUntil:'domcontentloaded',timeout:60000});
await p.waitForTimeout(16000); step='s0-landing'; await shot('fn_s0');
// dismiss popup
for(let i=0;i<2;i++){ for(const f of p.frames()){ try{ const btn=f.getByRole('button',{name:/Dismiss this popup/i}).first(); if(await btn.count()){ await btn.click({timeout:2000}); await p.waitForTimeout(500); } }catch(e){} } try{ const c=p.getByRole('button',{name:/^Close$/i}).first(); if(await c.count() && await c.isVisible()){ await c.click({timeout:2000}); await p.waitForTimeout(400);} }catch(e){} }
step='s4-pdp';
await p.goto('https://www.fashionnova.com/products/erin-contrast-ruched-maxi-dress?color=black-white&utm_source=tiktok&utm_medium=paid_social&utm_campaign=se_research_test&ttclid=E.C.P.TESTCLICKID123',{waitUntil:'domcontentloaded',timeout:60000}).catch(e=>console.log('pdp err',String(e).slice(0,80)));
await p.waitForTimeout(16000); await shot('fn_s4');
const btns=await p.locator('button, [role=radio], a').allTextContents().catch(()=>[]);
console.log('BTNS', [...new Set(btns.map(x=>x.replace(/\s+/g,' ').trim()).filter(x=>/size|add|bag|cart|select|x-small|small|medium|large/i.test(x)))].slice(0,20).join(' || '));
// select size via button text (e.g., 'S','M','L' or numeric)
let sized=false;
for(const re of [/^S$/i,/^M$/i,/^Small$/i,/^Medium$/i,/^4$/i,/^6$/i,/^8$/i]){
  const el=p.getByRole('button',{name:re}).first(); if(await el.count()){ try{ await el.click({timeout:2500}); sized=true; console.log('size',re); break; }catch(e){} }
}
if(!sized) console.log('no size button matched');
await p.waitForTimeout(1000);
// add to cart
let added=false;
for(const re of [/add to bag/i,/add to cart/i,/^add$/i]){
  const el=p.getByRole('button',{name:re}).first(); if(await el.count()){ try{ await el.click({timeout:3000}); added=true; console.log('clicked',re); break; }catch(e){ console.log('clerr',String(e).slice(0,80)); } }
}
console.log('added',added);
step='s5-addtocart'; await p.waitForTimeout(14000); await shot('fn_s5');
// cart page
step='s6-cart'; await p.goto('https://www.fashionnova.com/cart',{waitUntil:'domcontentloaded',timeout:60000}).catch(e=>console.log('cart err',String(e).slice(0,80)));
await p.waitForTimeout(14000); await shot('fn_s6');
const cartTxt=(await p.locator('body').innerText().catch(()=>'')).replace(/\n+/g,' | '); console.log('CART:',cartTxt.slice(0,260));
// checkout
step='s7-checkout'; let ck=false;
for(const re of [/checkout/i,/check out/i,/proceed to checkout/i]){ const el=p.getByRole('link',{name:re}).first(); const el2=p.getByRole('button',{name:re}).first(); const t=(await el2.count())?el2:el; if(await t.count()){ try{ await t.click({timeout:4000}); ck=true; console.log('ck clicked',re); break; }catch(e){} } }
console.log('ck',ck);
await p.waitForTimeout(16000); await shot('fn_s7'); console.log('FINAL',p.url());
const t2=(await p.locator('body').innerText().catch(()=>'')).replace(/\n+/g,' | '); console.log('CHECKOUT TEXT:',t2.slice(0,400));
fs.writeFileSync(`${OUT}/pw-events.json`,JSON.stringify(ev,null,2));
console.log('EVENTS:',ev.map(e=>e.step+':'+e.kind+':'+e.name).join(' | '));
await b.close();
