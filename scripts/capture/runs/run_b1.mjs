import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire('/Users/binghong/Documents/deepseek-harness/default-workspace/ai-relearn-3d/package.json');
const { chromium } = require('playwright-core');
const OUT=new URL('../../../data/raw/captures/us-funnel/proxy-b1', import.meta.url).pathname;
const sites = ['sephora.com','crocs.com','gymshark.com','fashionnova.com','ulta.com','nike.com','wayfair.com','walmart.com','target.com','samsung.com','apple.com','att.com','verizon.com','capitalone.com','libertymutual.com','statefarm.com','dollartree.com','lego.com','temu.com','vinted.com','hellofresh.com','doordash.com','uber.com'];
const VENDOR = [
 ['tiktok', /analytics\.tiktok\.com/i],
 ['meta', /connect\.facebook\.net|facebook\.com\/tr/i],
 ['google_ads', /googleadservices\.com|googleads\.g\.doubleclick\.net|google\.com\/rmkt|google\.com\/ccm/i],
 ['google_cm', /fls\.doubleclick\.net|ad\.doubleclick\.net\/activity/i],
 ['pinterest', /ct\.pinterest\.com|s\.pinimg\.com\/ct/i],
 ['snapchat', /tr\.snapchat\.com|sc-static\.net/i],
 ['reddit', /alb\.reddit\.com|redditstatic\.com\/ads/i],
 ['microsoft', /bat\.bing\.com/i],
 ['x', /static\.ads-twitter\.com|analytics\.twitter\.com/i],
 ['linkedin', /px\.ads\.linkedin\.com|snap\.licdn\.com/i],
 ['criteo', /criteo\.com|criteo\.net/i],
 ['ttd', /adsrvr\.org/i],
 ['amazon_ads', /amazon-adsystem\.com/i],
 ['gtm', /googletagmanager\.com\/gtm\.js|googletagmanager\.com\/gtag\/js/i],
 ['adobe_launch', /assets\.adobedtm\.com/i],
 ['tealium', /tiqcdn\.com|\/utag\.js/i],
];
function vendors(urls){
  const out={};
  for (const [k,re] of VENDOR) out[k]=urls.some(u=>re.test(u));
  return out;
}
const browser = await chromium.launch({ executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless:false, args:['--disable-blink-features=AutomationControlled'] });
for (const domain of sites){
  const rec = {domain, url:'https://www.'+domain+'/', collected:new Date().toISOString(), status:'ok', title:'', noconsent:{}, consent:{}, note:''};
  const ctx = await browser.newContext({ locale:'en-US', timezoneId:'America/Los_Angeles', viewport:{width:1366,height:900}, userAgent:'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0.0.0 Safari/537.36' });
  const page = await ctx.newPage();
  const reqs = new Set();
  page.on('request', r=>reqs.add(r.url()));
  try {
    const resp = await page.goto(rec.url, {waitUntil:'domcontentloaded', timeout:35000});
    rec.http = resp ? resp.status() : null;
    await page.waitForTimeout(26000);
    rec.title = (await page.title()).slice(0,120);
    rec.noconsent = vendors([...reqs]);
    rec.tiktok_urls = [...reqs].filter(u=>/analytics\.tiktok\.com/i.test(u)).slice(0,10);
    await page.screenshot({path:`${OUT}/${domain.replace(/\./g,'_')}-noconsent.png`}).catch(()=>{});
    // try consent buttons
    const sel = ['#onetrust-accept-btn-handler','#truste-consent-button','button:has-text("Accept All")','button:has-text("Accept all")','button:has-text("ACCEPT ALL")','button:has-text("I Accept")','button:has-text("I Agree")','button:has-text("Allow All")','button:has-text("Allow all")','button:has-text("Got it")','button:has-text("Got It")','button:has-text("Accept Cookies")','button:has-text("Agree & Continue")','button:has-text("Accept")','button:has-text("OK")'];
    let clicked=false;
    for (const s of sel){ const el = page.locator(s).first(); if (await el.count()){ try{ await el.click({timeout:2500}); clicked=true; break; }catch(e){} } }
    if (clicked){ await page.waitForTimeout(9000); rec.title2=(await page.title()).slice(0,120); rec.consent = vendors([...reqs]); } else { rec.consent = rec.noconsent; rec.note='no consent button matched'; }
    rec.tiktok_urls_all = [...reqs].filter(u=>/analytics\.tiktok\.com/i.test(u)).slice(0,12);
  } catch(e){ rec.status='error'; rec.note=String(e).slice(0,160); rec.noconsent=vendors([...reqs]); }
  fs.writeFileSync(`${OUT}/${domain.replace(/\./g,'_')}.json`, JSON.stringify(rec,null,2));
  console.log(JSON.stringify({d:domain,st:rec.status,http:rec.http,nc:Object.entries(rec.noconsent).filter(x=>x[1]).map(x=>x[0]),c:Object.entries(rec.consent).filter(x=>x[1]).map(x=>x[0]),note:rec.note}));
  await ctx.close();
}
await browser.close();
