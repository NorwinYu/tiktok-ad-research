// Builds the briefing deck. Run from the project root:
//   droid document run report/deck/briefing.mjs
// TT_ONLY=<n> builds one slide; TT_OUT=<path> changes the output path. The script prints FIT OK
// when its text-size estimate finds no overflow.
import PptxGenJS from 'pptxgenjs';
import { save } from 'droid:document';

const F = 'Microsoft YaHei';
const C = {
  navy: '0B1220', ink: '0F172A', muted: '64748B', line: 'E2E8F0', hot: 'E11D48', soft: 'F8FAFC',
  ok: 'DCFCE7', warn: 'FEF3C7', bad: 'FEE2E2', na: 'F1F5F9', white: 'FFFFFF', bar: '94A3B8', head: 'F1F5F9', hotSoft: 'FFF1F2',
};
const warns = [];

// Rough text measurement so overflow is caught before anyone opens the file.
function em(s) {
  let n = 0;
  for (const ch of s) {
    const c = ch.codePointAt(0);
    n += c > 0x2e7f ? 1 : ch === ' ' ? 0.3 : /[A-Z0-9@#%&$]/.test(ch) ? 0.66 : 0.53;
  }
  return n;
}
function est(paras, w) {
  let h = 0;
  for (const p of paras) {
    const lines = Math.max(1, Math.ceil((em(p.t) * p.size * (p.bold ? 1.04 : 1)) / 72 / w));
    h += (lines * p.size * 1.36) / 72 + (p.gap || 0) / 72;
  }
  return h;
}
function box(slide, paras, o, label) {
  const need = est(paras, o.w);
  if (need > o.h + 0.02) warns.push(`${label}: needs ${need.toFixed(2)}in, has ${o.h}in`);
  const runs = paras.map((p, i) => ({
    text: p.t,
    options: { fontSize: p.size, color: p.color || C.ink, bold: !!p.bold, breakLine: i < paras.length - 1, paraSpaceBefore: p.gap || 0 },
  }));
  slide.addText(runs, { x: o.x, y: o.y, w: o.w, h: o.h, fontFace: F, margin: 0, valign: o.valign || 'top', align: o.align || 'left' });
}
const cellEst = new Map();
function cell(zh, en, o = {}) {
  const zs = o.zs || 11, es = o.es || 9;
  const runs = [];
  if (zh) runs.push({ text: zh, options: { fontSize: zs, bold: !!o.bold, color: o.color || C.ink, breakLine: !!en } });
  if (en) runs.push({ text: en, options: { fontSize: es, color: o.ec || C.muted, bold: false } });
  const c = { text: runs, options: { fill: { color: o.fill || C.white }, valign: 'middle', align: o.align || 'left' } };
  cellEst.set(c, [zh && { t: zh, size: zs, bold: o.bold }, en && { t: en, size: es }].filter(Boolean));
  return c;
}
const hcell = (zh, en) => cell(zh, en, { bold: true, fill: C.head, zs: 10.5, es: 8.5 });
function table(slide, rows, o, label) {
  const rowH = rows.map((r) => Math.max(o.minH || 0.4, ...r.map((c, i) => est(cellEst.get(c) || [], o.colW[i] - 0.22) + 0.12)));
  const total = rowH.reduce((a, b) => a + b, 0);
  if (o.y + total > (o.maxY || 6.75)) warns.push(`${label}: table ends at ${(o.y + total).toFixed(2)}in, limit ${o.maxY || 6.75}`);
  slide.addTable(rows, { x: o.x, y: o.y, w: o.colW.reduce((a, b) => a + b, 0), colW: o.colW, rowH, fontFace: F, border: { type: 'solid', pt: 0.75, color: C.line } });
  return o.y + total;
}

const pptx = new PptxGenJS();
pptx.layout = 'LAYOUT_WIDE';
pptx.title = 'TikTok 广告主网站埋点研究 汇报 / TikTok Advertiser Website Tagging Study Briefing';
pptx.defineSlideMaster({
  title: 'CONTENT',
  background: { color: C.white },
  objects: [
    { rect: { x: 0, y: 0, w: 13.33, h: 0.12, fill: { color: C.navy } } },
    { rect: { x: 0, y: 0, w: 0.6, h: 0.12, fill: { color: C.hot } } },
    { text: { text: '内部研究，不对外 / Internal research, not for external distribution', options: { x: 7.9, y: 7.08, w: 4.4, h: 0.26, fontFace: F, fontSize: 8.5, color: C.muted, align: 'right', margin: 0 } } },
  ],
  slideNumber: { x: 12.42, y: 7.08, w: 0.4, h: 0.26, fontFace: F, fontSize: 8.5, color: C.muted, align: 'right' },
});
function content(zh, en, n) {
  const s = pptx.addSlide({ masterName: 'CONTENT' });
  box(s, [{ t: zh, size: 25, bold: true }], { x: 0.6, y: 0.42, w: 12.1, h: 0.56 }, `s${n} title`);
  box(s, [{ t: en, size: 13.5, color: C.muted }], { x: 0.6, y: 1.0, w: 12.1, h: 0.32 }, `s${n} title en`);
  return s;
}
const foot = (s, zh, en, n) => box(s, [{ t: zh, size: 9, color: C.muted }, { t: en, size: 8.5, color: C.muted }], { x: 0.6, y: 6.72, w: 12.1, h: 0.34 }, `s${n} foot`);

/* ---------- 1 cover ---------- */
if (!process.env.TT_ONLY || process.env.TT_ONLY === '1') {
  const s = pptx.addSlide();
  s.background = { color: C.navy };
  s.addShape(pptx.ShapeType.rect, { x: 0.8, y: 2.05, w: 0.9, h: 0.09, fill: { color: C.hot }, line: { color: C.hot, width: 0 } });
  s.addText('TikTok 广告主网站埋点研究', { x: 0.8, y: 2.3, w: 11.7, h: 0.95, fontFace: F, fontSize: 42, bold: true, color: C.white, margin: 0 });
  s.addText('TikTok Advertiser Website Tagging Study', { x: 0.8, y: 3.25, w: 11.7, h: 0.6, fontFace: F, fontSize: 24, color: 'CBD5E1', margin: 0 });
  s.addText([
    { text: '汇报版：结论、方法、证据、建议与试点', options: { fontSize: 18, color: C.white, breakLine: true } },
    { text: 'Briefing: conclusions, method, evidence, recommendations and pilot', options: { fontSize: 14, color: '94A3B8' } },
  ], { x: 0.8, y: 4.25, w: 11.7, h: 0.9, fontFace: F, margin: 0, valign: 'top' });
  s.addText([
    { text: '采集时间：2026-12-22 至 2026-12-23 · 内部研究，不对外', options: { fontSize: 12, color: '94A3B8', breakLine: true } },
    { text: 'Data collected 22-23 December 2026 · Internal research, not for external distribution', options: { fontSize: 11, color: '94A3B8' } },
  ], { x: 0.8, y: 6.2, w: 11.7, h: 0.6, fontFace: F, margin: 0, valign: 'top' });
  s.addNotes('开场：这份汇报回答三个问题。第一，这些广告主网站上装了哪些广告供应商的标签，TikTok 像素的覆盖和 Meta、Google 相比如何。第二，装了 TikTok 像素的站点，信号质量和同一页面上的 Meta 相比差在哪里。第三，TikTok 应该优先改什么。顺序是先给结论，再讲方法和证据，然后是建议、规模和试点，最后说明没有做的部分和来源。全部结论来自浏览器端抓包和公开资料，没有用任何内部数据。');
}

/* ---------- 2 conclusions ---------- */
if (!process.env.TT_ONLY || process.env.TT_ONLY === '2') {
  const s = content('结论：覆盖率偏低，主要问题是信号质量，工具并不缺', 'Coverage is low, signal quality is the main problem, and the toolset is not what is missing', 2);
  const cards = [
    ['9 / 24', '覆盖率低于 Meta 和 Google', 'Coverage trails Meta and Google',
      '24 个完整扫描的站点中，TikTok 像素 9 个，Meta 13 个，Google 15 个。12 个可能以网页转化为目标的头部广告主里，6 个见到像素，5 个没有。',
      'Of 24 completely scanned sites, 9 load the TikTok pixel, 13 Meta and 15 Google. Of 12 top spenders likely to optimise to web conversions, 6 show the pixel and 5 do not.'],
    ['3 / 5', '问题在信号质量，不在事件缺失', 'The problem is signal quality, not missing events',
      '5 个深度站点中 3 个的用户标识有误或为空，4 个有服务端通道的旁证。8 个有像素的站点里，4 个完全没有去重 id。',
      'Three of five deep-dive sites send wrong or empty identifiers, and four show evidence of a server path. Four of the eight pixel sites send no dedup id at all.'],
    ['0 / 8', '工具基本齐全，差在校验、默认值和采用率', 'Tools exist; gaps are validity checks, defaults, adoption',
      '匹配评分、Events API 网关、同意模式和 LDU 都已具备，但 8 个站点都没给 TikTok 传隐私字段。开启 GPC 后，TikTok 0 个事件，Meta 1 个。',
      'Match scoring, Events API Gateway, consent mode and LDU all exist, yet none of the 8 sites sends TikTok a privacy field. With GPC on, TikTok got no events and Meta one.'],
  ];
  cards.forEach((c, i) => {
    const x = 0.6 + i * 4.1;
    s.addShape(pptx.ShapeType.rect, { x, y: 1.6, w: 3.9, h: 4.95, fill: { color: C.soft }, line: { color: C.line, width: 0.75 } });
    s.addShape(pptx.ShapeType.rect, { x, y: 1.6, w: 3.9, h: 0.07, fill: { color: C.hot }, line: { color: C.hot, width: 0 } });
    box(s, [{ t: c[0], size: 40, bold: true, color: C.hot }], { x: x + 0.25, y: 1.85, w: 3.4, h: 0.8 }, `s2 num${i}`);
    box(s, [
      { t: c[1], size: 18, bold: true },
      { t: c[2], size: 12, color: C.muted, gap: 3 },
      { t: c[3], size: 14, gap: 12 },
      { t: c[4], size: 11.5, color: C.muted, gap: 6 },
    ], { x: x + 0.25, y: 2.75, w: 3.4, h: 3.65 }, `s2 card${i}`);
  });
  foot(s, '样本为 32 个站点，其中 24 个完成整页加载。全部为浏览器端观察，服务端回传的判断是依据旁证的推断。', 'Sample: 32 sites, 24 with a complete live load. Browser-side observation only; server-path levels are inferences from indirect evidence.', 2);
  s.addNotes('三个结论。第一，覆盖率：24 个完整扫描的站点里 TikTok 像素 9 个，低于 Meta 的 13 个和 Google 的 15 个；按投放目标分组后，头部广告主的像素缺口集中在 5 个账户。第二，装了像素的站点多数还有服务端通道，所以问题不是事件缺失，而是标识的值不对、两条通道无法去重、隐私标记只配给了 Meta。美国 IP 条件测试显示，访客的退出信号生效后两家同样收不到事件，所以最后一项是合规上的差距，不是信号上的差距。第三，TikTok 的产品能力基本齐全，要补的是有效性校验、合作伙伴模板的默认值和采用率。');
}

/* ---------- 3 method ---------- */
if (!process.env.TT_ONLY || process.env.TT_ONLY === '3') {
  const s = content('怎么查的：真实浏览器抓包，三层证据，对照判断，数字可重算', 'How it was checked: real-browser captures, three layers of evidence, comparisons, recomputable numbers', 3);
  const A = [
    ['只观察，不干预', 'Observe, do not intervene', '真实浏览器打开公开页面，记录全部请求。不登录、不下单。', 'Public pages in a real browser, every request recorded. No login, no order.'],
    ['三层证据互相印证', 'Three layers of evidence', '网络层：发出的请求和载荷。调用层：站点传给 SDK 的调用。配置层：标签管理器规则。', 'Network: requests and payloads. Call: what the site passes to the SDK. Configuration: tag-manager rules.'],
    ['用对照下判断', 'Judge by comparison', '同一次加载里比较 TikTok 与 Meta、Google；同一页面开关 GPC、点击拒绝、换移动端标识。', 'TikTok against Meta and Google in one load; one page with GPC, a reject click, a mobile user agent.'],
    ['数字可以重算', 'Numbers can be recomputed', '原始抓包全部保留。26 组关键数字由脚本从原始数据重算，全部一致。', 'Raw captures all kept. A script recomputes 26 sets of key numbers from raw data; all match.'],
  ];
  A.forEach((a, i) => {
    const x = 0.6 + i * 3.05, y = 1.48;
    s.addShape(pptx.ShapeType.rect, { x, y, w: 2.9, h: 1.78, fill: { color: C.soft }, line: { color: C.line, width: 0.75 } });
    s.addShape(pptx.ShapeType.ellipse, { x: x + 0.14, y: y + 0.14, w: 0.36, h: 0.36, fill: { color: C.hot }, line: { color: C.hot, width: 0 } });
    s.addText(String(i + 1), { x: x + 0.14, y: y + 0.14, w: 0.36, h: 0.36, fontFace: F, fontSize: 12, bold: true, color: C.white, align: 'center', valign: 'middle', margin: 0 });
    box(s, [{ t: a[0], size: 12.5, bold: true }, { t: a[1], size: 9, color: C.muted }], { x: x + 0.6, y: y + 0.1, w: 2.2, h: 0.46 }, `s3 head${i}`);
    box(s, [{ t: a[2], size: 10.5 }, { t: a[3], size: 8.5, color: C.muted, gap: 3 }], { x: x + 0.15, y: y + 0.62, w: 2.6, h: 1.13 }, `s3 item${i}`);
  });
  const B = [
    ['首页扫描', 'Homepage scans', '32 个站点，36 次加载', '32 sites, 36 loads', '真实 Chrome 打开首页，记录全部第三方请求；8 个被拦截的站点用公开扫描补充', 'Real Chrome, all third-party requests logged; 8 blocked sites filled from public scans'],
    ['美国 IP 漏斗抓包', 'US-IP funnel captures', '17 个站点，76 次抓包', '17 sites, 76 captures', '洛杉矶数据中心 IP；从首页到结账起点逐步抓包，同意前后分别记录', 'One Los Angeles data-centre IP; homepage to checkout start; before and after consent'],
    ['美国 IP 条件测试', 'US-IP condition tests', '8 个站点，76 次抓包', '8 sites, 76 captures', '移动端标识加测试点击 id；开启 GPC 或点击拒绝；全新会话重复 3 次', 'Mobile user agent with a test click id; GPC on or a reject click; three fresh sessions'],
    ['本地调用层抓包', 'Local call-level captures', 'Sephora、Crocs、Gymshark，16 步', 'Sephora, Crocs, Gymshark; 16 steps', '读取站点传给各厂商 SDK 的调用队列，得到网络层看不到的参数', 'Reads the call queue each site passes to vendor SDKs; shows what the network hides'],
    ['标签容器解读', 'Tag-container reading', '5 个深度站点的容器文件', 'Container files of five deep-dive sites', '逐条读标签管理器的触发条件、事件映射、同意条件', 'Tag-manager rules read one by one: triggers, event mapping, consent conditions'],
    ['公开数据', 'Public data', 'urlscan.io 32 个品牌；Semrush 21 个域名', 'urlscan.io, 32 brands; Semrush, 21 domains', '大样本交叉核对（HTTP Archive、W3Techs）、首页以外的页面、流量背景', 'Large-sample cross-check (HTTP Archive, W3Techs), pages beyond the homepage, traffic'],
  ];
  const rows = [[hcell('采集批次', 'Batch'), hcell('规模', 'Size'), hcell('做法', 'How it was done')]];
  B.forEach((b) => rows.push([cell(b[0], b[1], { zs: 10.5, es: 8.5, bold: true }), cell(b[2], b[3], { zs: 10, es: 8.5 }), cell(b[4], b[5], { zs: 10, es: 8.5 })]));
  table(s, rows, { x: 0.6, y: 3.34, colW: [2.2, 3.9, 6.0], minH: 0.4, maxY: 6.7 }, 's3 batches');
  foot(s, '采集时间 2026-12-22 至 12-23。工具：agent-browser 0.37.1、Chrome 159、Playwright、Python。判定规则、脚本和数据清单见报告第 2 章和附录 A、B。', 'Collected 22-23 December 2026. Tools: agent-browser 0.37.1, Chrome 159, Playwright, Python. Decision rules, scripts and data are in report chapter 2 and appendices A and B.', 3);
  s.addNotes('这一页说明结论是怎么得出来的。上面是四条方法原则。第一，只观察不干预：用真实浏览器打开公开页面，记录浏览器发出的全部请求，不登录、不下单。第二，三层证据：网络层是发给各厂商的请求和载荷，调用层是站点传给 SDK 的调用，配置层是标签管理器里的规则，每条结论都标了证据等级。第三，用对照下判断：同一次加载里比较 TikTok 和 Meta、Google，同一页面在开关 GPC、点击拒绝、换移动端标识的条件下比较，这样排除了站点、页面和网络的差异。第四，可复核：原始抓包全部保留，26 组关键数字由一个脚本从原始数据重算，全部一致。下面是六个采集批次。美国 IP 的两批来自同一个洛杉矶数据中心 IP，各 76 次抓包。没有使用任何内部数据。');
}

/* ---------- 4 coverage ---------- */
if (!process.env.TT_ONLY || process.env.TT_ONLY === '4') {
  const s = content('TikTok 像素覆盖率低于 Meta 和 Google', 'TikTok pixel coverage trails Meta and Google', 4);
  const cov = [['Google Ads / CM360', 15], ['Meta', 13], ['The Trade Desk', 11], ['Microsoft Ads', 10], ['Snapchat', 10], ['TikTok', 9], ['Amazon Ads', 9], ['Pinterest', 8], ['Reddit', 8], ['Criteo', 4], ['X', 2], ['LinkedIn', 2]];
  box(s, [{ t: '24 个完整扫描的站点中，加载各厂商标签的站点数', size: 12, bold: true }, { t: 'Sites loading each vendor\'s tag, of 24 completely scanned sites', size: 10, color: C.muted }], { x: 0.6, y: 1.55, w: 6.2, h: 0.5 }, 's4 cap1');
  s.addChart(pptx.ChartType.bar, [{ name: '站点数 / Sites', labels: cov.map((c) => c[0]), values: cov.map((c) => c[1]) }], {
    x: 0.5, y: 2.05, w: 6.4, h: 4.55, barDir: 'bar', chartColors: cov.map((c) => (c[0] === 'TikTok' ? C.hot : C.bar)),
    catAxisOrientation: 'maxMin', valAxisHidden: true, valAxisMinVal: 0, valAxisMaxVal: 17, valGridLine: { style: 'none' },
    showValue: true, dataLabelPosition: 'outEnd', dataLabelFormatCode: '0', dataLabelFontSize: 11, dataLabelFontFace: F, dataLabelColor: C.ink,
    catAxisLabelFontSize: 11, catAxisLabelFontFace: F, catAxisLabelColor: C.ink, showLegend: false, barGapWidthPct: 45,
  });
  box(s, [{ t: '22 个头部广告主按可能的主要投放目标分组（推断）', size: 12, bold: true }, { t: 'The 22 scanned top-25 spenders grouped by likely main objective (inference; AdCurrent ranks)', size: 10, color: C.muted }], { x: 7.2, y: 1.55, w: 5.5, h: 0.62 }, 's4 cap2');
  const groups = [
    ['6/12', '网页转化组见到像素：抓到 Ulta、State Farm、Samsung；第三方扫描另见 Adobe、Disney+、DoorDash', 'Pixel seen in the web-conversion group: Ulta, State Farm, Samsung captured; Adobe, Disney+, DoorDash in third-party scans', C.hotSoft],
    ['5', '网页转化组没有像素：Liberty Mutual、AT&T、Verizon、Capital One、Lego（前三个装了 Meta 等多家）', 'No pixel in the web-conversion group: Liberty Mutual, AT&T, Verizon, Capital One, Lego (the first three run Meta and others)', C.bad],
    ['1', '未知：Allstate（扫描被拦；公开扫描 0/119，多为代理人页面）', 'Unknown: Allstate (scan blocked; 0 of 119 public scans, mostly agent pages)', C.na],
    ['10', '不需要网页像素：应用为主 2（Vinted、Supercell）、品牌与线下 5（Keytruda、Dollar Tree、Apple、H-E-B、McDonald\'s）、自有闭环 3（Amazon、Walmart、Target）', 'No web pixel needed: app-first 2 (Vinted, Supercell), brand-led 5 (Keytruda, Dollar Tree, Apple, H-E-B, McDonald\'s), closed loop 3 (Amazon, Walmart, Target)', C.ok],
  ];
  table(s, groups.map((g) => [cell(g[0], '', { zs: 18, bold: true, align: 'center', fill: g[3] }), cell(g[1], g[2], { zs: 11, es: 9, fill: g[3] })]), { x: 7.2, y: 2.22, colW: [0.7, 4.8], minH: 0.6, maxY: 6.65 }, 's4 groups');
  foot(s, '我们抓到 TikTok 像素的 9 个站点全部同时有 Meta。分组是推断，需要内部按投放目标的花费占比确认。排名为 AdCurrent 的模型估算。', 'All nine sites with the TikTok pixel also run Meta. The grouping is an inference to confirm with the spend split by objective. Ranks are AdCurrent modeled estimates.', 4);
  s.addNotes('左边是 24 个完整扫描站点中各家广告标签的覆盖，TikTok 9 个，排在第五。右边把 22 个头部广告主按可能的主要投放目标分组。12 个可能投网页转化的广告主里 6 个见到像素，真实缺口是 5 个：Liberty Mutual、AT&T、Verizon、Capital One 和 Lego。前三家给 Meta 等其他平台装了标签，唯独没有 TikTok。其余 10 个以应用、品牌或自有闭环为主，没有网页像素是合理的。分组是推断，最硬的确认方式是内部看这 22 个账户按目标的花费占比。');
}

/* ---------- 5 validation ---------- */
if (!process.env.TT_ONLY || process.env.TT_ONLY === '5') {
  const s = content('大样本和首页以外的页面给出同样的方向', 'Large samples and pages beyond the homepage point the same way', 5);
  const ratio = [['W3Techs 全部网站 / all websites', 11.7], ['HTTP Archive 1547 万首页 / 15.47M homepages', 9.4], ['W3Techs 前 100 万 / top 1M sites', 6.4], ['DuckDuckGo 头部网站 / top sites', 4.2], ['本研究 24 个站点 / this study', 1.4]];
  box(s, [{ t: 'Meta 像素与 TikTok 像素的覆盖率之比', size: 12, bold: true }, { t: 'Ratio of Meta pixel coverage to TikTok pixel coverage, by source', size: 10, color: C.muted }], { x: 0.6, y: 1.55, w: 5.8, h: 0.5 }, 's5 cap1');
  s.addChart(pptx.ChartType.bar, [{ name: 'Meta : TikTok', labels: ratio.map((r) => r[0]), values: ratio.map((r) => r[1]) }], {
    x: 0.5, y: 2.05, w: 5.9, h: 3.3, barDir: 'bar', chartColors: ratio.map((r, i) => (i === 4 ? C.hot : C.bar)),
    catAxisOrientation: 'maxMin', valAxisHidden: true, valAxisMinVal: 0, valAxisMaxVal: 14, valGridLine: { style: 'none' },
    showValue: true, dataLabelPosition: 'outEnd', dataLabelFormatCode: '0.0"×"', dataLabelFontSize: 11, dataLabelFontFace: F, dataLabelColor: C.ink,
    catAxisLabelFontSize: 10, catAxisLabelFontFace: F, catAxisLabelColor: C.ink, showLegend: false, barGapWidthPct: 50,
  });
  box(s, [
    { t: '差距在大广告主中收窄，但没有消失。HTTP Archive 2026 年 9 月：TikTok 像素在 255,413 个首页上（1.65%），一年增长 15.5%；Meta 约 239 万个。', size: 11.5 },
    { t: 'The gap narrows among large advertisers but does not close. HTTP Archive, September 2026: the TikTok pixel is on 255,413 homepages (1.65%), up 15.5% in a year; Meta is on about 2.39 million.', size: 9.5, color: C.muted, gap: 3 },
  ], { x: 0.6, y: 5.42, w: 5.8, h: 1.2 }, 's5 takeaway1');

  box(s, [{ t: '公开扫描：过去 365 天，品牌全部子域名和页面', size: 12, bold: true }, { t: 'Public urlscan.io scans, last 365 days, every subdomain and page of each brand', size: 10, color: C.muted }], { x: 6.8, y: 1.55, w: 5.9, h: 0.5 }, 's5 cap2');
  const L = [
    ['DoorDash', '229', '136 (59%)', '商家招募落地页', 'Merchant acquisition pages', C.ok],
    ['Adobe', '3,538', '672 (19%)', '含首页；我们自己没抓到', 'Incl. homepage; not in our capture', C.ok],
    ['Samsung', '715', '90 (13%)', '多个国家站和企业业务页', 'Several country and business pages', C.ok],
    ['Walmart', '205', '0', '含商品页和品类页', 'Incl. product and category pages', C.bad],
    ['Target', '161', '0', '含 24 个商品页', 'Incl. 24 product pages', C.bad],
    ['Verizon, Capital One', '155, 146', '0', '首页和登录页为主', 'Mostly homepage and sign-in', C.bad],
  ];
  const rows = [[hcell('品牌', 'Brand'), hcell('扫描次数', 'Scans'), hcell('有 TikTok', 'With TikTok'), hcell('出现在哪里', 'Where')]];
  L.forEach((r) => rows.push([cell(r[0], '', { zs: 10.5, bold: true }), cell(r[1], '', { zs: 10.5 }), cell(r[2], '', { zs: 10.5, fill: r[5] }), cell(r[3], r[4], { zs: 10, es: 8.5 })]));
  const yEnd = table(s, rows, { x: 6.8, y: 2.1, colW: [1.35, 0.95, 1.15, 2.45], minH: 0.4, maxY: 5.6 }, 's5 landing');
  box(s, [
    { t: '首页没有像素不等于全站没有（DoorDash、Adobe）。Target 和 Walmart 被扫描到的商品页上也是 0。', size: 11.5 },
    { t: 'No pixel on the homepage does not mean none on the site (DoorDash, Adobe). Target and Walmart show zero on scanned product pages too.', size: 9.5, color: C.muted, gap: 3 },
  ], { x: 6.8, y: yEnd + 0.14, w: 5.9, h: 0.95 }, 's5 takeaway2');
  foot(s, '各来源口径不同（首页、全部页面、头部网站），只比较方向和量级。urlscan 是便利样本，AT&T、Apple、State Farm、Keytruda 没有数据。', 'Sources use different bases, so compare direction and magnitude only. urlscan is a convenience sample; no data for AT&T, Apple, State Farm or Keytruda.', 5);
  s.addNotes('两个问题：我们的样本只有 24 个站点，会不会偏？只看首页会不会漏？左边用公开的大样本回答第一个问题。全网范围内 Meta 像素的铺设面是 TikTok 的 9 到 12 倍，越往头部差距越小，到我们的样本是 1.4 倍。方向一致。右边回答第二个问题。DoorDash 的像素在商家招募落地页上，Adobe 在公开扫描里有 19% 请求了 TikTok，所以首页没有不等于全站没有。反过来，Target 和 Walmart 的商品页也是 0，这个结论更稳了。');
}

/* ---------- 6 parity ---------- */
if (!process.env.TT_ONLY || process.env.TT_ONLY === '6') {
  const s = content('同一次页面加载：去重 id 和隐私标记给了 Meta，没给 TikTok', 'Same page loads: dedup ids and privacy flags reach Meta but not TikTok', 6);
  const st = { ok: C.ok, warn: C.warn, bad: C.bad };
  const none = ['bad', '无', 'None'], full = ['ok', '基本齐全', 'Near complete'], all = ['ok', '全部事件', 'All events'], ns = ['warn', '未传', 'Not sent'];
  const P = [
    ['Sephora', ['warn', '8 个事件中 5 个', '5 of 8 events'], full, none, ['ok', 'Meta LDU 9/9；Google 同意状态', 'Meta LDU 9/9; Google consent state'], ['bad', '空字符串的哈希（本地）', 'Empty-string hash (local)']],
    ['Crocs', all, full, none, ['warn', 'Microsoft 同意状态；Meta 无 LDU', 'Microsoft consent state; no Meta LDU'], ['bad', '空对象', 'Empty object']],
    ['Gymshark', none, ['warn', '40 个中 11 个', '11 of 40'], none, ['ok', 'Google 同意模式；Microsoft 同意状态', 'Google consent mode; Microsoft consent state'], ['bad', '占位邮箱；未哈希的 _ga', 'Placeholder email; unhashed _ga']],
    ['Fashion Nova', all, full, none, ['ok', 'Google 同意模式', 'Google consent mode'], ['ok', '自有访客 id', 'Own visitor id as external_id']],
    ['Samsung US', none, ['ok', '10 个中 8 个', '8 of 10'], none, ['ok', 'Meta LDU 10/10', ''], ns],
    ['Nike', ['warn', '只有 ViewContent 带', 'ViewContent only'], full, none, ['ok', 'Google 同意模式；Microsoft 同意状态', 'Google consent mode; Microsoft consent state'], ns],
    ['State Farm', none, ['warn', '4 个中 2 个', '2 of 4'], none, ['ok', 'Meta LDU 2/4', ''], ns],
    ['Ulta Beauty', none, full, none, ['ok', 'Pinterest 退出类型字段', 'Pinterest opt-out field'], ns],
  ];
  const rows = [[hcell('站点', 'Site'), hcell('TikTok 去重 id', 'TikTok dedup id'), hcell('Meta 去重 id', 'Meta dedup id'), hcell('TikTok 隐私字段', 'TikTok privacy field'), hcell('其他厂商收到的隐私信号', 'Privacy signals other vendors got'), hcell('TikTok 用户标识', 'TikTok identifier')]];
  P.forEach((r) => rows.push([cell(r[0], '', { zs: 11, bold: true }), ...r.slice(1).map((c) => cell(c[1], c[2], { zs: 10, es: 8.5, fill: st[c[0]] }))]));
  const yEnd = table(s, rows, { x: 0.6, y: 1.5, colW: [1.5, 1.9, 1.7, 1.6, 3.15, 2.25], minH: 0.44, maxY: 5.75 }, 's6 parity');
  box(s, [
    { t: 'TikTok 的去重 id：2 个站点全部事件都带，4 个站点完全没有；Meta 在 6 个站点上基本齐全。8 个站点的 TikTok 载荷都没有隐私字段。6 个站点开启 GPC 后，TikTok 收到 0 个事件，Meta 只有 1 个；Meta 的 LDU 是对所有访客设置的。', size: 12 },
    { t: 'TikTok dedup id: on every event at two sites, absent at four; Meta is near complete at six. No TikTok payload carries a privacy field. With GPC on at six sites TikTok received no events and Meta one; Meta\'s LDU is set for every visitor.', size: 9.5, color: C.muted, gap: 3 },
  ], { x: 0.6, y: yEnd + 0.1, w: 12.1, h: 0.86 }, 's6 takeaway');
  foot(s, '绿色：有或基本齐全。黄色：部分。红色：没有、为空或无效。美国数据中心 IP 抓包，匿名访问。', 'Green: present or near complete. Yellow: partial. Red: missing, empty or invalid. Captured from a US data-centre IP, anonymous visits.', 6);
  s.addNotes('这一页是同页对照。同一个站点、同一次页面加载里，逐个请求比较各厂商实际收到了什么。看第二列和第三列：Samsung、State Farm、Ulta 给了 Meta 去重 id，却没有给 TikTok。看第四列：8 个站点的 TikTok 载荷没有一个带隐私字段，而第五列显示每个站点至少有一家其他厂商收到了隐私信号。这说明广告主有能力也有意愿配置，只是没有配到 TikTok 这边。要注意条件测试的结果：6 个站点开启 GPC 后，TikTok 收到 0 个事件，Meta 只有 Gymshark 上的 1 个，所以这里的隐私标记差距是合规上的，不代表 TikTok 少收了退出用户的事件。最后一列：Sephora、Crocs、Gymshark 传给 TikTok 的标识是无效值。');
}

/* ---------- 7 condition tests ---------- */
if (!process.env.TT_ONLY || process.env.TT_ONLY === '7') {
  const s = content('条件测试：点击 id 保持，退出信号对两家同样生效', 'Condition tests: the click id persists, and opt-out signals cut TikTok and Meta alike', 7);
  const rows = [
    ['52 / 52', '点击 id 与 cookie', 'Click id and cookies',
      '8 个站点用 iPhone 浏览器标识加测试点击 id 落地：落地页 27/27、下一页 25/25 的 TikTok 事件带点击 id；_ttp 和 ttclid cookie 在 8/8 个站点写入并保持。',
      'Eight sites, iPhone user agent with a test click id: 27 of 27 TikTok events on the landing page and 25 of 25 on the next page carry it; the _ttp and ttclid cookies are written and kept on 8 of 8 sites.'],
    ['0 / 11', 'GPC 与点击拒绝', 'GPC and reject',
      '6 个站点开启 GPC：11 次正常加载中 TikTok 的请求都是 0，Meta 只有 1 个事件。同一页面不开 GPC 时，Sephora、Crocs、State Farm、Ulta 各发 4 到 5 个 TikTok 事件。Gymshark、Samsung 点击拒绝后两家都是 0。',
      'GPC on at six sites: zero TikTok requests in 11 normal loads, and one Meta event. Without GPC the same pages on Sephora, Crocs, State Farm and Ulta send 4 to 5 TikTok events each. After a reject click on Gymshark and Samsung both get nothing.'],
    ['3 / 3', '同页事件对照', 'Same-page events',
      'State Farm 车险页和 Ulta 品类页上 TikTok 与 Meta 持平，都只有页面浏览。TikTok 少于 Meta 的是 Samsung 和 Gymshark 的商品页。4 个站点各重复 3 次全新会话，事件列表完全一致。',
      'On State Farm\'s auto page and Ulta\'s category page TikTok is level with Meta: page views only. TikTok gets less than Meta on Samsung\'s and Gymshark\'s product pages. Three fresh sessions on each of four sites give identical event lists.'],
    ['13 : 0', '首个事件的时间', 'Time to first event',
      '38 次加载：首个事件的中位时间 TikTok 41.8 秒，Meta 39.9 秒，偏晚来自数据中心网络。TikTok 比 Meta 晚 3 秒以上的有 13 次，Meta 比 TikTok 晚 3 秒以上的是 0 次。',
      '38 loads: median first event at 41.8 s for TikTok and 39.9 s for Meta; the lateness comes from the data-centre network. TikTok is 3 s or more behind Meta in 13 loads, Meta behind TikTok in none.'],
  ];
  rows.forEach((r, i) => {
    const y = 1.5 + i * 1.04;
    s.addShape(pptx.ShapeType.rect, { x: 0.6, y, w: 12.1, h: 0.97, fill: { color: i % 2 ? C.white : C.soft }, line: { color: C.line, width: 0.75 } });
    box(s, [{ t: r[0], size: 20, bold: true, color: C.hot }], { x: 0.75, y: y + 0.28, w: 1.35, h: 0.42, align: 'center' }, `s7 stat${i}`);
    box(s, [{ t: r[1], size: 13, bold: true }, { t: r[2], size: 9.5, color: C.muted, gap: 2 }], { x: 2.2, y: y + 0.22, w: 1.85, h: 0.6 }, `s7 label${i}`);
    box(s, [{ t: r[3], size: 11 }, { t: r[4], size: 8.8, color: C.muted, gap: 3 }], { x: 4.1, y: y + 0.07, w: 8.45, h: 0.86 }, `s7 text${i}`);
  });
  s.addShape(pptx.ShapeType.rect, { x: 0.6, y: 5.74, w: 12.1, h: 0.9, fill: { color: C.hotSoft }, line: { color: C.hotSoft, width: 0 } });
  s.addShape(pptx.ShapeType.rect, { x: 0.6, y: 5.74, w: 0.08, h: 0.9, fill: { color: C.hot }, line: { color: C.hot, width: 0 } });
  box(s, [
    { t: '含义：给 TikTok 补上 LDU 等隐私字段是合规对齐，不找回信号。Meta 的 LDU 对所有访客统一设置（Sephora 6/6、Samsung 40/40、State Farm 10/20）；TikTok 的 152 个事件里没有任何隐私字段。', size: 11.5 },
    { t: 'So what: adding LDU and other privacy fields for TikTok is compliance parity, not signal recovery. Meta\'s LDU is set for every visitor (Sephora 6 of 6, Samsung 40 of 40, State Farm 10 of 20); none of the 152 TikTok events carries a privacy field.', size: 9, color: C.muted, gap: 3 },
  ], { x: 0.9, y: 5.8, w: 11.6, h: 0.8 }, 's7 sowhat');
  foot(s, '每个 GPC 和拒绝条件只跑了一次、两个页面。Ulta 在页面上退出后，下一页仍加载 TikTok、Meta 等标签：这是单次观察，需要重复，不构成法律判断。', 'Each GPC and reject condition ran once, on two pages. On Ulta the next page still loaded TikTok, Meta and other tags after an on-page opt-out: a single observation to repeat, and not a legal judgment.', 7);
  s.addNotes('这一页是美国 IP 条件测试的四个结果，8 个站点 76 次抓包。第一，点击 id：用 iPhone 浏览器标识加测试点击 id 落地，落地页和下一页共 52 个 TikTok 事件全部带点击 id，cookie 写入并保持。第二，退出信号：6 个站点开启 GPC 后，11 次正常加载里 TikTok 的请求都是 0，Meta 只有 Gymshark 上的 1 个事件；同一页面不开 GPC 时这些站点会发 4 到 5 个 TikTok 事件，所以这是站点对 GPC 的响应。结论是，开启退出信号的访客对 TikTok 和 Meta 同样不可见，给 TikTok 补隐私字段是合规对齐，不找回信号。第三，同页事件：State Farm 和 Ulta 在测到的页面上与 Meta 持平，TikTok 特有的缺口在 Samsung 和 Gymshark 的商品页。第四，首个事件的时间：两家都晚，原因是数据中心网络；TikTok 相对 Meta 的额外滞后值得在真实网络下复核。局限：每个条件只跑了一次；Ulta 页面退出后仍加载标签是单次观察。');
}

/* ---------- 8 SDK ---------- */
if (!process.env.TT_ONLY || process.env.TT_ONLY === '8') {
  const s = content('像素自动采集的范围比多数广告主以为的大', 'The pixel collects more automatically than most advertisers assume', 8);
  const items = [
    ['8/8', '站点', 'sites', '自动发送落地页浏览和互动会话事件', 'Sends LandingPageView and EngagedSession events automatically'],
    ['6/8', '站点', 'sites', '上报页面的结构化数据（Open Graph、JSON-LD、microdata）', 'Reports the page\'s structured data (Open Graph, JSON-LD, microdata)'],
    ['4', '站点', 'sites', '自动采集点击和表单状态；3 个站点退出按钮的文字也被上报', 'Captures clicks and form state automatically; the text of opt-out buttons on 3 sites was reported too'],
    ['7/7', 'Crocs 加载', 'Crocs loads', '读取站点的 GTM 数据层，并定位到 transaction_id 字段', 'Reads the site\'s GTM data layer and locates the transaction_id field'],
    ['22', 'Gymshark 载荷', 'Gymshark payloads', '给每个标识打诊断标签，但把占位邮箱判为 valid（10 个在事件端点）', 'Labels every identifier with a diagnostic, yet marks a placeholder email valid (10 on the event endpoint)'],
    ['0/8', '站点', 'sites', '载荷里没有同意、LDU 或 GPC 字段', 'No consent, LDU or GPC field in any payload'],
  ];
  items.forEach((it, i) => {
    const x = 0.6 + (i % 2) * 6.15, y = 1.6 + Math.floor(i / 2) * 1.22;
    s.addShape(pptx.ShapeType.rect, { x, y, w: 5.95, h: 1.1, fill: { color: C.soft }, line: { color: C.line, width: 0.75 } });
    box(s, [{ t: it[0], size: 24, bold: true, color: C.hot }, { t: `${it[1]} / ${it[2]}`, size: 8.5, color: C.muted }], { x: x + 0.1, y: y + 0.14, w: 1.45, h: 0.85, align: 'center' }, `s8 stat${i}`);
    box(s, [{ t: it[3], size: 13, bold: true }, { t: it[4], size: 10, color: C.muted, gap: 3 }], { x: x + 1.65, y: y + 0.13, w: 4.15, h: 0.9 }, `s8 item${i}`);
  });
  s.addShape(pptx.ShapeType.rect, { x: 0.6, y: 5.32, w: 12.1, h: 1.28, fill: { color: C.hotSoft }, line: { color: C.hotSoft, width: 0 } });
  s.addShape(pptx.ShapeType.rect, { x: 0.6, y: 5.32, w: 0.08, h: 1.28, fill: { color: C.hot }, line: { color: C.hot, width: 0 } });
  box(s, [
    { t: '含义：SDK 已经在判断标识质量，把占位值和空值哈希加入判断就是 R1 的落点。自动采集和读取数据层在保险、医药、金融页面上是合规团队会问的问题（R14）。', size: 12.5 },
    { t: 'So what: the SDK already judges identifier quality; adding placeholder and empty-value checks is where R1 lands. Automatic collection and data-layer reading are questions compliance teams will ask on insurance, pharma and finance pages (R14).', size: 10, color: C.muted, gap: 3 },
  ], { x: 0.9, y: 5.42, w: 11.6, h: 1.1 }, 's8 sowhat');
  foot(s, '8 个站点的像素版本都是 2.2.1。结论来自请求载荷，脚本本体没有保存。读取数据层的行为与 Disconnect 和 BBC 在 2026 年 2 月的报道一致。', 'All eight sites run pixel 2.2.1. Findings come from request payloads; the script body was not saved. Data-layer reading matches the Disconnect and BBC reports of February 2026.', 8);
  s.addNotes('这一页讲像素自己在做什么。我解码了 8 个站点发给 TikTok 的全部载荷。像素自动发送落地页浏览和互动会话事件，所以只配了 Pageview 的广告主其实已经在提供互动信号。它还上报页面结构化数据、点击元素、表单状态，在 Crocs 上读取了 GTM 数据层。条件测试中，Ulta、Sephora、State Farm 上退出按钮的文字也被自动点击采集上报给了 TikTok，建议 SDK 排除隐私控件。两个要点：一是 SDK 已经给每个标识打诊断标签，但把 Gymshark 的占位邮箱判为有效（22 个载荷，10 个在事件端点），这正是 R1 要补的地方。二是自动采集的范围在受监管行业是合规问题，建议默认收窄。');
}

/* ---------- 9 benchmarks ---------- */
if (!process.env.TT_ONLY || process.env.TT_ONLY === '9') {
  const s = content('产品对标：工具基本齐全，差在有效性、托管门槛和默认值', 'Benchmarks: the toolset is largely complete; gaps are validity, hosting cost and defaults', 9);
  const B = [
    ['匹配质量评分', 'Match quality score', '已有。衡量各匹配键的覆盖率', 'Exists. Measures match-key coverage', 'Meta 的质量接口 2026 年 9 月加入占位值检测', 'Meta\'s quality API added placeholder-value detection in September 2026', '评分不判断值是否有效（R1）', 'The score does not judge validity (R1)'],
    ['可批量读取的质量数据', 'Quality data readable in bulk', '未确认。公开文档中没有找到', 'Unconfirmed. Not found in public documentation', 'Meta 的数据集质量接口面向合作伙伴和代理', 'Meta\'s Dataset Quality API serves partners and agencies', '代理和合作伙伴无法规模化监控（R15）', 'Agencies and partners cannot monitor at scale (R15)'],
    ['服务端接入的门槛', 'Cost of the server path', 'Events API 网关，需要自行托管', 'Events API Gateway, self-hosted', 'Meta 免托管的一键转化 API（2026 年 4 月）；Google 标签网关（2026 年 6 月）', 'Meta one-click Conversions API without hosting (April 2026); Google tag gateway (June 2026)', '没有免托管方案（R15）', 'No hosting-free option (R15)'],
    ['隐私信号', 'Privacy signals', '已有像素同意模式和 LDU', 'Pixel consent mode and LDU exist', 'Meta LDU 在 4 个站点的请求中生效；Google 同意参数 15/15', 'Meta LDU is live in requests on 4 sites; Google consent parameters on 15 of 15', '采用率 0/8。补上是合规对齐，不找回信号（R10）', 'Adoption is 0 of 8. Adding it is compliance parity, not signal recovery (R10)'],
    ['合作伙伴模板', 'Partner templates', 'GTM 模板没有 LDU、同意和自动采集的设置项', 'The GTM templates have no LDU, consent or automatic-collection setting', 'Meta 的模板在同样的位置是复选框或下拉', 'Meta templates have a checkbox or drop-down in the same places', '补齐设置项（第二项请求）', 'Add the settings (ask 2)'],    ['自动采集', 'Automatic collection', '含读取 GTM 数据层', 'Includes reading the GTM data layer', '自动事件；增强型衡量', 'Automatic events; enhanced measurement', '受监管行业默认关闭（R14）', 'Off by default for regulated sectors (R14)'],
  ];
  const rows = [[hcell('能力', 'Capability'), hcell('TikTok 现状', 'TikTok today'), hcell('Meta 和 Google', 'Meta and Google'), hcell('差距与方向', 'Gap and direction')]];
  B.forEach((r) => rows.push([cell(r[0], r[1], { zs: 11.5, bold: true, es: 9 }), cell(r[2], r[3], { zs: 11, es: 9 }), cell(r[4], r[5], { zs: 11, es: 9 }), cell(r[6], r[7], { zs: 11, es: 9, fill: C.hotSoft })]));
  table(s, rows, { x: 0.6, y: 1.55, colW: [2.4, 3.0, 3.7, 3.0], minH: 0.45, maxY: 6.6 }, 's9 bench');
  foot(s, '依据截至 2026-12-23 的公开文档和模板源码。TikTok 是否已有面向合作伙伴的质量接口，需要内部确认。', 'Based on public documentation and template source as of 2026-12-23. Whether TikTok already has a partner-facing quality interface needs internal confirmation.', 9);
  s.addNotes('对标这一页先承认 TikTok 已有的能力：匹配质量评分、Events API 网关、同意模式、LDU 都有。真正的差距是三个。第一，评分衡量的是有没有传，不判断传的对不对，而 Meta 在 2026 年 9 月已经加入占位邮箱和占位手机号的检测。第二，服务端方案需要广告主自己托管，Meta 和 Google 今年都推出了更低门槛的方案。第三，隐私设置能力不缺，但采用率在我们的样本里是 0，需要在合作伙伴模板里补上设置项；条件测试表明这是合规对齐，不会找回退出用户的事件。另外读了五条集成路径的模板：TikTok 的 GTM 模板里没有 LDU、同意和自动采集开关，Meta 在同样的位置是复选框或下拉，这是第二项请求的依据。另有一项我无法从公开资料确认：TikTok 是否已有面向合作伙伴的批量质量接口，需要产品团队回答。');
}

/* ---------- 10 asks ---------- */
if (!process.env.TT_ONLY || process.env.TT_ONLY === '10') {
  const s = content('三项请求', 'Three asks', 10);
  const A = [
    ['产品与诊断：让匹配质量评分判断值是否有效，并向合作伙伴开放', 'Product and diagnostics: make the match quality score judge validity, and open it to partners',
      '把占位邮箱、空值哈希、未哈希的 cookie 计入评分；提供可批量读取的质量接口；评估免托管的服务端方案。',
      'Count placeholder emails, empty-value hashes and unhashed cookies in the score; provide a quality interface readable in bulk; assess a server path that needs no hosting.', 'R1, R4, R11, R15'],
    ['合作伙伴模板：补上隐私设置和自动采集开关', 'Partner templates: add the privacy settings and automatic-collection switch',
      '两个 GTM 模板加 LDU 和同意字段；mParticle 加 LDU，Tealium 加同意映射；去重 id 没填时自动生成；受监管行业默认关闭自动采集。',
      'LDU and consent fields in TikTok\'s GTM templates; an LDU setting in mParticle, a consent mapping in Tealium; a dedup id generated when blank; automatic collection off for regulated sectors.', 'R2, R4, R10, R12, R14'],
    ['内部数据与试点：批准调取 12 个账户的数据并做 3 个对照试点', 'Internal data and pilots: approve a data pull for 12 accounts and three controlled pilots',
      '本报告的服务端判断、影响估算和规模测算都是推断。事件管理工具里的数据可以在两周内把它们变成事实。',
      'The server-path levels, impact estimates and sizing in this report are all inferences. Events Manager data can turn them into facts within two weeks.', 'R3, R7, R11'],
  ];
  A.forEach((a, i) => {
    const x = 0.6 + i * 4.1;
    s.addShape(pptx.ShapeType.rect, { x, y: 1.6, w: 3.9, h: 4.95, fill: { color: C.soft }, line: { color: C.line, width: 0.75 } });
    s.addShape(pptx.ShapeType.rect, { x, y: 1.6, w: 3.9, h: 0.07, fill: { color: C.hot }, line: { color: C.hot, width: 0 } });
    s.addShape(pptx.ShapeType.ellipse, { x: x + 0.25, y: 1.88, w: 0.55, h: 0.55, fill: { color: C.hot }, line: { color: C.hot, width: 0 } });
    s.addText(String(i + 1), { x: x + 0.25, y: 1.88, w: 0.55, h: 0.55, fontFace: F, fontSize: 18, bold: true, color: C.white, align: 'center', valign: 'middle', margin: 0 });
    box(s, [
      { t: a[0], size: 16, bold: true },
      { t: a[1], size: 11.5, color: C.muted, gap: 3 },
      { t: a[2], size: 14, gap: 12 },
      { t: a[3], size: 11.5, color: C.muted, gap: 6 },
    ], { x: x + 0.25, y: 2.58, w: 3.4, h: 3.5 }, `s10 card${i}`);
    box(s, [{ t: `对应建议 / Recs: ${a[4]}`, size: 9.5, color: C.muted }], { x: x + 0.25, y: 6.16, w: 3.4, h: 0.3 }, `s10 recs${i}`);
  });
  foot(s, '第三项是前两项的前提：没有内部数据，前两项的优先级只能靠推断来排。', 'The third ask is the precondition for the first two: without internal data, their priority rests on inference.', 10);
  s.addNotes('三项请求。第一项给产品和诊断团队：让匹配质量评分判断值是否有效，并提供合作伙伴可以批量读取的质量接口。第二项给合作伙伴团队：把隐私设置和自动采集开关补进 TikTok 自己的 GTM 模板，并请 mParticle 和 Tealium 补齐。读过模板后确认了差距：TikTok 的模板里没有 LDU、同意和自动采集的设置项，Meta 在同样的位置有。第三项是今天最需要的决定：批准调取 12 个账户的事件管理数据，并在 3 个账户上做对照试点。我的服务端判断和影响数字都是推断，内部数据两周内就能把它们变成事实。');
}

/* ---------- 11 sizing ---------- */
if (!process.env.TT_ONLY || process.env.TT_ONLY === '11') {
  const s = content('机会规模：现在只能给量级，不能给预测', 'Opportunity size: an order of magnitude, not a forecast', 11);
  box(s, [{ t: '每 1000 万美元受影响花费对应的效率价值', size: 12, bold: true }, { t: 'Efficiency value per $10M of affected spend', size: 10, color: C.muted }], { x: 0.6, y: 1.55, w: 6.6, h: 0.5 }, 's11 cap1');
  const P = [
    ['标识值无效（R1）', 'Invalid identifier values', '0.5% 到 8%', '5 万到 80 万美元', '$50K to $800K'],
    ['无法去重、服务端事件质量（R4、R11）', 'No dedup across paths; server event quality', '0 到 4%', '0 到 40 万美元', '$0 to $400K'],
    ['事件比 Meta 少（R5）', 'Fewer events than Meta', '0 到 2%', '0 到 20 万美元', '$0 to $200K'],
    ['只有像素，转为双通道（R15）', 'Pixel only, moving to both paths', '15%（平台公布的平均值）', '约 150 万美元', 'About $1.5M'],
  ];
  const r1 = [[hcell('问题类型', 'Problem type'), hcell('转化成本改善的情景区间', 'Scenario range, cost per conversion'), hcell('每 1000 万美元', 'Per $10M')]];
  P.forEach((p) => r1.push([cell(p[0], p[1], { zs: 11, es: 9, bold: true }), cell(p[2], '', { zs: 11 }), cell(p[3], p[4], { zs: 11, es: 9 })]));
  table(s, r1, { x: 0.6, y: 2.1, colW: [3.0, 1.9, 1.7], minH: 0.55, maxY: 5.2 }, 's11 problem');

  box(s, [{ t: '全市场情景：需要相信什么', size: 12, bold: true }, { t: 'Market-wide scenario: what you need to believe', size: 10, color: C.muted }], { x: 7.5, y: 1.55, w: 5.2, h: 0.5 }, 's11 cap2');
  const G = [['低', 'Low', '20%', '10%', '0.5%', '约 170 万美元', 'About $1.7M'], ['中', 'Base', '30%', '25%', '3%', '约 3800 万美元', 'About $38M'], ['高', 'High', '40%', '50%', '8%', '约 2.7 亿美元', 'About $272M']];
  const r2 = [[hcell('情景', 'Scenario'), hcell('网页转化花费占比', 'Web-conversion share'), hcell('标识有问题', 'ID defects'), hcell('成本改善', 'Gain'), hcell('效率价值', 'Value')]];
  G.forEach((g) => r2.push([cell(g[0], g[1], { zs: 11, es: 9, bold: true }), cell(g[2], '', { zs: 11 }), cell(g[3], '', { zs: 11 }), cell(g[4], '', { zs: 11 }), cell(g[5], g[6], { zs: 11, es: 9, bold: true })]));
  table(s, r2, { x: 7.5, y: 2.1, colW: [0.75, 1.25, 0.95, 0.8, 1.45], minH: 0.55, maxY: 5.2 }, 's11 grid');

  s.addShape(pptx.ShapeType.rect, { x: 0.6, y: 4.66, w: 12.1, h: 0.94, fill: { color: C.hotSoft }, line: { color: C.hotSoft, width: 0 } });
  s.addShape(pptx.ShapeType.rect, { x: 0.6, y: 4.66, w: 0.08, h: 0.94, fill: { color: C.hot }, line: { color: C.hot, width: 0 } });
  box(s, [
    { t: '高低相差 160 倍，比例全是假设。影响区间的证据分级：方向多为 B 级，幅度几乎全是 D 级，没有 A 级。', size: 13, bold: true },
    { t: 'Low and high differ by a factor of 160, and the ratios are assumptions. The ranges grade B for direction and almost entirely D for magnitude, with none at A.', size: 10, color: C.muted, gap: 3 },
  ], { x: 0.9, y: 4.75, w: 11.6, h: 0.8 }, 's11 caveat');
  box(s, [
    { t: '单个账户的参照：MediaRadar 称 2024 年美国前 10 大 TikTok 广告主每家至少花费 4500 万美元。假设其中 30% 以网页转化为目标（1350 万美元），标识修复对应每年约 7 万到 108 万美元，从只用像素转为双通道约 200 万美元。30% 是假设。这是广告主一侧的效率价值，不是 TikTok 的收入。', size: 11.5 },
    { t: 'Per-account reference: MediaRadar reports each of the top 10 US TikTok advertisers spent at least $45M in 2024. If 30% of that optimises to web conversions ($13.5M), the identifier fix is worth about $70K to $1.08M a year and moving from pixel-only to both paths about $2M. The 30% is an assumption. This is efficiency value on the advertiser side, not TikTok revenue.', size: 9.5, color: C.muted, gap: 3 },
  ], { x: 0.6, y: 5.64, w: 12.1, h: 1.04 }, 's11 reference');
  foot(s, '基数：eMarketer 预测的 2026 年 TikTok 美国广告收入 170 亿美元。没有任何账户的花费或投放数据，AdCurrent 只给排名不给金额。全部数字是情景算术。', 'Base: eMarketer forecast of $17B TikTok US ad revenue for 2026. No spend or delivery data for any account; AdCurrent gives ranks without amounts. All figures are scenario arithmetic.', 11);
  s.addNotes('规模这一页我要先说清楚边界。我没有任何账户的花费数据，所以不给单个账户的金额。左边是每 1000 万美元受影响花费对应的量级：修复标识是 5 万到 80 万美元，从只用像素转为双通道约 150 万美元，后者用的是平台公布的平均值。右边是全市场情景，低、中、高分别是 170 万、3800 万和 2.7 亿美元，相差 160 倍。这个跨度本身就是结论：在拿到两个内部数字之前，规模无法判断。这两个数字是网页转化目标的花费占比，以及标识有效率偏低的账户的花费占比。');
}

/* ---------- 12 accounts ---------- */
if (!process.env.TT_ONLY || process.env.TT_ONLY === '12') {
  const s = content('账户顺序：先做缺陷已测到、修复量小的', 'Account order: start where defects are measured and fixes are small', 12);
  const A = [
    ['Gymshark', '占位邮箱、去重 id 为空、同意时序丢事件', 'Placeholder email, empty dedup id, events lost to consent timing', '去掉占位邮箱，补去重 id，导出两条通道的去重率', 'Drop the placeholder, add the dedup id, export dedup rate by path'],
    ['Sephora', '空值哈希；搜索和购物车没有事件；没有 LDU', 'Empty-value hash; no search or cart events; no LDU', '修正 identify 调用；补事件；LDU 与 Meta 对齐', 'Fix the identify call; add events; align LDU with Meta'],
    ['Crocs', '标识为空对象；SDK 读取数据层', 'Identifier is an empty object; SDK reads the data layer', '把已给 Meta 的 uuid 传给 TikTok；核对 Tealium 连接器', 'Pass the uuid already sent to Meta; check the Tealium connector'],
    ['Samsung US (#23)', '商品页只有 Pageview，Meta 有 ViewContent', 'Pageview only on product pages; Meta gets ViewContent (4 of 4 loads)', '核对服务端事件和去重', 'Check server events and dedup'],
    ['State Farm (#20)', '测到的页面与 Meta 持平；LDU 只给了 Meta', 'Level with Meta on pages tested; LDU sent to Meta only', '报价流程事件、手动匹配、LDU', 'Quote-flow events, manual matching, LDU'],
    ['Ulta Beauty (#12)', '页面退出后仍加载标签（单次测试）', 'Tags still load after the on-page opt-out (single test)', '核实退出流程；补测商品页到结账', 'Verify the opt-out flow; test product page to checkout'],
    ['Adobe (#5)', '仅第三方扫描见到，状态待核实', 'Seen in third-party scans only; status to verify', '在账户内确认像素和事件', 'Confirm pixel and events in the account'],
    ['AT&T (#10)', '无像素；对 Meta 的隐私和标识配置成熟', 'No pixel; mature privacy and identity setup for Meta', '确认是否有 Events API；提供受监管行业方案', 'Confirm Events API use; offer the regulated-sector setup'],
    ['Liberty Mutual, Verizon, Capital One', '无像素，被扫描的页面全部是 0', 'No pixel; zero on every scanned page', '给法务的书面说明，以 State Farm 为参照', 'A written brief for legal, with State Farm as reference'],
    ['DoorDash, Uber, Amazon, Walmart, Target', '以应用为主（像素只在招募和登录页），或自有闭环', 'App-first (pixel on sign-up pages only) or closed loop', '不作为像素工作的对象；DoorDash 和 Uber 核对应用事件', 'Not a target for pixel work; check app events for DoorDash, Uber'],
  ];
  const rows = [[hcell('#', ''), hcell('账户 / Account', ''), hcell('主要问题 / Main problem', ''), hcell('第一步 / First step', '')]];
  A.forEach((a, i) => {
    const fill = i < 3 ? C.hotSoft : C.white;
    rows.push([cell(String(i + 1), '', { zs: 10.5, bold: true, align: 'center', fill }), cell(a[0], '', { zs: 10.5, bold: true, fill }), cell(a[1], a[2], { zs: 10, es: 8.5, fill }), cell(a[3], a[4], { zs: 10, es: 8.5, fill })]);
  });
  table(s, rows, { x: 0.6, y: 1.5, colW: [0.45, 2.95, 4.35, 4.35], minH: 0.3, maxY: 6.62 }, 's12 accounts');
  foot(s, '排序依据是证据强度和修复难度，不是花费。前三个账户（红色底）不在前 25 名，但缺陷已经测到，最快能拿到对照结果。', 'Ordered by strength of evidence and ease of fix, not spend. The first three (shaded) are outside the top 25, but their defects are measured and they give the fastest controlled result.', 12);
  s.addNotes('账户顺序按证据强度和修复难度排，不按花费排。前三个是 Gymshark、Sephora、Crocs，缺陷已经测到，修复量小，最适合做对照试点。第四到第六是头部 25 名里已有像素的三个账户。Adobe 需要先在账户内确认状态。AT&T 对 Meta 的隐私和标识配置很成熟，说明没有 TikTok 像素不是能力问题。金融和电信类需要给法务的书面说明，State Farm 可以作为参照。Amazon、Walmart、Target 是自有闭环，不建议投入像素工作。');
}

/* ---------- 13 pilot ---------- */
if (!process.env.TT_ONLY || process.env.TT_ONLY === '13') {
  const s = content('十周试点，以及什么情况下应当停止', 'Ten-week pilot, and when to stop', 13);
  const Ph = [
    ['第 0 到 2 周', 'Weeks 0 to 2', '核对内部数据', 'Check internal data', '12 个账户：按来源拆分的事件数、去重率、各匹配键的覆盖率和有效率、带 LDU 的事件占比。', 'Twelve accounts: events by source, dedup rate, coverage and validity per match key, share of events with LDU.'],
    ['第 2 到 4 周', 'Weeks 2 to 4', '3 个试点账户完成修复', 'Fixes on three pilot accounts', '候选：Gymshark、Sephora、Crocs。修标识、补去重 id、加隐私字段。', 'Candidates: Gymshark, Sephora, Crocs. Fix identifiers, add the dedup id, add privacy fields.'],
    ['第 4 到 8 周', 'Weeks 4 to 8', '前后对比和拆分测试', 'Before-and-after and split test', '主指标：匹配率、去重率、归因转化数。转化成本为次要指标，转化量不够时合并账户或延长。', 'Primary: match rate, dedup rate, attributed conversions. Cost per conversion is secondary; pool accounts or extend where volume is low.'],
    ['第 8 到 10 周', 'Weeks 8 to 10', '复盘并决定是否产品化', 'Readout and product decision', '决定是否把修复做进合作伙伴模板和诊断规则，并用实测值替换情景区间。', 'Decide whether to build the fixes into partner templates and diagnostic rules; replace scenario ranges with measured values.'],
  ];
  Ph.forEach((p, i) => {
    const x = 0.6 + i * 3.05;
    s.addShape(pptx.ShapeType.rect, { x, y: 1.55, w: 2.9, h: 0.5, fill: { color: i === 0 ? C.hot : C.navy }, line: { color: C.white, width: 0 } });
    s.addText(`${p[0]} / ${p[1]}`, { x: x + 0.12, y: 1.55, w: 2.7, h: 0.5, fontFace: F, fontSize: 11, bold: true, color: C.white, valign: 'middle', margin: 0 });
    s.addShape(pptx.ShapeType.rect, { x, y: 2.05, w: 2.9, h: 2.3, fill: { color: C.soft }, line: { color: C.line, width: 0.75 } });
    box(s, [
      { t: p[2], size: 13.5, bold: true },
      { t: p[3], size: 10, color: C.muted, gap: 2 },
      { t: p[4], size: 11, gap: 8 },
      { t: p[5], size: 9, color: C.muted, gap: 4 },
    ], { x: x + 0.15, y: 2.15, w: 2.6, h: 2.14 }, `s13 phase${i}`);
  });
  box(s, [{ t: '什么情况下应当停止 / When to stop', size: 13, bold: true }], { x: 0.6, y: 4.5, w: 12.1, h: 0.32 }, 's13 stophead');
  const St = [
    ['第一项请求', 'Ask 1', '离线统计显示无效值涉及的花费占比低于 1%：有效性校验降为低优先级。', 'An offline count shows invalid values on under 1% of spend: validity checking drops to low priority.'],
    ['第二项请求', 'Ask 2', '经这些模板接入的花费占比很低：改为文档和诊断提示，不改模板。', 'Little spend comes through these templates: switch to documentation and diagnostic prompts and leave the templates.'],
    ['第三项请求', 'Ask 3', '第 0 到 2 周的数据显示服务端事件已带齐标识和去重 id：本报告多数建议不成立，停止并说明。', 'Weeks 0 to 2 show server events already carry full identifiers and dedup ids: most recommendations here do not hold; stop and say so.'],
  ];
  St.forEach((t, i) => {
    const x = 0.6 + i * 4.1;
    s.addShape(pptx.ShapeType.rect, { x, y: 4.93, w: 0.06, h: 1.2, fill: { color: C.bar }, line: { color: C.bar, width: 0 } });
    box(s, [{ t: `${t[0]} / ${t[1]}`, size: 10.5, bold: true, color: C.muted }, { t: t[2], size: 11.5, gap: 3 }, { t: t[3], size: 9, color: C.muted, gap: 3 }], { x: x + 0.18, y: 4.9, w: 3.65, h: 1.62 }, `s13 stop${i}`);
  });
  foot(s, '今天需要的决定：批准调取 12 个账户的事件管理数据。这是把推断变成事实的最短路径。', 'Decision needed today: approve the Events Manager data pull for 12 accounts. It is the shortest path from inference to fact.', 13);
  s.addNotes('试点分四段，共十周。前两周核对 12 个账户的内部数据；第二到第四周在 Gymshark、Sephora、Crocs 上完成修复；第四到第八周做前后对比和拆分测试，主指标是匹配率、去重率和归因转化数，这些在修复后几天内可见，转化成本作为次要指标；最后两周复盘并决定是否产品化。下半页是三项请求各自的停止条件，在开始之前先说清楚。如果离线统计显示无效值涉及的花费占比低于 1%，有效性校验降为低优先级。如果经这些模板接入的花费占比很低，第二项改为文档和诊断提示。如果前两周的数据显示服务端事件已经带齐了标识和去重 id，本报告的多数建议不成立，应当停止。今天需要的决定只有一个：批准调取 12 个账户的事件管理数据。');
}

/* ---------- 14 not done and limits ---------- */
if (!process.env.TT_ONLY || process.env.TT_ONLY === '14') {
  const s = content('没有做的测试，以及结论的边界', 'Tests not run, and the limits of the conclusions', 14);
  box(s, [{ t: '没有做的测试，以及因此还不能确定的事', size: 12, bold: true }, { t: 'Tests not run, and what each leaves open', size: 10, color: C.muted }], { x: 0.6, y: 1.55, w: 8.0, h: 0.5 }, 's14 cap1');
  const N = [
    ['TikTok 内部数据（Events Manager，约 12 个账户）', 'TikTok internal data (Events Manager, about 12 accounts)', '服务端事件是否送达、匹配质量、去重是否成功，目前都是推断', 'Whether server events arrive, match quality and dedup success all remain inferences', C.hotSoft],
    ['真实的 Safari 和应用内浏览器', 'Real Safari and in-app browsers', '移动端结果不包含 Safari 对 cookie 的限制', 'Mobile results exclude Safari\'s cookie limits', C.white],
    ['结账页、购买事件、State Farm 报价流程', 'Checkout, purchase events, State Farm quote flow', '购买事件全部未测', 'No purchase event was tested', C.white],
    ['Sephora、State Farm、Crocs 的页面退出；Ulta 的重复', 'On-page opt-out on Sephora, State Farm, Crocs; a repeat on Ulta', '退出后的行为只有 3 个站点的证据，Ulta 是单次观察', 'Post-opt-out behaviour rests on three sites; Ulta is a single observation', C.white],
    ['住宅 IP 和其他州；8 个被拦截的站点', 'Residential IP and other states; the 8 blocked sites', '同意行为只代表一个加州数据中心 IP；8 个站点只有公开扫描的旁证', 'Consent behaviour reflects one California data-centre IP; the 8 sites rest on public scans', C.white],
    ['Samsung 1 月重新扫描；创意中心逐品牌核对；合作伙伴界面实际配置', 'Samsung re-scan in January; per-brand check in Creative Center; configuring templates in partner UIs', '规则时效、投放目标分组、模板审计没有实测', 'Rule expiry, objective grouping and the template audit are untested in practice', C.white],
  ];
  const rows = [[hcell('没有做', 'Not done'), hcell('还不能确定的事', 'What it leaves open')]];
  N.forEach((n) => rows.push([cell(n[0], n[1], { zs: 10.5, es: 8.5, bold: true, fill: n[4] }), cell(n[2], n[3], { zs: 10.5, es: 8.5, fill: n[4] })]));
  table(s, rows, { x: 0.6, y: 2.02, colW: [4.0, 4.0], minH: 0.4, maxY: 6.68 }, 's14 notdone');
  box(s, [{ t: '结论的边界', size: 12, bold: true }, { t: 'Limits of the conclusions', size: 10, color: C.muted }], { x: 8.9, y: 1.55, w: 3.8, h: 0.5 }, 's14 cap2');
  const Lm = [
    ['只能看到浏览器端。服务端回传的等级是依据旁证的推断。', 'Browser-side only. Server-path levels are inferences from indirect evidence.'],
    ['样本小：32 个站点，24 个完整加载；每个 GPC 和拒绝条件只跑一次、两个页面。', 'Small sample: 32 sites, 24 complete loads; each GPC and reject condition ran once, on two pages.'],
    ['排名、花费、访问量是第三方模型估算。', 'Ranks, spend and visits are third-party modeled estimates.'],
    ['影响区间和机会规模是情景算术，不是测量值。', 'Impact ranges and sizing are scenario arithmetic, not measurements.'],
    ['合规内容不构成法律意见；产品对标依据截至 2026-12-23 的公开文档。', 'Compliance content is not legal advice; benchmarks rest on public documentation as of 23 December 2026.'],
  ];
  Lm.forEach((l, i) => {
    const y = 2.1 + i * 0.9;
    s.addShape(pptx.ShapeType.rect, { x: 8.9, y: y + 0.03, w: 0.06, h: 0.76, fill: { color: C.bar }, line: { color: C.bar, width: 0 } });
    box(s, [{ t: l[0], size: 11 }, { t: l[1], size: 9, color: C.muted, gap: 2 }], { x: 9.08, y, w: 3.62, h: 0.84 }, `s14 lim${i}`);
  });
  foot(s, '完整清单见报告第 16 章：14 项测试的状态和 21 条局限。红色底的一项只有内部权限可以完成，也是对本研究最强的验证。', 'Full list in report chapter 16: status of 14 tests and 21 limitations. The shaded item needs internal access and is the strongest validation of this study.', 14);
  s.addNotes('这一页把没有做的事情和结论的边界说清楚。左边是六组没有做的测试，以及每一组留下的不确定。最重要的是第一行：服务端事件是否送达、匹配质量、去重是否成功，只有事件管理工具里的内部数据能确认，我没有权限，这也是第三项请求的原因。其余几项：真实 Safari 和应用内浏览器需要真机；购买事件需要下单，本研究没有做；页面退出只在 3 个站点完成，Ulta 的结果是单次观察；美国 IP 只有一个加州的数据中心 IP；8 个站点被拦截，只有公开扫描的旁证。右边是五条边界：只看浏览器端；样本小；排名和花费是第三方估算；影响和规模是情景算术；合规内容不是法律意见。完整清单在报告第 16 章。');
}

/* ---------- 15 sources ---------- */
if (!process.env.TT_ONLY || process.env.TT_ONLY === '15') {
  const s = content('数据来源，以及在哪里查细节', 'Sources, and where to check the detail', 15);
  box(s, [{ t: '数据来源、用途和性质', size: 12, bold: true }, { t: 'Sources, what each is used for, and what kind of evidence it is', size: 10, color: C.muted }], { x: 0.6, y: 1.55, w: 7.9, h: 0.5 }, 's15 cap1');
  const S = [
    ['本研究的抓包和标签容器文件', 'This study\'s captures and tag-container files', '供应商分布、信号质量、条件测试', 'Vendor distribution, signal quality, condition tests', '一手观察', 'First-hand observation', C.ok],
    ['urlscan.io 公开扫描', 'urlscan.io public scans', '被拦截的站点、首页以外的页面', 'Blocked sites, pages beyond the homepage', '便利样本', 'Convenience sample', C.white],
    ['HTTP Archive、W3Techs', '', '大样本的像素覆盖率', 'Pixel coverage in large samples', '口径各不相同', 'Bases differ', C.white],
    ['AdCurrent、Semrush、MediaRadar、eMarketer', '', '选站、头部名单、流量和花费背景', 'Site selection, top-spender list, traffic and spend context', '第三方模型估算', 'Third-party modeled estimates', C.white],
    ['TikTok、Meta、Google 官方文档；合作伙伴模板源码', 'TikTok, Meta and Google documentation; partner template source', '机制、产品对标、模板审计', 'Mechanics, benchmarks, template audit', '公开资料，截至 2026-12-23', 'Public, as of 23 December 2026', C.white],
    ['法规原文、执法公告、律所简报、行业研究', 'Statutes, enforcement notices, law-firm briefings, industry research', '合规环境和基准数字', 'Compliance context and benchmark figures', '部分为二手报道', 'Partly secondary reporting', C.white],
  ];
  const rows = [[hcell('来源', 'Source'), hcell('用途', 'Used for'), hcell('性质', 'Kind of evidence')]];
  S.forEach((r) => rows.push([cell(r[0], r[1], { zs: 10.5, es: 8.5, bold: true }), cell(r[2], r[3], { zs: 10, es: 8.5 }), cell(r[4], r[5], { zs: 10, es: 8.5, fill: r[6] })]));
  table(s, rows, { x: 0.6, y: 2.08, colW: [3.3, 2.6, 2.0], minH: 0.4, maxY: 6.66 }, 's15 sources');
  box(s, [{ t: '公开资料索引：7 类 92 条', size: 12, bold: true }, { t: 'Public references: 92 items in seven groups', size: 10, color: C.muted }], { x: 8.8, y: 1.55, w: 3.9, h: 0.5 }, 's15 cap2');
  const R = [['TikTok 官方文档与公告', 'TikTok official documentation', 26], ['TikTok 官方案例', 'TikTok official case studies', 10], ['Meta 与 Google 官方', 'Meta and Google official', 11], ['合作伙伴与标签管理平台', 'Partner and tag-management platforms', 10], ['法规与执法', 'Law and enforcement', 15], ['市场数据与大样本研究', 'Market data and large-sample research', 15], ['浏览器、隐私标准与媒体报道', 'Browsers, privacy standards and press', 5]];
  table(s, R.map((r) => [cell(String(r[2]), '', { zs: 12, bold: true, align: 'center', fill: C.soft }), cell(r[0], r[1], { zs: 10, es: 8 })]), { x: 8.8, y: 2.08, colW: [0.6, 3.3], minH: 0.3, maxY: 5.32 }, 's15 refs');
  s.addShape(pptx.ShapeType.rect, { x: 8.8, y: 5.36, w: 3.9, h: 1.3, fill: { color: C.hotSoft }, line: { color: C.hotSoft, width: 0 } });
  box(s, [
    { t: '在哪里查 / Where to check', size: 10, bold: true },
    { t: '报告：第 2 章方法，第 16 章局限，附录 A 至 G', size: 9.5, gap: 2 },
    { t: '仪表盘：“方法与局限”和“数据与来源”两页', size: 9.5 },
    { t: '项目文件夹：scripts/、data/、docs/', size: 9.5 },
    { t: 'Report chapters 2 and 16, appendices A to G; dashboard tabs Method & limits, Data & sources; folders scripts/, data/, docs/', size: 8, color: C.muted, gap: 2 },
  ], { x: 8.95, y: 5.4, w: 3.66, h: 1.24 }, 's15 where');
  foot(s, 'TikTok 没有官方的广告主排名。本研究没有使用任何内部数据。每条来源的取得方式和局限见报告附录 F，全部链接见附录 G。', 'TikTok publishes no official advertiser ranking. No internal data was used. How each source was obtained and its limits are in report appendix F; all links are in appendix G.', 15);
  s.addNotes('最后一页是来源。左边按性质分：一手观察只有本研究自己的抓包和标签容器文件；urlscan 是便利样本，用来补被拦截的站点和首页以外的页面；HTTP Archive 和 W3Techs 提供大样本的覆盖率；AdCurrent、Semrush、MediaRadar、eMarketer 都是第三方模型估算，用来选站和提供流量、花费背景；官方文档和合作伙伴模板源码用于机制解释、产品对标和模板审计；法规和行业研究用于合规环境和基准数字，其中部分是二手报道。右边是公开资料索引的分类和数量，共 92 条，全部链接在报告附录 G。要查细节：报告第 2 章是方法，第 16 章是没有做的测试和局限，附录 A 到 G 是数据、脚本、数字复核和来源；仪表盘有对应的两页；原始数据和脚本在项目文件夹里。');
}

if (warns.length) console.log('FIT WARNINGS\n' + warns.join('\n')); else console.log('FIT OK: no overflow predicted');
await save(process.env.TT_OUT || 'deliverables/TikTok广告主网站埋点研究_汇报.pptx', pptx);
