(function () {
  const { D, T, esc } = R;
  let n = 0;
  const titles = [];
  const sec = (t, body, brk) => titles.push(t) && `<section class="sec${brk ? ' brk' : ''}" id="s${n + 1}"><h2><span class="n">${++n}</span><span>${T(t)}</span></h2>${body}</section>`;
  const h3 = (t) => `<h3 class="h">${T(t)}</h3>`;
  const lead = (p) => `<p class="lead">${T(p, true)}</p>`;
  let fn = 0;
  const fig = (cap, body, cls) => `<div class="fig${cls ? ' ' + cls : ''}"><div class="cap">${T(['图', 'Figure'])} ${++fn} · ${T(cap)}</div>${body}</div>`;
  let tn = 0;
  const tbl = (cap, body) => `<div class="tbl"><div class="cap">${T(['表', 'Table'])} ${++tn} · ${T(cap)}</div>${body}</div>`;
  const notes = (a) => `<div class="tight" style="margin-top:2mm">${R.plainList(a)}</div>`;
  const recRows = D.recs.map((r) => `<tr><td><b>${r.id}</b></td><td>${T(r.t, true)}</td><td><span class="pill pri ${r.pri}">${r.pri}</span></td><td>${r.owners.map((o) => T(D.own[o])).join('<br>')}</td><td>${R.conf(D.impact.recs[r.id].conf)}</td></tr>`).join('');

  const fnotes = Object.keys(D.funnel).flatMap((k) => D.steps.filter((s) => D.funnel[k][s.key].note).map((s) => `<li><b>${esc(R.siteBy[k].name)} · ${T(s.t)}</b>　${T(D.funnel[k][s.key].note)}${R.ev(D.funnel[k][s.key].ev)}</li>`)).join('');
  const cases = (f) => D.cases.filter(f).map(R.caseCard).join('');
  const X = D.impact.example;
  const DP = D.deep, M = D.method, TS = DP.tests;

  const mkCover = () => `<section class="cover"><div class="band"></div><div class="tag">${T(D.audience)}</div>
    <h1><span class="zh b">${esc(D.title[0])}</span><span class="en b">${esc(D.title[1])}</span></h1>
    <div class="sub">${T(D.subtitle, true)}</div><div class="meta">${T(D.period, true)}</div>
    <div class="bl">${T(D.bottomline, true)}</div>
    ${R.kpis()}</section>`;
  const APX = [['A', ['数据清单', 'Data inventory']], ['B', ['脚本清单', 'Script inventory']], ['C', ['数字复核索引', 'Index of rechecked numbers']],
    ['D', ['观察到的 TikTok Pixel ID', 'TikTok pixel IDs observed']], ['E', ['假设验证状态', 'Hypothesis status']], ['F', ['数据来源', 'Data sources']], ['G', ['公开资料索引', 'Public references']]];
  const ah = (L, extra) => { const t = APX.find((a) => a[0] === L)[1]; return `<h3 class="h" id="ap${L}">${T([`${L}. ${t[0]}${extra ? extra[0] : ''}`, `${L}. ${t[1]}${extra ? extra[1] : ''}`])}</h3>`; };
  const pg = (id) => (D.tocpages && D.tocpages[id]) || '';
  const tocRow = (id, no, t, sub) => `<li${sub ? ' class="sub"' : ''}><a href="#${id}"><span class="tn">${no}</span><span class="tt">${T(t)}</span><span class="dots"></span><span class="tp">${pg(id)}</span></a></li>`;
  const cn = (zh) => { const i = titles.findIndex((t) => t[0] === zh) + 1; if (!i) throw new Error('chapter not found: ' + zh); return i; };
  const mkToc = () => {
    const ch = (a, b) => (b ? [`第 ${cn(a)} 至 ${cn(b)} 章`, `Chapters ${cn(a)} to ${cn(b)}`] : [`第 ${cn(a)} 章`, `Chapter ${cn(a)}`]);
    const guide = [
      [['结论、三项请求、建议一览', 'Conclusions, the three asks, recommendations at a glance'], ch('摘要')],
      [['怎么查的：步骤、采集批次、工具、判定规则、复核方式', 'How it was checked: steps, collection batches, tools, decision rules, verification'], ch('研究问题、范围与方法')],
      [['广告供应商在各站点的分布', 'Ad-vendor distribution across the sites'], ch('广告供应商分布', '大样本与首页以外的校验')],
      [['TikTok 埋点的问题和各项测试的结果', 'TikTok tag defects and the results of each test'], ch('TikTok 埋点质量', '合规与退出信号')],
      [['每个站点的具体情况', 'Site-by-site detail'], ch('站点案例')],
      [['建议、影响估算、机会规模和试点', 'Recommendations, impact estimates, sizing and pilot'], ch('优化建议与影响估算', '机会规模与试点计划')],
      [['没有做的测试和局限', 'Tests not run, and limitations'], ch('未完成的测试与局限')],
      [['数据和脚本放在哪里', 'Where the data and scripts are'], ['附录 A、B', 'Appendix A and B']],
      [['报告里的数字怎么重算', 'How to recompute the numbers in the report'], ['附录 C', 'Appendix C']],
      [['引用的数据来源和公开资料', 'Data sources and public references cited'], ['附录 F、G', 'Appendix F and G']],
    ];
    return `<section class="tocpage"><h2>${T(['目录', 'Contents'])}</h2><ol class="toc">${titles.map((t, i) => tocRow('s' + (i + 1), i + 1, t)).join('')}${APX.map((a) => tocRow('ap' + a[0], a[0], a[1], true)).join('')}</ol>
      <h3>${T(['阅读指引', 'Where to find what'])}</h3><div class="guides">${[guide.slice(0, 5), guide.slice(5)].map((part) => `<table class="t guide"><thead><tr><th>${T(['想了解的内容', 'Looking for'])}</th><th>${T(['位置', 'Where'])}</th></tr></thead><tbody>${part.map((g) => `<tr><td>${T(g[0], true)}</td><td>${T(g[1], true)}</td></tr>`).join('')}</tbody></table>`).join('')}</div></section>`;
  };

  const body = ''
    + sec(['摘要', 'Executive summary'], `<div class="scopebox">${T(D.scope, true)}</div><div class="findings">${R.findings()}</div>
        <div class="keep">${h3(['三项请求', 'Three asks'])}${R.asks()}</div><div class="keep">${h3(['建议一览', 'Recommendations at a glance'])}
        <table class="t glance"><thead><tr><th>#</th><th>${T(['建议', 'Recommendation'])}</th><th>${T(['优先级', 'Priority'])}</th><th>${T(['负责方', 'Owner'])}</th><th>${T(['影响估算', 'Impact estimate'])}</th></tr></thead><tbody>${recRows}</tbody></table></div>
        <p class="note small" style="margin-top:2mm">${T(D.prinote, true)}</p>`)
    + sec(['研究问题、范围与方法', 'Research questions, scope and method'], `<div class="tight">`
        + h3(['研究问题', 'Research questions']) + R.plainList(M.questions, true)
        + h3(['方法思路', 'Approach']) + R.plainList(M.approach)
        + `</div>` + tbl(['工作步骤、做法和产出', 'Work steps, how each was done, and the output'], R.methodTable('worksteps'))
        + tbl(['采集批次', 'Collection batches'], R.methodTable('batches'))
        + tbl(['工具', 'Tools'], R.methodTable('tools'))
        + tbl(['判定规则', 'Decision rules'], R.methodTable('rules'))
        + `<div class="tight">` + h3(['证据等级', 'Evidence levels']) + R.evTable()
        + h3(['测试环境', 'Test environment']) + R.plainList(M.env)
        + h3(['复核方式', 'How the results were checked']) + R.plainList(M.verification) + `</div>`
        + `<p class="note small" style="margin-top:2mm">${T(['脚本和数据的完整清单见附录；没有做的测试和局限见“未完成的测试与局限”一章。', 'The full list of scripts and data is in the appendix; tests not run and limitations are in the chapter on tests not run and limitations.'], true)}</p>`, true)
    + sec(['广告供应商分布', 'Ad-vendor distribution'],
        fig(['广告厂商覆盖率：24 个完整扫描的站点中加载该厂商标签的站点数', 'Ad-vendor coverage: sites loading each vendor\'s tag, out of 24 completely scanned sites'], `<div class="narrow">${R.coverageChart(560)}</div>`)
        + fig(['全部 32 个站点的 TikTok 像素状态', 'TikTok pixel status across all 32 sites'], R.statusStrip())
        + fig(['头部 25 广告主中 22 个站点的像素状态（按站点上的标签分组；按投放目标的分组见下一章）', 'Pixel status of 22 sites from the top-25 advertisers (grouped by tags on the site; the next chapter groups by campaign objective)'], R.top25()) + `<div class="tight">${R.plainList(D.vendornotes.slice(4))}</div>`
        + `<div style="break-before:page"></div>` + fig(['站点与广告厂商矩阵（按 AdCurrent 排名排序，未进前 25 的排在后面）', 'Site by ad-vendor matrix (sorted by AdCurrent rank; sites outside the top 25 last)'], `<div class="hmc">${R.heatmap(D.sites, { cat: false, tms: false })}</div>` + R.hmLegend())
        + h3(['解读', 'Reading']) + `<div class="tight">${R.plainList(D.vendornotes.slice(0, 4))}</div>`, true)
    + sec(['头部广告主按投放目标分组', 'Top spenders grouped by campaign objective'], lead(DP.objective.intro)
        + fig(['22 个头部广告主按可能的主要投放目标分组，颜色表示像素状态', 'The 22 top spenders grouped by likely main campaign objective; colour shows pixel status'], R.objChart())
        + `<div class="keep">${tbl(['各组的像素状态汇总', 'Pixel status by group'], R.objectiveSummary())}</div>`
        + notes(DP.objective.notes)
        + tbl(['逐个广告主的分组依据和像素状态', 'Basis for the group and pixel status, advertiser by advertiser'], R.gLegend() + R.objectiveTable()), true)
    + sec(['大样本与首页以外的校验', 'Large-sample and beyond-homepage checks'], h3(['公开大样本数据', 'Public large-sample data']) + lead(DP.sample.intro)
        + fig(DP.sample.barcap, R.gbars(DP.sample.bars))
        + tbl(['各来源中 TikTok、Meta、Google 的覆盖率', 'TikTok, Meta and Google coverage by source'], R.sampleTable())
        + notes(DP.sample.notes)
        + h3(['首页以外的页面', 'Pages beyond the homepage']) + lead(DP.landing.intro)
        + tbl(['各品牌过去 365 天的公开扫描中请求 TikTok 的次数', 'Public scans requesting TikTok in the last 365 days, by brand'], R.landingTable() + R.gLegend())
        + notes(DP.landing.notes), true)
    + sec(['TikTok 埋点质量', 'TikTok tag quality'],
        fig(['TikTok 实施评分表（8 个有像素并做过测试的站点）', 'TikTok implementation scorecard (eight tested sites with the pixel)'], R.scorecard() + R.scoreLegend())
        + `<p class="note small">${T(D.scorenote, true)}</p>`
        + h3(['值得推广的做法', 'Practices worth spreading']) + R.plainList(D.good)
        + fig(['逐步对照：同一页面上 TikTok（TT）与 Meta（M）各自收到的事件', 'Step by step: events TikTok (TT) and Meta (M) each received on the same page'], R.funnelMatrix(null, true) + R.funnelLegend())
        + h3(['单元格备注', 'Cell notes']) + `<ul class="fnotes">${fnotes}</ul>`
        + h3(['点击 id 在移动端浏览器标识下是否保持', 'Whether the click id persists under a mobile user agent']) + lead(TS.clickid.intro)
        + tbl(['8 个站点落地页和下一页上带测试点击 id 的事件', 'Events carrying the test click id on the landing page and the next page, eight sites'], R.testClickid() + R.rLegend())
        + notes(TS.clickid.notes)
        + h3(['同一页面上 TikTok 与 Meta 收到的站点事件', 'Site events TikTok and Meta received on the same page']) + lead(TS.samepage.intro)
        + tbl(['第二个页面上的站点事件对照和重复次数', 'Site events on the second page, with the number of repeats'], R.testSamepage() + R.rLegend())
        + notes(TS.samepage.notes), true)
    + sec(['SDK 自身行为与同页对照', 'What the SDK sends by itself, and same-page comparison'], lead(DP.sdk.intro)
        + tbl(['TikTok SDK 自动发送和采集的内容', 'What the TikTok SDK sends and collects by itself'], R.sdkTable())
        + h3(['同一次加载中各厂商收到了什么', 'What each vendor received in the same loads']) + lead(DP.parity.intro)
        + tbl(['去重 id、隐私信号、用户标识的同页对照（8 个有像素的站点）', 'Same-page comparison of dedup id, privacy signal and identifier (eight sites with the pixel)'], R.parityTable() + R.gLegend())
        + notes(DP.parity.notes)
        + h3(['首个事件的时间：TikTok 与 Meta', 'Time to the first event: TikTok against Meta']) + `<div class="tight">${R.plainList(TS.timing.items)}</div>`, true)
    + sec(['信号如何进入投放模型', 'How signals enter the delivery model'], lead(D.model.intro)
        + fig(['从网站事件到出价的五个环节', 'Five stages from a website event to a bid'], R.modelChain(), 'flow')
        + tbl(['每类信号的用途、观察到的问题和后果', 'Use, observed defect and consequence for each signal'], R.modelTable())
        + `<div class="tight" style="margin-top:3mm">${R.plainList(D.model.notes)}</div>`, true)
    + sec(['服务端回传评估', 'Server-side reporting assessment'], lead(D.server.intro) + R.serverLegend()
        + tbl(['各站点通过 Events API 回传的可能性', 'Likelihood that each site reports through the Events API'], R.serverTable())
        + `<div class="tight" style="margin-top:3mm">${R.plainList(D.server.notes)}</div>`, true)
    + sec(['合规与退出信号', 'Compliance and opt-out signals'], R.callout(D.legal.disclaimer)
        + tbl(['适用的规则与执法', 'Rules and enforcement that apply'], R.regimeTable())
        + tbl(['各站点的同意与退出处理', 'Consent and opt-out handling by site'], R.postureTable())
        + `<div class="tight" style="margin-top:3mm">${R.plainList(D.legal.common)}</div>`
        + h3(['退出信号测试：开启 GPC 和点击拒绝之后', 'Opt-out signal tests: with GPC on and after a reject click']) + lead(TS.optout.intro)
        + tbl(['6 个站点在对照、开启 GPC、点击拒绝三种条件下的行为', 'Behaviour of six sites in the control, with GPC on and after a reject click'], R.testOptout() + R.rLegend())
        + notes(TS.optout.notes)
        + tbl(['头部广告主没有像素的可能原因（均为假设）', 'Possible reasons top spenders have no pixel (all hypotheses)'], R.absentTable()), true)
    + sec(['站点案例', 'Site cases'], h3(['深度分析', 'Deep dives']) + cases((c) => c.deep)
        + h3(['简要检查', 'Brief checks']) + cases((c) => !c.deep && !c.absent)
        + h3(['未见像素的头部广告主', 'Top spenders without a pixel']) + cases((c) => c.absent), true)
    + sec(['流量与花费背景', 'Traffic and spend context'], fig(['月访问量与移动端占比（Semrush，2026 年 11 月）', 'Monthly visits and mobile share (Semrush, November 2026)'], `<div class="narrow">${R.trafficChart()}</div>`) + `<div class="tight">${R.plainList(D.trafficnote.concat(D.similarweb))}${h3(['花费背景', 'Spend context'])}${R.plainList(D.spend)}</div>`, true)
    + sec(['产品对标', 'Product benchmarks'], lead(DP.bench.intro)
        + tbl(['TikTok 与 Meta、Google 的信号产品对照', 'Signal products: TikTok against Meta and Google'], R.benchTable())
        + notes(DP.bench.notes)
        + h3(['合作伙伴模板审计：同一个合作伙伴给 TikTok 和 Meta 的模板', 'Partner template audit: the same partner\'s templates for TikTok and for Meta']) + lead(DP.templates.intro)
        + tbl(['五条集成路径上 TikTok 与 Meta 模板的设置项对照', 'Settings in the TikTok and Meta templates on five integration paths'], R.templatesTable())
        + notes(DP.templates.notes), true)
    + sec(['优化建议与影响估算', 'Recommendations and impact estimates'], lead(D.prinote)
        + h3(['影响估算的方法', 'How the impact is estimated']) + lead(D.impact.intro) + `<div class="tight">${R.plainList(D.impact.method)}</div>`
        + fig(['各项修复对单次转化成本的估计影响', 'Estimated effect of each fix on cost per conversion'], R.impactChart())
        + fig(X.title, `<p class="note small" style="margin-bottom:2mm">${T(X.intro, true)}</p>` + R.exampleChart() + notes(X.notes))
        + tbl(['估算所用的公开基准', 'Public benchmarks behind the estimates'], R.anchorsTable())
        + h3(['每个影响区间背后的公开证据与分级', 'Public evidence behind each impact range, graded']) + lead(DP.evidence.intro)
        + tbl(['影响区间的证据分级（A 最强，D 为本研究的假设）', 'Evidence grades for the impact ranges (A strongest, D an assumption of this study)'], R.evidenceTable())
        + notes(DP.evidence.notes)
        + h3(['建议详情', 'Recommendations in detail']) + D.recs.map(R.recCard).join(''), true)
    + sec(['机会规模与试点计划', 'Opportunity sizing and pilot plan'], lead(DP.sizing.intro)
        + tbl(['按问题类型的量级', 'Magnitude by problem type'], R.sizingProblem())
        + notes(DP.sizing.assump)
        + tbl(['全市场情景：需要相信什么', 'Market-wide scenario: what you need to believe'], R.sizingGrid())
        + `<p class="note small">${T(DP.sizing.gnote, true)}</p>`
        + tbl(['账户清单（按建议的推进顺序）', 'Account list in suggested order'], R.sizingAccounts())
        + notes(DP.sizing.notes)
        + `<div class="keep">${h3(['三项请求', 'Three asks'])}${R.asks()}</div><div class="keep">${h3(['十周试点计划', 'Ten-week pilot plan'])}${R.pilot()}</div>`
        + h3(['三项请求的可行性与可能的反对意见', 'Feasibility of the three asks and likely objections']) + R.feasibility())
    + sec(['未完成的测试与局限', 'Tests not run, and limitations'], lead(DP.nexttests.intro)
        + tbl(['每项测试的状态：已完成、部分完成、未做', 'Status of each test: done, partly done, not done'], R.nextTable() + R.rLegend())
        + h3(['局限', 'Limitations']) + `<div class="tight">${R.plainList(D.limits)}</div>`, true)
    + sec(['附录', 'Appendix'], ah('A') + lead(['路径相对于项目根目录 tiktok-ad-research/。文件命名和批次代码见 docs/DATA.md。', 'Paths are relative to the project root tiktok-ad-research/. File naming and batch codes are explained in docs/DATA.md.'])
        + tbl(['数据文件夹、内容和规模', 'Data folders, content and size'], R.methodTable('datasets'))
        + ah('B')
        + tbl(['脚本、用途、输入和输出', 'Scripts, purpose, input and output'], R.methodTable('scripts'))
        + ah('C') + lead(DP.index.intro)
        + tbl(['报告中的数字与原始数据的重算结果', 'Numbers in the report against values recomputed from the raw data'], R.indexTable())
        + notes(DP.index.notes)
        + ah('D') + R.pixelTable()
        + ah('E', ['（5 个深度站点共 37 条，含本地调用层证据）', ' (37 across five deep-dive sites, including local call-level evidence)']) + R.hypTable()
        + ah('F')
        + tbl(['每个来源的用途、取得方式和局限', 'What each source is used for, how it was obtained, and its limits'], R.sourcesTable())
        + h3(['项目内的材料', 'Materials in the project folder']) + `<div class="tight">${R.plainList(D.materials)}</div>`
        + ah('G') + R.refs(), true);
  document.getElementById('report').innerHTML = mkCover() + mkToc() + body;
})();
