import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire('/Users/binghong/Documents/deepseek-harness/default-workspace/ai-relearn-3d/package.json');
const { chromium } = require('playwright-core');
const OUT=new URL('../../../data/raw/captures/us-funnel/crocs', import.meta.url).pathname;
const events = [];
const b = await chromium.launch({ executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless:false });
const ctx = await b.newContext({ locale:'en-US', timezoneId:'America/Los_Angeles', viewport:{width:1366,height:900} });
const p = await ctx.newPage();
p.on('request', r=>{ if(/analytics\.tiktok\.com\/api\/v2\/pixel/.test(r.url())){ const pd=r.postData(); try{ const j=JSON.parse(pd||'{}'); events.push({step:currentStep,url:r.url(),event:j.event,event_id:j.event_id,user_keys:Object.keys(j.context?.user||{}),callback:j.context?.ad?.callback||null,properties:j.properties||null,raw:j}); }catch(e){ events.push({step:currentStep,url:r.url(),parse_error:String(e)}); } } });
let currentStep='init';
async function snap(step){ currentStep=step; await p.screenshot({path:`${OUT}/${step}-pw.png`}).catch(()=>{}); }
await p.goto('https://www.crocs.com/p/classic-clog/10001.html?cid=001', {waitUntil:'domcontentloaded', timeout:60000});
await p.waitForTimeout(15000);
// dismiss popup iframe button
try{ const fr = p.frameLocator('iframe').first(); const btn = fr.getByRole('button',{name:/Dismiss this popup/i}); if(await btn.count()){ await btn.click({timeout:3000}); } }catch(e){}
await p.waitForTimeout(1000);
await snap('s4b-pdp-2');
console.log('step1 events', events.length);
// select size
try{ const radio = p.getByRole('radio', {name:/Women's size 8, in stock/i}).first(); if(await radio.count()){ await radio.click({timeout:4000}); } else console.log('no radio'); }catch(e){ console.log('radio err', String(e).slice(0,100)); }
await p.waitForTimeout(2000);
// find add to cart button
let added=false;
for(const re of [/Add to Cart/i,/Add to Bag/i,/Type to Add to Cart/i]){
  const btn = p.getByRole('button',{name:re}).first();
  if(await btn.count()){ try{ await btn.click({timeout:4000}); added=true; break; }catch(e){} }
}
console.log('added', added);
if(added){ await p.waitForTimeout(8000); await snap('s5-add-to-cart'); console.log('after add events', events.length); }
// cart
try{ await p.goto('https://www.crocs.com/cart', {waitUntil:'domcontentloaded', timeout:60000}); await p.waitForTimeout(12000); await snap('s6-cart'); console.log('cart events', events.length); }catch(e){ console.log('cart err', String(e).slice(0,120)); }
// checkout
try{ const btn = p.getByRole('button',{name:/checkout/i}).first(); if(await btn.count()){ await btn.click({timeout:5000}); } else { const l=p.getByRole('link',{name:/checkout/i}).first(); if(await l.count()) await l.click({timeout:5000}); } }catch(e){ console.log('checkout err', String(e).slice(0,120)); }
await p.waitForTimeout(12000); await snap('s7-checkout-start');
console.log('final url', p.url());
fs.writeFileSync(`${OUT}/pw-events.json`, JSON.stringify(events,null,2));
console.log('total events', events.length, events.map(e=>e.step+':'+e.event).join(' | '));
await b.close();
