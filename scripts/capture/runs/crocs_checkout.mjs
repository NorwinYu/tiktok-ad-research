import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire('/Users/binghong/Documents/deepseek-harness/default-workspace/ai-relearn-3d/package.json');
const { chromium } = require('playwright-core');
const OUT=new URL('../../../data/raw/captures/us-funnel/crocs', import.meta.url).pathname;
const events=[]; let step='init';
const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:false});
const ctx=await b.newContext({locale:'en-US',timezoneId:'America/Los_Angeles',viewport:{width:1366,height:900}});
const p=await ctx.newPage();
p.on('request',r=>{ const u=r.url(); if(/analytics\.tiktok\.com\/api\/v2\/pixel/.test(u)){ const pd=r.postData(); try{const j=JSON.parse(pd||'{}'); events.push({step,t:new Date().toISOString(),event:j.event,event_id:j.event_id||null,callback:j.context?.ad?.callback||null,user_keys:Object.keys(j.context?.user||{}),props:j.properties||null});}catch(e){ events.push({step,err:String(e),url:u}); } } });
async function shot(tag){ await p.screenshot({path:`${OUT}/${tag}.png`}).catch(()=>{}); console.log(tag,'url=',p.url(),'ev=',events.map(e=>e.event).filter(Boolean).join(',')); }
await p.goto('https://www.crocs.com/p/classic-clog/10001.html?cid=001',{waitUntil:'domcontentloaded',timeout:60000});
await p.waitForTimeout(18000);
for(let i=0;i<3;i++){ try{ const btn=p.locator('button:has-text("Dismiss this popup"), button:has-text("No, thanks"), button[aria-label="Close"]').first(); if(await btn.count()){ await btn.click({timeout:2000}); await p.waitForTimeout(800);} }catch(e){} }
step='s4-pdp-pre'; await shot('t1-pdp');
try{ const radio=p.getByRole('radio',{name:/Women's size 8, in stock/i}).first(); if(await radio.count()){ await radio.click({timeout:4000}); console.log('size clicked'); } }catch(e){ console.log('size err',String(e).slice(0,80)); }
await p.waitForTimeout(2000);
step='s4-pdp-size';
try{ const b2=p.locator('button:has-text("Add to Cart")').first(); const en=await b2.isEnabled().catch(()=>false); console.log('add enabled',en); if(en){ await b2.click({timeout:5000}); console.log('add clicked'); } }catch(e){ console.log('add err',String(e).slice(0,100)); }
step='s5-addtocart'; await p.waitForTimeout(32000); await shot('t2-after-add');
// capture utag data layer events
try{ const dl=await p.evaluate(()=>JSON.stringify({url:location.href, utag: typeof window.utag, data: window.utag&&window.utag.data?Object.keys(window.utag.data).slice(0,30):null, tealium_event: window.utag&&window.utag.data?window.utag.data.tealium_event:null, cart: (window.utag&&window.utag.data&&window.utag.data.cart)?'has':null})); console.log('dl',dl); }catch(e){}
step='s6-cart';
await p.goto('https://www.crocs.com/cart',{waitUntil:'domcontentloaded',timeout:60000}).catch(e=>console.log('cartgoto',String(e).slice(0,80)));
await p.waitForTimeout(22000); await shot('t3-cart');
const txt=(await p.locator('body').innerText().catch(()=>'')).slice(0,900); console.log('CART TEXT:',txt.replace(/\n+/g,' | ').slice(0,600));
const btns=await p.locator('button, a').allTextContents().catch(()=>[]); console.log('BTNS:',btns.map(x=>x.trim().replace(/\n/g,' ')).filter(x=>x && x.length<40).slice(0,40).join(' || '));
// try checkout
step='s7-checkout';
let ck=false;
for(const sel of ['button:has-text("Checkout")','a:has-text("Checkout")','button:has-text("CHECKOUT")','a:has-text("Check Out")','button:has-text("Proceed to Checkout")','button:has-text("Secure Checkout")','a:has-text("Proceed to Checkout")','a:has-text("Checkout")']){
  const el=p.locator(sel).first(); if(await el.count()){ try{ await el.click({timeout:4000}); ck=true; console.log('clicked',sel); break; }catch(e){} }
}
console.log('ck',ck);
await p.waitForTimeout(28000); await shot('t4-checkout');
console.log('URL after checkout:',p.url());
const txt2=(await p.locator('body').innerText().catch(()=>'')).slice(0,700); console.log('CHECKOUT TEXT:',txt2.replace(/\n+/g,' | ').slice(0,500));
fs.writeFileSync(`${OUT}/events-checkout.json`,JSON.stringify(events,null,2));
console.log('EVENTS:',events.map(e=>`${e.step}:${e.event}`).join(' | '));
await b.close();
