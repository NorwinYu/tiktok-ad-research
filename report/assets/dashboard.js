(function () {
  const { D, T, esc, ev, siteBy, caseBy } = R;
  const DP = D.deep, TS = DP.tests, M = D.method;
  const notes = (a) => `<div style="margin-top:10px">${R.plainList(a)}</div>`;
  const $ = (q, el) => (el || document).querySelector(q);
  const TABS = [['overview', ['概览', 'Overview']], ['vendors', ['供应商分布', 'Vendors']], ['quality', ['TikTok 埋点质量', 'Tag quality']], ['deep', ['SDK 与对标', 'SDK & benchmarks']], ['model', ['信号与服务端', 'Signals & server']], ['legal', ['合规与退出信号', 'Compliance']], ['sites', ['站点案例', 'Sites']], ['recs', ['优化建议', 'Recommendations']], ['plan', ['规模与试点', 'Sizing & pilot']], ['method', ['方法与局限', 'Method & limits']], ['sources', ['数据与来源', 'Data & sources']]];
  const S = { lang: 'zh', tab: 'overview', q: '', cat: 'all', tt: 'all', full: false, sort: 'rank', site: 'sephora', cell: ['gymshark', 'load'], fcell: ['sephora', 'search'], caseKey: 'sephora', pri: 'all', own: 'all' };
  try { const l = localStorage.getItem('ttstudy.lang'); if (['zh', 'en', 'both'].includes(l)) S.lang = l; } catch (e) { /* storage unavailable */ }
  const h0 = location.hash.slice(1);
  if (TABS.some((t) => t[0] === h0)) S.tab = h0;

  const card = (title, sub, body) => `<section class="card"><h2>${T(title)}</h2>${sub ? `<p class="sub">${T(sub)}</p>` : ''}${body}</section>`;
  const fseg = (name, opts, cur) => `<span class="fseg" role="group">${opts.map(([v, l]) => `<button data-set="${name}" data-val="${v}" aria-pressed="${cur === v}">${T(l)}</button>`).join('')}</span>`;

  function shell() {
    $('#app').innerHTML = `<header class="top"><div class="wrap"><div class="bar"><div><h1>${T(D.title)}</h1><p>${T(D.subtitle)}</p></div>
      <div class="ctl"><div class="seg" role="group" aria-label="Language">${[['zh', '中文'], ['en', 'EN'], ['both', '双语 / Both']].map(([k, l]) => `<button data-lang="${k}">${l}</button>`).join('')}</div><div class="meta">${T(D.period)} · ${T(D.audience)}</div></div></div>
      <nav class="tabs" role="tablist">${TABS.map(([k, l]) => `<button role="tab" data-tab="${k}">${T(l)}</button>`).join('')}</nav></div></header>
      <main class="wrap" id="view"></main>
      <footer class="wrap foot">${T(['数据截至 2026-12-23。埋点结论均为浏览器端观察；服务端回传的判断是依据旁证的推断。影响数字是情景估算，不是测量值。合规内容不构成法律意见。排名、花费、访问量为第三方估算。', 'Data as of 2026-12-23. Tagging findings are browser-side observations; server-side levels are inferences from indirect evidence. Impact figures are scenario estimates, not measurements. Compliance content is not legal advice. Rankings, spend and visits are third-party estimates.'])}</footer>`;
  }
  function chrome() {
    document.body.className = `lang-${S.lang} dash`;
    document.querySelectorAll('[data-lang]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.lang === S.lang));
    document.querySelectorAll('[data-tab]').forEach((b) => b.setAttribute('aria-selected', b.dataset.tab === S.tab));
  }

  /* ---------- views ---------- */
  function vOverview() {
    const p1 = D.recs.filter((r) => r.pri === 'P1');
    return R.kpis() + `<div class="scopebox">${T(D.scope, true)}<p class="lnks"><button class="lnk" data-tab="method">${T(['查看方法、判定规则和没有做的测试', 'See method, decision rules and tests not run'])} →</button><button class="lnk" data-tab="sources">${T(['查看数据、脚本和来源', 'See data, scripts and sources'])} →</button></p></div><div class="grid2">${card(['主要发现', 'Key findings'], null, `<div class="findings">${R.findings()}</div>`)}
      <div class="stack">${card(['广告厂商覆盖率', 'Ad-vendor coverage'], ['24 个完整扫描的站点中，加载该厂商标签的站点数', 'Sites loading each vendor\'s tag, out of 24 completely scanned sites'], R.coverageChart(450))}
      ${card(['TikTok 像素状态', 'TikTok pixel status'], ['全部 32 个站点', 'All 32 sites'], R.statusStrip(450))}
      ${card(['第一优先级建议', 'Priority 1 recommendations'], ['点击查看详情', 'Click for details'], `<div class="p1list stack">${p1.map((r) => `<button data-rec="${r.id}"><b>${r.id}</b><span>${T(r.t, true)}</span><span>${r.owners.map((o) => `<span class="pill own">${T(D.own[o])}</span>`).join(' ')}</span></button>`).join('')}</div>`)}</div></div>
      ${card(['三项请求', 'Three asks'], ['详见“规模与试点”页', 'Details on the Sizing & pilot tab'], R.asks() + `<p style="margin-top:10px"><button class="lnk" data-tab="plan">${T(['查看机会规模与试点计划', 'Open sizing and pilot plan'])} →</button></p>`)}
      ${card(['服务端回传的可能性', 'Likelihood of server-side reporting'], ['浏览器看不到 Events API，以下等级是依据旁证的推断。点击查看依据。', 'The browser cannot see the Events API; these levels are inferences from indirect evidence. Click for the evidence.'], R.serverChips() + R.serverLegend())}
      ${card(['头部广告主按投放目标分组', 'Top spenders grouped by campaign objective'], ['AdCurrent 估算的美国前 25 大 TikTok 广告主中扫描的 22 个。分组是推断。点击站点查看详情。', '22 scanned sites from AdCurrent\'s modeled top 25 US TikTok advertisers. The grouping is an inference. Click a site for details.'], R.objChart() + `<p style="margin-top:10px"><button class="lnk" data-tab="vendors">${T(['查看分组依据', 'See the basis for each group'])} →</button></p>`)}
      ${card(['值得推广的做法', 'Practices worth spreading'], null, R.plainList(D.good))}`;
  }

  function filtered() {
    const q = S.q.trim().toLowerCase();
    const L = D.sites.filter((s) => (S.cat === 'all' || s.cat[1] === S.cat) && (S.tt === 'all' || (S.tt === 'present' ? s.tiktok === 'present' || s.tiktok === 'inconsistent' : s.tiktok === S.tt)) && (!S.full || s.scan === 'full') && (!q || (s.name + ' ' + s.domain).toLowerCase().includes(q)));
    const nv = (s) => D.vendors.filter((v) => s.vendors[v.key] === 1 || s.vendors[v.key] === 3).length;
    const cmp = { rank: (a, b) => (a.rank == null ? 99 : a.rank) - (b.rank == null ? 99 : b.rank), name: (a, b) => a.name.localeCompare(b.name), vendors: (a, b) => nv(b) - nv(a), visits: (a, b) => (b.visits || 0) - (a.visits || 0) }[S.sort];
    return L.sort(cmp);
  }
  function vVendors() {
    const cats = [...new Map(D.sites.map((s) => [s.cat[1], s.cat])).values()];
    return `<div class="split"><section class="card"><h2>${T(['站点与广告厂商矩阵', 'Site by ad-vendor matrix'])}</h2><p class="sub">${T(['点击任一行查看站点详情', 'Click a row for site details'])}</p>
      <div class="controls"><input type="search" id="q" placeholder="Search / 搜索站点" value="${esc(S.q)}" aria-label="Search sites">
      <select id="cat" aria-label="Category"><option value="all">${S.lang === 'en' ? 'All categories' : S.lang === 'zh' ? '全部类别' : '全部类别 / All categories'}</option>${cats.map((c) => `<option value="${esc(c[1])}"${S.cat === c[1] ? ' selected' : ''}>${S.lang === 'en' ? esc(c[1]) : S.lang === 'zh' ? esc(c[0]) : esc(c[0] + ' / ' + c[1])}</option>`).join('')}</select>
      ${fseg('tt', [['all', ['全部', 'All']], ['present', ['有 TikTok', 'TikTok']], ['absent', ['未见', 'None seen']], ['unknown', ['被拦', 'Blocked']]], S.tt)}
      <select id="sort" aria-label="Sort">${[['rank', ['按广告主排名', 'By advertiser rank']], ['vendors', ['按厂商数量', 'By vendor count']], ['visits', ['按访问量', 'By visits']], ['name', ['按名称', 'By name']]].map(([v, l]) => `<option value="${v}"${S.sort === v ? ' selected' : ''}>${S.lang === 'en' ? l[1] : S.lang === 'zh' ? l[0] : l[0] + ' / ' + l[1]}</option>`).join('')}</select>
      <label><input type="checkbox" id="full"${S.full ? ' checked' : ''}>${T(['只看完整扫描', 'Complete scans only'])}</label><span class="count" id="count"></span></div>
      <div class="scroll" id="hm"></div>${R.hmLegend()}</section><aside class="card detail" id="sd"></aside></div>
      ${card(['怎么读这张图', 'How to read this'], null, R.plainList(D.vendornotes))}
      ${card(['头部广告主按投放目标分组', 'Top spenders grouped by campaign objective'], ['只对可能以网页转化为目标的一组计算像素缺口', 'The pixel gap is computed only for the group likely to optimise to web conversions'], `<p class="lead">${T(DP.objective.intro, true)}</p>${R.objChart()}<div class="scroll" style="margin-top:12px">${R.objectiveSummary()}</div><div style="margin-top:10px">${R.plainList(DP.objective.notes)}</div><details class="more"><summary>${T(['逐个广告主的分组依据和像素状态', 'Basis for the group and pixel status, advertiser by advertiser'])}</summary><div class="scroll">${R.objectiveTable()}</div>${R.gLegend()}</details><details class="more"><summary>${T(['按站点上的标签分组', 'Grouped by the tags on the site'])}</summary>${R.top25()}</details>`)}
      ${card(['大样本校验', 'Large-sample check'], ['公开数据中各家像素的铺设面', 'How widely each pixel is deployed in public data'], `<p class="lead">${T(DP.sample.intro, true)}</p><div class="cols2"><div><h3 class="h">${T(DP.sample.barcap)}</h3>${R.gbars(DP.sample.bars)}<div style="margin-top:10px">${R.plainList(DP.sample.notes)}</div></div><div class="scroll">${R.sampleTable()}</div></div>`)}
      ${card(['首页以外的页面', 'Pages beyond the homepage'], ['urlscan.io 过去 365 天的公开扫描，覆盖各品牌的所有子域名和页面', 'Public urlscan.io scans from the last 365 days across every subdomain and page of each brand'], `<p class="lead">${T(DP.landing.intro, true)}</p><div class="scroll">${R.landingTable()}</div>${R.gLegend()}<div style="margin-top:10px">${R.plainList(DP.landing.notes)}</div>`)}`;
  }
  function updVendors() {
    const L = filtered();
    $('#hm').innerHTML = L.length ? R.heatmap(L, { cat: true, tms: true }) : `<p class="muted">${T(['没有符合条件的站点', 'No site matches the filters'])}</p>`;
    $('#count').innerHTML = `${L.length} / ${D.sites.length}`;
    const tr = $(`#hm tr[data-site="${S.site}"]`); if (tr) tr.classList.add('sel');
    $('#sd').innerHTML = siteDetail(siteBy[S.site]);
  }
  function siteDetail(s) {
    const seen = D.vendors.filter((v) => s.vendors[v.key] === 1 || s.vendors[v.key] === 3);
    const row = (l, v) => `<dt>${T(l)}</dt><dd>${v}</dd>`;
    return `<h2>${esc(s.name)} ${R.ttPill(s)}</h2><div class="dom">${esc(s.domain)}</div><dl class="kv">
      ${row(['类别', 'Category'], T(s.cat))}${row(['广告主排名', 'Advertiser rank'], s.rank ? '#' + s.rank + ' (AdCurrent)' : T(['未进前 25', 'Not in top 25']))}
      ${row(['扫描', 'Scan'], s.scan === 'full' ? T(['完整', 'Complete']) : T(['被拦或不完整', 'Blocked or incomplete']))}
      ${s.pixel ? row(['Pixel ID', 'Pixel ID'], `<span class="mono">${esc(s.pixel)}</span>`) : ''}${row(['标签管理', 'Tag manager'], esc(s.tms))}
      ${s.urlscan && s.urlscan[0] ? row(['第三方扫描', 'Third-party scans'], `${s.urlscan[1]} / ${s.urlscan[0]} ${T(['次有 TikTok', 'with TikTok'])}`) : ''}
      ${s.visits ? row(['月访问量', 'Monthly visits'], R.fmtVisits(s.visits)) + row(['移动端占比', 'Mobile share'], R.pct(s.mobile)) + row(['美国占比', 'US share'], R.pct(s.us_share)) : ''}</dl>
      <p class="note">${T(s.note, true)}</p>
      <div class="chips" style="margin-top:10px">${seen.map((v) => `<span class="chip">${esc(v.name)}</span>`).join('') || `<span class="muted">${T(['没有观察到广告厂商', 'No ad vendor observed'])}</span>`}</div>
      ${caseBy[s.key] ? `<p style="margin-top:12px"><button class="lnk" data-case="${s.key}">${T(['查看站点案例', 'Open site case'])} →</button></p>` : ''}`;
  }

  function vQuality() {
    return `${card(['TikTok 实施评分表', 'TikTok implementation scorecard'], ['8 个有像素并做过测试的站点。点击单元格查看依据。', 'Eight sites with the pixel that were tested. Click a cell for the evidence.'], `<div class="scroll">${R.scorecard()}</div>${R.scoreLegend()}<div class="dbox" id="scd"></div><p class="note" style="margin-top:8px">${T(D.scorenote, true)}</p>`)}
      ${card(['逐步对照：TikTok 与 Meta', 'Step by step: TikTok versus Meta'], ['同一页面上两家各自收到的事件。点击单元格查看说明。', 'Events each vendor received on the same page. Click a cell for notes.'], `<div class="scroll">${R.funnelMatrix()}</div>${R.funnelLegend()}<div class="dbox" id="fd"></div>`)}
      ${card(['点击 id 在移动端浏览器标识下是否保持', 'Whether the click id persists under a mobile user agent'], ['8 个站点，落地页和下一页', 'Eight sites, landing page and next page'], `<p class="lead">${T(TS.clickid.intro, true)}</p><div class="scroll">${R.testClickid()}</div>${R.rLegend()}${notes(TS.clickid.notes)}`)}
      ${card(['同一页面上 TikTok 与 Meta 收到的站点事件', 'Site events TikTok and Meta received on the same page'], ['3 次全新会话和第二个页面的对照', 'Three fresh sessions and the comparison on the second page'], `<p class="lead">${T(TS.samepage.intro, true)}</p><div class="scroll">${R.testSamepage()}</div>${R.rLegend()}${notes(TS.samepage.notes)}`)}
      ${card(['值得推广的做法', 'Practices worth spreading'], null, R.plainList(D.good))}`;
  }
  function updQuality() {
    document.querySelectorAll('td.s.sel,td.f.sel').forEach((e) => e.classList.remove('sel'));
    const [sk, dk] = S.cell, c = D.score[sk][dk], dim = D.dims.find((d) => d.key === dk);
    const a = $(`td.s[data-site="${sk}"][data-dim="${dk}"]`); if (a) a.classList.add('sel');
    $('#scd').innerHTML = `<h4>${esc(siteBy[sk].name)} · ${T(dim.t)} <span class="pill s-${c.st}">${T(D.status[c.st])}</span></h4><p>${T(c.t, true)}</p><div style="margin-top:4px">${ev(c.ev)}</div>`;
    const [fk, st] = S.fcell, f = D.funnel[fk][st], step = D.steps.find((x) => x.key === st);
    const b = $(`td.f[data-site="${fk}"][data-step="${st}"]`); if (b) b.classList.add('sel');
    $('#fd').innerHTML = `<h4>${esc(siteBy[fk].name)} · ${T(step.t)} <span class="pill f-${f.st}">${T(D.fstatus[f.st])}</span></h4><dl class="pair"><dt>TikTok</dt><dd>${esc(f.tt)}</dd><dt>Meta</dt><dd>${esc(f.meta)}</dd></dl>${f.note ? `<p>${T(f.note, true)}</p>` : ''}<div style="margin-top:4px">${ev(f.ev)}</div>`;
  }

  function vModel() {
    const paras = (a) => a.map((p) => `<p class="lead">${T(p, true)}</p>`).join('');
    return `${card(['事件如何变成出价', 'How a website event becomes a bid'], null, `<p class="lead">${T(D.model.intro, true)}</p>${R.modelChain()}`)}
      ${card(['每类信号的用途与观察到的问题', 'What each signal is used for, and the defects observed'], ['把本研究的埋点问题对应到上面的环节', 'Each tagging defect in this study mapped to a stage above'], `<div class="scroll">${R.modelTable()}</div><div style="margin-top:10px">${R.plainList(D.model.notes)}</div>`)}
      ${card(['各站点是否可能通过 Events API 回传', 'Is each site likely to report through the Events API?'], null, `<p class="lead">${T(D.server.intro, true)}</p>${R.serverLegend()}<div class="scroll" style="margin-top:8px">${R.serverTable()}</div><div style="margin-top:10px">${R.plainList(D.server.notes)}</div>`)}`;
  }
  function vLegal() {
    return `${R.callout(D.legal.disclaimer)}
      ${card(['适用的规则与执法', 'Rules and enforcement that apply'], ['按与网页像素和 Events API 的相关程度整理', 'Organised by relevance to the web pixel and the Events API'], `<div class="scroll">${R.regimeTable()}</div>`)}
      ${card(['各站点的同意与退出处理', 'Consent and opt-out handling by site'], ['容器配置和抓包中观察到的行为', 'Behaviour observed in container configuration and captures'], `<div class="scroll">${R.postureTable()}</div><div style="margin-top:10px">${R.plainList(D.legal.common)}</div>`)}
      ${card(['退出信号测试：开启 GPC 和点击拒绝之后', 'Opt-out signal tests: with GPC on and after a reject click'], ['6 个站点，与不做任何操作的对照比较', 'Six sites, against a control with no action'], `<p class="lead">${T(TS.optout.intro, true)}</p><div class="scroll">${R.testOptout()}</div>${R.rLegend()}${notes(TS.optout.notes)}`)}
      ${card(['头部广告主为什么没有像素', 'Why top spenders have no pixel'], ['原因均为假设，需要客户团队核实。点击站点查看扫描结果。', 'All reasons are hypotheses for account teams to verify. Click a site for its scan result.'], `<div class="scroll">${R.absentTable()}</div>`)}`;
  }

  function vDeep() {
    return `${card(['TikTok SDK 自己发送和采集了什么', 'What the TikTok SDK sends and collects by itself'], null, `<p class="lead">${T(DP.sdk.intro, true)}</p><div class="scroll">${R.sdkTable()}</div>`)}
      ${card(['同一次加载中各厂商收到了什么', 'What each vendor received in the same loads'], ['8 个有像素的站点', 'Eight sites with the pixel'], `<p class="lead">${T(DP.parity.intro, true)}</p><div class="scroll">${R.parityTable()}</div>${R.gLegend()}<div style="margin-top:10px">${R.plainList(DP.parity.notes)}</div>`)}
      ${card(['首个事件的时间：TikTok 与 Meta', 'Time to the first event: TikTok against Meta'], ['条件测试的 38 次整页加载', '38 full page loads in the condition tests'], R.plainList(TS.timing.items))}
      ${card(['产品对标：TikTok 与 Meta、Google', 'Product benchmarks: TikTok against Meta and Google'], null, `<p class="lead">${T(DP.bench.intro, true)}</p><div class="scroll">${R.benchTable()}</div><div style="margin-top:10px">${R.plainList(DP.bench.notes)}</div>`)}
      ${card(['合作伙伴模板审计', 'Partner template audit'], ['同一个合作伙伴给 TikTok 和给 Meta 的模板各有哪些设置', 'What the same partner\'s templates offer for TikTok and for Meta'], `<p class="lead">${T(DP.templates.intro, true)}</p><div class="scroll">${R.templatesTable()}</div><div style="margin-top:10px">${R.plainList(DP.templates.notes)}</div>`)}`;
  }
  function vPlan() {
    const Z = DP.sizing;
    return `${card(['三项请求', 'Three asks'], null, R.asks())}
      ${card(['可行性与可能的反对意见', 'Feasibility and likely objections'], ['每项请求怎么做、会遇到什么反对、什么情况下应当停止', 'How each ask can be done, the objections to expect, and when to stop'], R.feasibility())}
      ${card(['机会规模：按问题类型', 'Opportunity sizing by problem type'], ['情景算术，不是预测', 'Scenario arithmetic, not a forecast'], `<p class="lead">${T(Z.intro, true)}</p><div class="scroll">${R.sizingProblem()}</div><div style="margin-top:10px">${R.plainList(Z.assump)}</div>`)}
      ${card(['全市场情景：需要相信什么', 'Market-wide scenario: what you need to believe'], null, `<div class="scroll">${R.sizingGrid()}</div><p class="note" style="margin-top:8px">${T(Z.gnote, true)}</p>`)}
      ${card(['账户清单', 'Account list'], ['按建议的推进顺序', 'In suggested order'], `<div class="scroll">${R.sizingAccounts()}</div><div style="margin-top:10px">${R.plainList(Z.notes)}</div>`)}
      ${card(['十周试点计划', 'Ten-week pilot plan'], null, R.pilot())}`;
  }

  function vSites() {
    const btn = (c) => `<button data-case="${c.key}" aria-pressed="${S.caseKey === c.key}"><span>${esc(siteBy[c.key].name)}</span></button>`;
    const c = caseBy[S.caseKey], s = siteBy[c.key];
    const rel = D.recs.filter((r) => (r.evidence[1] + ' ' + r.actions.map((a) => a[1]).join(' ')).includes(s.name.replace(' US', '')));
    const grp = (l, f) => `<div class="grp">${T(l)}</div>${D.cases.filter(f).map(btn).join('')}`;
    return `<div class="sites"><nav class="sitenav card" aria-label="Sites">${grp(['深度分析', 'Deep dives'], (x) => x.deep)}${grp(['简要检查', 'Brief checks'], (x) => !x.deep && !x.absent)}${grp(['未见像素的头部广告主', 'Top spenders without a pixel'], (x) => x.absent)}</nav>
      <div class="stack">${R.caseCard(c)}<section class="card"><p class="note">${T(s.note, true)}</p></section>
      ${D.score[c.key] ? card(['评分', 'Scorecard'], null, `<div class="scroll">${R.scorecard([c.key])}</div>${R.scoreLegend()}`) : ''}
      ${D.funnel[c.key] ? card(['TikTok 与 Meta 逐步对照', 'TikTok versus Meta by step'], null, `<div class="scroll">${R.funnelMatrix([c.key])}</div>${R.funnelLegend()}`) : ''}
      ${rel.length ? card(['相关建议', 'Related recommendations'], null, `<div class="p1list">${rel.map((r) => `<button data-rec="${r.id}"><b>${r.id}</b><span>${T(r.t, true)}</span><span class="pill pri ${r.pri}">${r.pri}</span></button>`).join('')}</div>`) : ''}</div></div>`;
  }

  function vRecs() {
    const L = D.recs.filter((r) => (S.pri === 'all' || r.pri === S.pri) && (S.own === 'all' || r.owners.includes(S.own)));
    const X = D.impact.example;
    return `${card(['影响估算的方法', 'How the impact is estimated'], null, `<p class="lead">${T(D.impact.intro, true)}</p>${R.plainList(D.impact.method)}
      <div class="cols2" style="margin-top:14px"><div><h3 class="h">${T(['各项修复对单次转化成本的估计影响', 'Estimated effect of each fix on cost per conversion'])}</h3>${R.impactChart()}</div>
      <div><h3 class="h">${T(X.title)}</h3><p class="lead">${T(X.intro, true)}</p>${R.exampleChart()}<div style="margin-top:8px">${R.plainList(X.notes)}</div></div></div>
      <details class="more"><summary>${T(['估算所用的公开基准', 'Public benchmarks behind the estimates'])}</summary><div class="scroll">${R.anchorsTable()}</div></details>`)}
      ${card(['影响区间背后的公开证据与分级', 'Public evidence behind each impact range, graded'], ['A 最强，D 为本研究的假设', 'A is strongest; D is an assumption of this study'], `<p class="lead">${T(DP.evidence.intro, true)}</p><div class="scroll">${R.evidenceTable()}</div><div style="margin-top:10px">${R.plainList(DP.evidence.notes)}</div>`)}
      <section class="card"><h2>${T(['TikTok 需要优化什么', 'What TikTok should optimise'])}</h2><p class="sub">${T(D.prinote)}</p>
      <div class="controls">${fseg('pri', [['all', ['全部', 'All']], ['P1', ['P1', 'P1']], ['P2', ['P2', 'P2']], ['P3', ['P3', 'P3']]], S.pri)}
      ${fseg('own', [['all', ['全部负责方', 'All owners']]].concat(Object.keys(D.own).map((k) => [k, D.own[k]])), S.own)}<span class="count">${L.length} / ${D.recs.length}</span></div>
      <div class="recs">${L.map(R.recCard).join('') || `<p class="muted">${T(['没有符合条件的建议', 'No recommendation matches the filters'])}</p>`}</div></section>`;
  }

  function vMethod() {
    const mt = (k) => `<div class="scroll">${R.methodTable(k)}</div>`;
    return `<div class="cols2">${card(['研究问题', 'Research questions'], null, R.plainList(M.questions, true))}
      ${card(['方法思路', 'Approach'], null, R.plainList(M.approach))}</div>
      ${card(['工作步骤', 'Work steps'], ['每一步怎么做，产出在哪里', 'How each step was done and where the output is'], mt('worksteps'))}
      ${card(['采集批次', 'Collection batches'], ['时间、出口、浏览器设置、范围和数据位置', 'When, from where, browser settings, scope and data location'], mt('batches'))}
      ${card(['工具', 'Tools'], null, mt('tools'))}
      ${card(['判定规则', 'Decision rules'], ['每个判断按什么规则得出，依据哪些数据', 'The rule behind each judgement and the data it uses'], mt('rules'))}
      <div class="cols2">${card(['证据等级', 'Evidence levels'], null, R.evTable())}
      ${card(['测试环境', 'Test environment'], null, R.plainList(M.env))}</div>
      ${card(['复核方式', 'How the results were checked'], null, R.plainList(M.verification) + `<p style="margin-top:10px"><button class="lnk" data-tab="sources">${T(['查看数字复核索引、数据和脚本清单', 'Open the index of rechecked numbers, data and scripts'])} →</button></p>`)}
      ${card(['未完成的测试', 'Tests not run'], ['每项测试的状态：已完成、部分完成、未做', 'Status of each test: done, partly done, not done'], `<p class="lead">${T(DP.nexttests.intro, true)}</p><div class="scroll">${R.nextTable()}</div>${R.rLegend()}`)}
      ${card(['局限', 'Limitations'], null, R.plainList(D.limits))}`;
  }
  function vSources() {
    const mt = (k) => `<div class="scroll">${R.methodTable(k)}</div>`;
    return `${card(['数据清单', 'Data inventory'], ['路径相对于项目根目录 tiktok-ad-research/', 'Paths are relative to the project root tiktok-ad-research/'], mt('datasets') + notes(D.materials))}
      ${card(['脚本清单', 'Script inventory'], ['用途、输入和输出', 'Purpose, input and output'], mt('scripts'))}
      ${card(['数字复核索引', 'Index of rechecked numbers'], ['报告中的数字与从原始数据重算的结果', 'Numbers in the report against values recomputed from the raw data'], `<p class="lead">${T(DP.index.intro, true)}</p><div class="scroll">${R.indexTable()}</div>${notes(DP.index.notes)}`)}
      ${card(['数据来源', 'Data sources'], ['每个来源的用途、取得方式和局限', 'What each source is used for, how it was obtained, and its limits'], `<div class="scroll">${R.sourcesTable()}</div>`)}
      ${card(['流量背景', 'Traffic context'], ['Semrush 2026 年 11 月估算。红色为有 TikTok 像素的站点。', 'Semrush estimates, November 2026. Red marks sites with the TikTok pixel.'], `<div class="cols2"><div>${R.trafficChart()}</div><div>${R.plainList(D.trafficnote.concat(D.similarweb))}<h3 class="h" style="margin-top:14px">${T(['花费背景', 'Spend context'])}</h3>${R.plainList(D.spend)}</div></div>`)}
      <div class="cols2">${card(['观察到的 TikTok Pixel ID', 'TikTok pixel IDs observed'], null, `<div class="scroll">${R.pixelTable()}</div>`)}
      ${card(['假设验证状态', 'Hypothesis status'], ['5 个深度站点共 37 条假设，含本地调用层证据', '37 hypotheses across five deep-dive sites, including local call-level evidence'], R.hypTable())}</div>
      ${card(['公开资料索引', 'Public references'], ['官方文档、法规、执法公告、行业研究和媒体报道', 'Official documentation, legal texts, enforcement notices, industry studies and press'], R.refs())}`;
  }

  function render() {
    chrome();
    const V = { overview: vOverview, vendors: vVendors, quality: vQuality, model: vModel, legal: vLegal, sites: vSites, recs: vRecs, method: vMethod, deep: vDeep, plan: vPlan, sources: vSources };
    $('#view').innerHTML = V[S.tab]();
    if (S.tab === 'vendors') updVendors();
    if (S.tab === 'quality') updQuality();
  }
  function go(tab, anchor) {
    S.tab = tab; history.replaceState(null, '', '#' + tab); render();
    const el = anchor && document.getElementById(anchor);
    if (el) el.scrollIntoView({ block: 'start' }); else window.scrollTo(0, 0);
  }

  /* ---------- events ---------- */
  document.addEventListener('click', (e) => {
    const t = e.target.closest('[data-lang],[data-tab],[data-set],[data-rec],[data-case],td.s,td.f,[data-site]');
    if (!t) return;
    if (t.dataset.lang) { S.lang = t.dataset.lang; try { localStorage.setItem('ttstudy.lang', S.lang); } catch (err) { /* ignore */ } render(); }
    else if (t.dataset.tab) go(t.dataset.tab);
    else if (t.dataset.set) { S[t.dataset.set] = t.dataset.val; if (S.tab === 'vendors') { render(); } else render(); }
    else if (t.dataset.rec) { S.pri = 'all'; S.own = 'all'; go('recs', 'rec-' + t.dataset.rec); }
    else if (t.dataset.case) { S.caseKey = t.dataset.case; go('sites'); }
    else if (t.matches('td.s')) { S.cell = [t.dataset.site, t.dataset.dim]; if (S.tab === 'quality') updQuality(); else go('quality'); }
    else if (t.matches('td.f')) { S.fcell = [t.dataset.site, t.dataset.step]; if (S.tab === 'quality') updQuality(); else go('quality'); }
    else if (t.dataset.site) { S.site = t.dataset.site; if (S.tab !== 'vendors') { S.q = ''; S.cat = 'all'; S.tt = 'all'; S.full = false; go('vendors'); } else updVendors(); }
  });
  document.addEventListener('input', (e) => {
    if (e.target.id === 'q') { S.q = e.target.value; updVendors(); }
  });
  document.addEventListener('change', (e) => {
    if (e.target.id === 'cat') { S.cat = e.target.value; updVendors(); }
    if (e.target.id === 'sort') { S.sort = e.target.value; updVendors(); }
    if (e.target.id === 'full') { S.full = e.target.checked; updVendors(); }
  });
  const tip = $('#tip');
  document.addEventListener('mousemove', (e) => {
    const td = e.target.closest && e.target.closest('table.hm td.c');
    if (!td) { tip.style.display = 'none'; return; }
    const s = siteBy[td.parentNode.dataset.site], v = D.vendors.find((x) => x.key === td.dataset.v);
    tip.innerHTML = `<b>${esc(s.name)}</b> · ${esc(v.name)}<br>${T(D.cell[td.dataset.c])}`;
    tip.style.display = 'block';
    tip.style.left = Math.min(e.clientX + 14, window.innerWidth - 290) + 'px';
    tip.style.top = e.clientY + 16 + 'px';
  });

  shell(); render();
})();
