import { createRequire } from 'module';
import fs from 'fs';
import { execFileSync } from 'child_process';
const require = createRequire('/Users/binghong/Documents/deepseek-harness/default-workspace/ai-relearn-3d/package.json');
const { chromium } = require('playwright-core');
const OUT=new URL('../../data/raw/traffic/semrush', import.meta.url).pathname;
const sites=['sephora.com','crocs.com','gymshark.com','fashionnova.com','nike.com','ulta.com','walmart.com','target.com','samsung.com','apple.com','att.com','verizon.com','statefarm.com','hellofresh.com','libertymutual.com','capitalone.com','dollartree.com','heb.com','lego.com','uber.com','amazon.com'];
const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:false});
for(const dom of sites){
  const ctx=await b.newContext({locale:'en-US',viewport:{width:1366,height:900},userAgent:'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'});
  const p=await ctx.newPage();
  try{
    await p.goto(`https://www.semrush.com/website/${dom}/overview/`,{waitUntil:'domcontentloaded',timeout:60000});
    await p.waitForTimeout(9000);
    const html=await p.content();
    const title=await p.title();
    fs.writeFileSync(`${OUT}/${dom}.html`, html);
    console.log(dom,'ok',title.slice(0,60), html.length);
  }catch(e){ console.log(dom,'ERR',String(e).slice(0,120)); }
  await ctx.close();
}
await b.close();
