import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire('/Users/binghong/Documents/deepseek-harness/default-workspace/ai-relearn-3d/package.json');
const { chromium } = require('playwright-core');
const OUT=new URL('../../../data/raw/captures/us-funnel/crocs', import.meta.url).pathname;
const events=[]; let step='init';
const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:false});
const ctx=await b.newContext({locale:'en-US',timezoneId:'America/Los_Angeles',viewport:{width:1366,height:900}});
const p=await ctx.newPage();
p.on('request',r=>{ const u=r.url(); if(/analytics\.tiktok\.com\/api\/v2\/pixel/.test(u)){ const pd=r.postData(); try{const j=JSON.parse(pd||'{}'); events.push({step,t:new Date().toISOString(),event:j.event,event_id:j.event_id||null,callback:j.context?.ad?.callback||null,user_keys:Object.keys(j.context?.user||{}),props:j.properties||null});}catch(e){} } });
async function shot(tag){ await p.screenshot({path:`${OUT}/${tag}.png`}).catch(()=>{}); }
async function closePopups(){
  // iframes
  for(const f of p.frames()){ if(f===p.mainFrame()) continue; try{ const btn=f.getByRole('button',{name:/Dismiss this popup|Close/i}).first(); if(await btn.count()) await btn.click({timeout:2000}); }catch(e){} }
  // main frame popup close buttons
  for(let i=0;i<3;i++){ try{ const btn=p.getByRole('button',{name:/Dismiss this popup|^Close$/i}).first(); if(await btn.count() && await btn.isVisible()){ await btn.click({timeout:2000}); await p.waitForTimeout(600); } else break; }catch(e){ break; } }
}
await p.goto('https://www.crocs.com/p/classic-clog/10001.html?cid=001',{waitUntil:'domcontentloaded',timeout:60000});
await p.waitForTimeout(12000);
// cookie banner accept
try{ const acc=p.getByRole('button',{name:/^Accept All$/i}).first(); if(await acc.count()){ await acc.click({timeout:3000}); console.log('accepted cookies'); await p.waitForTimeout(1500); } }catch(e){ console.log('acc err',String(e).slice(0,80)); }
await closePopups();
await p.waitForTimeout(1000);
step='s4-pdp'; await shot('u1-pdp');
// size
try{ const radio=p.getByRole('radio',{name:/Women's size 8, in stock/i}).first(); if(await radio.count()){ await radio.click({timeout:4000}); console.log('size selected'); } }catch(e){ console.log('size err',String(e).slice(0,80)); }
await p.waitForTimeout(1500);
// add to cart
try{ const btn=p.locator('button:has-text("Add to Cart")').first(); console.log('add count', await btn.count(), 'enabled', await btn.isEnabled().catch(()=>false)); await btn.click({timeout:5000}); console.log('add clicked'); }catch(e){ console.log('add err',String(e).slice(0,120)); }
step='s5-addtocart'; await p.waitForTimeout(25000); await shot('u2-after-add');
// cart count in header
try{ const hdr=await p.locator('header').innerText(); console.log('header', hdr.replace(/\n+/g,' ').slice(0,200)); }catch(e){}
// go to cart page
step='s6-cart';
await p.goto('https://www.crocs.com/cart',{waitUntil:'domcontentloaded',timeout:60000}).catch(e=>console.log('goto cart err',String(e).slice(0,80)));
await p.waitForTimeout(20000); await shot('u3-cart');
const cartText=(await p.locator('body').innerText().catch(()=>'')).replace(/\n+/g,' | '); console.log('CART:',cartText.slice(0,260));
const btns=await p.locator('button, a').allTextContents().catch(()=>[]); console.log('BTNS:',btns.map(x=>x.trim().replace(/\n/g,' ')).filter(x=>/checkout|pay|cart|bag/i.test(x)).slice(0,20).join(' || '));
// checkout
step='s7-checkout'; let ck=false;
const sels=['button:has-text("Checkout")','a:has-text("Checkout")','a[href*="checkout" i]','a[href*="Checkout" i]','button:has-text("Check Out")','button:has-text("Proceed to Checkout")','button:has-text("SECURE CHECKOUT")','button:has-text("CHECKOUT")','a:has-text("CHECK OUT")'];
for(const sel of sels){ const el=p.locator(sel).first(); if(await el.count()){ try{ console.log('try',sel,'visible',await el.isVisible().catch(()=>false)); await el.click({timeout:4000}); ck=true; console.log('clicked',sel); break; }catch(e){ console.log('clickerr',sel,String(e).slice(0,60)); } } }
console.log('ck',ck);
await p.waitForTimeout(28000); await shot('u4-checkout');
console.log('FINAL URL',p.url());
const ct=(await p.locator('body').innerText().catch(()=>'')).replace(/\n+/g,' | '); console.log('CHECKOUT PAGE:',ct.slice(0,400));
fs.writeFileSync(`${OUT}/events-checkout2.json`,JSON.stringify(events,null,2));
console.log('EVENTS:',events.map(e=>`${e.step}:${e.event}`).join(' | '));
await b.close();
