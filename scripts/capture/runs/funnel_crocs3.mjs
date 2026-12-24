import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire('/Users/binghong/Documents/deepseek-harness/default-workspace/ai-relearn-3d/package.json');
const { chromium } = require('playwright-core');
const OUT=new URL('../../../data/raw/captures/us-funnel/crocs', import.meta.url).pathname;
const events=[]; let step='init';
const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:false});
const ctx=await b.newContext({locale:'en-US',timezoneId:'America/Los_Angeles',viewport:{width:1366,height:900}});
const p=await ctx.newPage();
p.on('request',r=>{ if(/analytics\.tiktok\.com\/api\/v2\/pixel/.test(r.url())){ const pd=r.postData(); if(pd&&pd.includes('"event"')){ try{const j=JSON.parse(pd); events.push({step,t:new Date().toISOString(),event:j.event,event_id:j.event_id||null,callback:j.context?.ad?.callback||null,user_keys:Object.keys(j.context?.user||{}),props:j.properties||null});}catch(e){} } } });
async function look(tag){ await p.screenshot({path:`${OUT}/${tag}.png`}).catch(()=>{}); console.log(tag, 'url=',p.url(), 'events=',events.length); }
await p.goto('https://www.crocs.com/p/classic-clog/10001.html?cid=001',{waitUntil:'domcontentloaded',timeout:60000});
await p.waitForTimeout(20000);
// dismiss any popups
for(let i=0;i<2;i++){ try{ const btn=p.locator('button:has-text("Dismiss this popup"), button[aria-label="Close"], button:has-text("No, thanks")').first(); if(await btn.count()) await btn.click({timeout:2000}); }catch(e){} }
await p.waitForTimeout(1500);
await look('s4c-pdp');
// select size
let rs=0;
try{ const radio=p.getByRole('radio',{name:/Women's size 8, in stock/i}).first(); rs=await radio.count(); if(rs){ await radio.click({timeout:4000}); } }catch(e){ console.log('radioerr',String(e).slice(0,100)); }
console.log('radio count',rs);
await p.waitForTimeout(2500);
await look('s4d-size-selected');
// enumerate buttons
const btns = await p.locator('button').allTextContents().catch(()=>[]);
console.log('buttons:', btns.map(x=>x.trim()).filter(Boolean).slice(0,40).join(' | '));
let clicked=false;
for(const sel of ['button:has-text("Add to Cart")','button:has-text("Add To Cart")','button:has-text("Type to Add to Cart")']){
  const b2=p.locator(sel).first(); if(await b2.count() && await b2.isEnabled().catch(()=>false)){ try{ await b2.click({timeout:4000}); clicked=true; console.log('clicked',sel); break; }catch(e){ console.log('clickerr',String(e).slice(0,100)); } }
}
if(!clicked) console.log('no add button enabled');
await p.waitForTimeout(30000);
await look('s5c-after-add');
// cart page: click cart link or goto /cart
try{ const cartLink=p.locator('a:has-text("View cart"), a[href*="/cart"]').first(); if(await cartLink.count()){ await cartLink.click({timeout:3000}); } else { await p.goto('https://www.crocs.com/cart',{waitUntil:'domcontentloaded',timeout:60000}); } }catch(e){ await p.goto('https://www.crocs.com/cart',{waitUntil:'domcontentloaded',timeout:60000}).catch(()=>{}); }
await p.waitForTimeout(25000); await look('s6c-cart');
// checkout
let ck=false;
for(const sel of ['button:has-text("Checkout")','button:has-text("Check Out")','a:has-text("Checkout")','button:has-text("Proceed to Checkout")']){
  const el=p.locator(sel).first(); if(await el.count()){ try{ await el.click({timeout:4000}); ck=true; console.log('clicked checkout',sel); break; }catch(e){} }
}
console.log('checkout clicked',ck);
await p.waitForTimeout(25000); await look('s7c-checkout');
console.log('FINAL',p.url());
fs.writeFileSync(`${OUT}/pw-events3.json`,JSON.stringify(events,null,2));
console.log('events:',events.map(e=>`${e.step}:${e.event}`).join(' | '));
await b.close();
