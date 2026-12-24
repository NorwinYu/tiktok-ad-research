/* Shared renderers for the dashboard and the print report. All functions return HTML strings. */
(function () {
  const D = window.DATA;
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const norm = (s) => String(s).replace(/\s*[，、]\s*/g, ', ').replace(/\s+/g, ' ').trim();
  function T(p, block) {
    if (p == null) return '';
    if (typeof p === 'string') return esc(p);
    if (p[0] === p[1]) return esc(p[0]);
    // Pairs that differ only in punctuation are shown once in bilingual mode.
    const same = norm(p[0]) === norm(p[1]) ? ' same' : '';
    if (block) return `<span class="zh b">${esc(p[0])}</span><span class="en b${same}">${esc(p[1])}</span>`;
    return `<span class="zh">${esc(p[0])}</span><span class="sep${same}"> / </span><span class="en${same}">${esc(p[1])}</span>`;
  }
  // Bilingual text inside SVG.
  const Ts = (p) => `<tspan class="zh">${esc(p[0])}</tspan><tspan class="sep"> / </tspan><tspan class="en">${esc(p[1])}</tspan>`;
  const ev = (arr) => (arr || []).map((k) => `<span class="ev ev-${k}">${T(D.ev[k])}</span>`).join('');
  const siteBy = Object.fromEntries(D.sites.map((s) => [s.key, s]));
  const caseBy = Object.fromEntries(D.cases.map((c) => [c.key, c]));
  const fmtVisits = (v) => (v == null ? '—' : v >= 1e9 ? (v / 1e9).toFixed(2) + 'B' : v >= 1e6 ? (v / 1e6).toFixed(1) + 'M' : Math.round(v / 1e3) + 'K');
  const pct = (v) => (v == null ? '—' : Math.round(v * 100) + '%');
  const ttPill = (s) => `<span class="pill tts-${s.tiktok}">${T(D.ttstatus[s.tiktok])}</span>`;

  function kpis() {
    return `<div class="kpis">${D.kpis.map((k) => `<div class="kpi${k.hot ? ' hot' : ''}"><div class="kv">${esc(k.v)}</div><div class="kl">${T(k.l, true)}</div><div class="ks">${T(k.s, true)}</div></div>`).join('')}</div>`;
  }

  function coverageChart(W) {
    W = W || 620;
    const rows = [...D.coverage].sort((a, b) => b.n - a.n);
    const rh = 24, left = W < 500 ? 118 : 132, right = W < 500 ? 82 : 88, bw = W - left - right, H = rows.length * rh + 6;
    let s = `<svg viewBox="0 0 ${W} ${H}" class="chart" role="img" aria-label="vendor coverage">`;
    rows.forEach((r, i) => {
      const y = i * rh + 3, hot = r.key === 'tiktok' ? ' hot' : '';
      s += `<text x="${left - 8}" y="${y + 15}" text-anchor="end" class="lab${hot}">${esc(r.name)}</text>`;
      s += `<rect x="${left}" y="${y + 4}" width="${bw}" height="${rh - 9}" rx="3" class="track"/>`;
      s += `<rect x="${left}" y="${y + 4}" width="${(bw * r.n) / r.total}" height="${rh - 9}" rx="3" class="bar${hot}"/>`;
      s += `<text x="${left + bw + 8}" y="${y + 15}" class="val">${r.n}/${r.total} · ${Math.round((100 * r.n) / r.total)}%</text>`;
    });
    return s + '</svg>';
  }

  function statusStrip(W) {
    W = W || 620;
    const order = ['present', 'inconsistent', 'thirdparty', 'absent', 'unknown'];
    const n = Object.fromEntries(order.map((k) => [k, D.sites.filter((s) => s.tiktok === k).length]));
    const H = 34, tot = D.sites.length;
    let x = 0, s = `<svg viewBox="0 0 ${W} ${H}" class="chart" role="img" aria-label="TikTok status">`;
    order.forEach((k) => {
      const w = (W * n[k]) / tot;
      s += `<rect x="${x}" y="2" width="${Math.max(w - 2, 0)}" height="${H - 4}" rx="4" class="seg-${k}"/>`;
      if (n[k]) s += `<text x="${x + w / 2 - 1}" y="${H / 2 + 4}" text-anchor="middle" class="segn${k === 'unknown' ? ' dark' : ''}">${n[k]}</text>`;
      x += w;
    });
    s += '</svg>';
    return s + `<div class="legend">${order.map((k) => `<span class="k"><i class="sw ${k}"></i>${T(D.ttstatus[k])} · ${n[k]}</span>`).join('')}</div>`;
  }

  function heatmap(list, o) {
    o = o || {};
    const V = D.vendors;
    let h = `<table class="hm"><thead><tr><th class="r">#</th><th class="l">${T(['站点', 'Site'])}</th>`;
    if (o.cat) h += `<th class="l">${T(['类别', 'Category'])}</th>`;
    V.forEach((v) => { h += `<th class="v${v.key === 'tiktok' ? ' hot' : ''}">${esc(v.short)}</th>`; });
    if (o.tms) h += `<th class="l">${T(['标签管理', 'Tag manager'])}</th>`;
    h += '</tr></thead><tbody>';
    list.forEach((s) => {
      h += `<tr data-site="${s.key}" class="${s.scan === 'blocked' ? 'blk' : ''}"><td class="r">${s.rank == null ? '' : s.rank}</td><td class="l nm">${esc(s.name)}</td>`;
      if (o.cat) h += `<td class="l cat">${T(s.cat)}</td>`;
      V.forEach((v) => {
        const c = s.vendors[v.key], k = c == null ? 'n' : c;
        h += `<td class="c c${k}${v.key === 'tiktok' ? ' hot' : ''}" data-v="${v.key}" data-c="${k}"><i></i></td>`;
      });
      if (o.tms) h += `<td class="l tms">${esc(s.tms)}</td>`;
      h += '</tr>';
    });
    return h + '</tbody></table>';
  }
  function hmLegend() {
    const items = [['c1 hot', '1'], ['c1', '1'], ['c0', '0'], ['c2', '2'], ['c3', '3'], ['cn', 'n']];
    const label = (cls, k) => (cls === 'c1 hot' ? T(['TikTok 观察到', 'TikTok observed']) : cls === 'c1' ? T(['其他厂商观察到', 'Other vendor observed']) : T(D.cell[k]));
    return `<div class="legend hmleg">${items.map(([cls, k]) => `<span class="k ${cls}"><i></i>${label(cls, k)}</span>`).join('')}<span class="k">#  ${T(['AdCurrent 美国 TikTok 广告主排名', 'AdCurrent US TikTok advertiser rank'])}</span></div>`;
  }

  function top25() {
    const G = { a: [], f: [], b: [], c: [], d: [], e: [] };
    D.sites.filter((s) => s.rank).sort((a, b) => a.rank - b.rank).forEach((s) => {
      const ads = D.vendors.filter((v) => v.key !== 'tiktok' && s.vendors[v.key] === 1).map((v) => v.key);
      const g = s.tiktok === 'present' ? 'a' : s.vendors.tiktok === 2 ? 'f' : s.scan === 'blocked' ? 'e' : ads.includes('meta') ? 'b' : ads.length ? 'c' : 'd';
      G[g].push(s);
    });
    const L = {
      a: ['有 TikTok 像素', 'TikTok pixel present'], f: ['仅第三方扫描见到 TikTok', 'TikTok in third-party scans only'], b: ['有 Meta 等多家，没有 TikTok', 'Meta and others, no TikTok'],
      c: ['只有 Google 或单一厂商', 'Google or a single vendor only'], d: ['首页没有第三方广告标签', 'No third-party ad tags on homepage'],
      e: ['扫描被拦，状态未知', 'Scan blocked, status unknown'],
    };
    return `<div class="t25">${Object.keys(G).map((g) => `<div class="g g${g}"><div class="gl"><small>${G[g].length}</small>${T(L[g], true)}</div><div class="chips">${G[g].map((s) => `<span class="chip" data-site="${s.key}"><b>#${s.rank}</b>${esc(s.name)}</span>`).join('')}</div></div>`).join('')}</div>`;
  }

  function scorecard(keys) {
    keys = keys || Object.keys(D.score);
    let h = `<table class="sc"><thead><tr><th class="l">${T(['站点', 'Site'])}</th>${D.dims.map((d) => `<th>${T(d.t, true)}</th>`).join('')}</tr></thead><tbody>`;
    keys.forEach((k) => {
      h += `<tr><td class="l">${esc(siteBy[k].name)}</td>${D.dims.map((d) => { const c = D.score[k][d.key]; return `<td class="s s-${c.st}" data-site="${k}" data-dim="${d.key}">${T(D.status[c.st], true)}</td>`; }).join('')}</tr>`;
    });
    return h + '</tbody></table>';
  }
  const scoreLegend = () => `<div class="legend">${Object.keys(D.status).map((k) => `<span class="k"><i class="sw s-${k}"></i>${T(D.status[k])}</span>`).join('')}</div>`;

  function funnelMatrix(keys, transpose) {
    keys = keys || Object.keys(D.funnel);
    const cell = (k, s) => {
      const c = D.funnel[k][s.key];
      const wb = (s) => esc(s).replace(/([a-z])([A-Z])/g, '$1<wbr>$2');
      const body = c.st === 'na' && c.tt === '—' ? '—' : `<div class="ln"><em>TT</em><span>${wb(c.tt)}</span></div><div class="ln"><em>M</em><span>${wb(c.meta)}</span></div>`;
      return `<td class="f f-${c.st}" data-site="${k}" data-step="${s.key}">${body}</td>`;
    };
    if (transpose) {
      let h = `<table class="fm tr"><thead><tr><th class="l">${T(['步骤', 'Step'])}</th>${keys.map((k) => `<th>${esc(siteBy[k].name)}</th>`).join('')}</tr></thead><tbody>`;
      D.steps.forEach((s) => { h += `<tr><td class="l">${T(s.t, true)}</td>${keys.map((k) => cell(k, s)).join('')}</tr>`; });
      return h + '</tbody></table>';
    }
    let h = `<table class="fm"><thead><tr><th class="l">${T(['站点', 'Site'])}</th>${D.steps.map((s) => `<th>${T(s.t, true)}</th>`).join('')}</tr></thead><tbody>`;
    keys.forEach((k) => { h += `<tr><td class="l">${esc(siteBy[k].name)}</td>${D.steps.map((s) => cell(k, s)).join('')}</tr>`; });
    return h + '</tbody></table>';
  }
  const funnelLegend = () => `<div class="legend">${Object.keys(D.fstatus).map((k) => `<span class="k"><i class="sw f-${k}"></i>${T(D.fstatus[k])}</span>`).join('')}<span class="k"><b>TT</b>&nbsp;TikTok</span><span class="k"><b>M</b>&nbsp;Meta</span></div>`;

  /* ---------- model, server-side, legal, impact ---------- */
  const lvl = (k) => `<span class="pill lv-${k}">${T(D.server.levels[k])}</span>`;
  const conf = (k) => `<span class="pill cf-${k}">${T(['可信度', 'Confidence'])}: ${T(D.conf[k])}</span>`;
  const serverBy = Object.fromEntries(D.server.rows.map((r) => [r.site, r]));
  const postureBy = Object.fromEntries(D.legal.posture.map((r) => [r.site, r]));
  const absentBy = {};
  D.legal.absent.forEach((g) => g.sites.forEach((k) => { absentBy[k] = g; }));

  function modelChain() {
    return `<ol class="chain">${D.model.chain.map((c, n) => `<li><div class="ch"><span class="cn">${n + 1}</span><h4>${T(c.t)}</h4></div><p class="cd">${T(c.d, true)}</p><p class="loss"><b>${T(['会在哪里丢', 'Where it breaks'])}</b>${T(c.loss, true)}</p></li>`).join('')}</ol>`;
  }
  function modelTable() {
    return `<table class="t x m"><thead><tr><th>${T(['信号', 'Signal'])}</th><th>${T(['投放系统用它做什么', 'What delivery uses it for'])}</th><th>${T(['观察到的问题', 'Defect observed'])}</th><th>${T(['站点', 'Sites'])}</th><th>${T(['后果', 'Consequence'])}</th></tr></thead><tbody>${D.model.rows.map((r) => `<tr><td><b>${T(r.signal, true)}</b></td><td>${T(r.use, true)}</td><td>${T(r.defect, true)}</td><td>${esc(r.sites)}</td><td>${T(r.effect, true)}<div>${ev(r.ev)}</div></td></tr>`).join('')}</tbody></table>`;
  }
  function serverTable() {
    return `<table class="t x sv"><thead><tr><th>${T(['站点与判断', 'Site and level'])}</th><th>${T(['服务端设施与旁证', 'Server-side setup and evidence'])}</th><th>${T(['对前面结论的影响', 'What it changes'])}</th><th>${T(['如何核实', 'How to verify'])}</th></tr></thead><tbody>${D.server.rows.map((r) => `<tr><td class="nw"><b>${esc(siteBy[r.site].name)}</b><div>${lvl(r.level)}</div></td><td><b>${T(r.infra, true)}</b><div class="sub2">${T(r.evidence, true)}</div><div>${ev(r.ev)}</div></td><td>${T(r.change, true)}</td><td>${T(r.check, true)}</td></tr>`).join('')}</tbody></table>`;
  }
  function serverChips() {
    return `<div class="chips">${D.server.rows.map((r) => `<span class="chip" data-tab="model"><b>${esc(siteBy[r.site].name)}</b>${lvl(r.level)}</span>`).join('')}</div>`;
  }
  const serverLegend = () => `<div class="legend">${Object.keys(D.server.levels).map((k) => `<span class="k">${lvl(k)}</span>`).join('')}</div>`;
  function regimeTable() {
    return `<table class="t x rg"><thead><tr><th>${T(['规则', 'Regime'])}</th><th>${T(['要点', 'Key points'])}</th><th>${T(['与像素和 Events API 的关系', 'Relevance to pixel and Events API'])}</th><th>${T(['对 TikTok 的含义', 'What it means for TikTok'])}</th></tr></thead><tbody>${D.legal.regimes.map((r) => `<tr><td><b>${T(r.name, true)}</b></td><td>${T(r.rule, true)}</td><td>${T(r.pixel, true)}</td><td>${T(r.tiktok, true)}</td></tr>`).join('')}</tbody></table>`;
  }
  function postureTable() {
    return `<table class="t x ps"><thead><tr><th>${T(['站点', 'Site'])}</th><th>${T(['像素何时加载', 'When the pixel loads'])}</th><th>${T(['退出信号的处理', 'Opt-out handling'])}</th><th>${T(['说明', 'Notes'])}</th></tr></thead><tbody>${D.legal.posture.map((r) => `<tr><td class="nw"><b>${esc(siteBy[r.site].name)}</b></td><td>${T(r.load, true)}</td><td>${T(r.optout, true)}</td><td>${T(r.note, true)}<div>${ev(r.ev)}</div></td></tr>`).join('')}</tbody></table>`;
  }
  function absentTable() {
    return `<table class="t x ab"><thead><tr><th>${T(['类型与站点', 'Group and sites'])}</th><th>${T(['观察到的', 'Observed'])}</th><th>${T(['可能的原因（假设）', 'Possible reasons (hypotheses)'])}</th><th>${T(['如何核实或应对', 'How to verify or respond'])}</th></tr></thead><tbody>${D.legal.absent.map((g) => `<tr><td><b>${T(g.group, true)}</b><div class="chips" style="margin-top:4px">${g.sites.map((k) => `<span class="chip" data-site="${k}">${siteBy[k].rank ? `<b>#${siteBy[k].rank}</b>` : ''}${esc(siteBy[k].name)}</span>`).join('')}</div></td><td>${T(g.seen, true)}</td><td>${T(g.hyp, true)}</td><td>${T(g.test, true)}</td></tr>`).join('')}</tbody></table>`;
  }
  const callout = (p) => `<div class="callout">${T(p, true)}</div>`;
  function anchorsTable() {
    return `<table class="t x an"><thead><tr><th>${T(['基准', 'Benchmark'])}</th><th>${T(['数值', 'Value'])}</th><th>${T(['来源', 'Source'])}</th></tr></thead><tbody>${D.impact.anchors.map((a) => `<tr><td>${T(a.m, true)}</td><td><b>${T(a.v, true)}</b></td><td>${T(a.src, true)}</td></tr>`).join('')}</tbody></table>`;
  }
  const mn = (v) => (v === 0 ? '0' : '−' + Math.abs(v) + '%');
  function impactChart() {
    const min = -20, pos = (v) => (100 * (v - min)) / -min;
    const rows = D.impact.chart.map((r) => {
      const val = esc(r.lo === r.hi ? mn(r.lo) : `${mn(r.hi)} ~ ${mn(r.lo)}`);
      return `<div class="ir"><div class="il">${T(r.label, true)}</div><div class="it"><i class="k-${r.kind}" style="left:${pos(r.lo)}%;width:${Math.max(pos(r.hi) - pos(r.lo), 0)}%"></i></div><div class="iv">${val}</div></div>`;
    }).join('');
    const axis = `<div class="ir ax"><div></div><div class="it">${[-20, -15, -10, -5, 0].map((v) => `<span style="left:${pos(v)}%">${mn(v)}</span>`).join('')}</div><div></div></div>`;
    const L = [['est', ['本报告的情景估算', 'Scenario estimate in this report']], ['ex', ['算例（假设的广告主）', 'Worked example (hypothetical advertiser)']], ['bench', ['平台公布的平均值', 'Platform-published average']]];
    return `<div class="ichart">${rows}${axis}</div><div class="legend">${L.map(([k, l]) => `<span class="k"><i class="sw k-${k}"></i>${T(l)}</span>`).join('')}</div>`;
  }
  function exampleChart() {
    const X = D.impact.example, max = 1500;
    return `<div class="xchart">${X.bars.map((b) => `<div class="xr"><div class="il">${T(b.label, true)}</div><div class="xt"><i class="x-${b.kind}" style="width:${(100 * b.v) / max}%"></i></div><div class="xv"><b>${b.v.toLocaleString('en-US')}</b>${b.note[0] ? `<span>${T(b.note, true)}</span>` : ''}</div></div>`).join('')}</div>`;
  }
  function refs() {
    return `<div class="refs">${D.refs.map((g) => `<section><h4>${T(g.cat)}</h4><ul>${g.items.map(([t, u]) => `<li>${esc(t)}<br><a href="${esc(u)}" target="_blank" rel="noopener noreferrer">${esc(u)}</a></li>`).join('')}</ul></section>`).join('')}</div>`;
  }

  /* ---------- generic tables, bars, asks, pilot ---------- */
  const DP = D.deep;
  const cellTxt = (c) => (typeof c === 'string' ? esc(c) : T(c, true));
  // mono: plain-string cells that hold a file path are set in monospace.
  const isPath = (c) => /(^|[\s,])(scripts|data|report|docs|deliverables)\//.test(c) || /^(→|us-)/.test(c);
  function gtable(cols, rows, cls, mono) {
    const txt = (c) => (mono && typeof c === 'string' && isPath(c) ? `<span class="mono">${esc(c)}</span>` : cellTxt(c));
    const td = (c, n) => (c && c.st ? `<td class="g g-${c.st}">${T(c.t, true)}</td>` : n === 0 ? `<td><b>${txt(c)}</b></td>` : `<td>${txt(c)}</td>`);
    return `<table class="t x gt ${cls || ''}"><thead><tr>${cols.map((c) => `<th>${T(c)}</th>`).join('')}</tr></thead><tbody>${rows.map((r) => `<tr>${r.map(td).join('')}</tr>`).join('')}</tbody></table>`;
  }
  function gbars(bars) {
    const max = Math.max(...bars.map((b) => b.v));
    return `<div class="xchart">${bars.map((b) => `<div class="xr"><div class="il">${T(b.label, true)}</div><div class="xt"><i class="${b.hot ? 'x-hot' : 'x-grey'}" style="width:${Math.max((100 * b.v) / max, 0.6)}%"></i></div><div class="xv"><b>${b.v.toLocaleString('en-US')}</b></div></div>`).join('')}</div>`;
  }
  const gLegend = () => `<div class="legend">${[['ok', ['有，或基本齐全', 'Present or near complete']], ['warn', ['部分', 'Partial']], ['bad', ['没有，或值无效', 'Missing or invalid']], ['na', ['未见或无数据', 'Not seen or no data']]].map(([k, l]) => `<span class="k"><i class="sw g-${k}"></i>${T(l)}</span>`).join('')}</div>`;
  const asks = () => `<div class="asks">${DP.asks.map((a, n) => `<div class="ask"><span class="an">${n + 1}</span><h4>${T(a.t, true)}</h4><p>${T(a.d, true)}</p><div class="ar">${T(['对应建议', 'Recommendations'])}: ${esc(a.recs)}</div></div>`).join('')}</div>`;
  const pilot = () => `<ol class="pilot">${DP.pilot.map((p) => `<li><h4>${T(p.t, true)}</h4><p>${T(p.d, true)}</p></li>`).join('')}</ol>`;
  const sdkTable = () => gtable(DP.sdk.cols, DP.sdk.rows, 'gsdk');
  const parityTable = () => gtable(DP.parity.cols, DP.parity.rows, 'gpar');
  const benchTable = () => gtable(DP.bench.cols, DP.bench.rows, 'gbn');
  const sampleTable = () => gtable(DP.sample.cols, DP.sample.rows, 'gsm');
  const landingTable = () => gtable(DP.landing.cols, DP.landing.rows, 'gld');
  const sizingProblem = () => gtable(DP.sizing.pcols, DP.sizing.prows, 'gsp');
  const sizingGrid = () => gtable(DP.sizing.gcols, DP.sizing.grows, 'gsg');
  const sizingAccounts = () => gtable(DP.sizing.acols, DP.sizing.arows, 'gsa');
  const items = (arr) => (arr.length ? `<ul>${arr.map((x) => `<li>${T(x.t, true)}${ev(x.ev)}</li>`).join('')}</ul>` : `<div class="none">${T(['本次没有记录到', 'None recorded in this study'])}</div>`);
  function caseCard(c) {
    const s = siteBy[c.key], x = c.x, sv = serverBy[c.key], ps = postureBy[c.key], ab = absentBy[c.key];
    const meta = [T(s.cat), s.rank ? `AdCurrent #${s.rank}` : T(['未进前 25', 'Not in top 25'])];
    if (s.visits) meta.push(`${T(['月访问', 'Visits'])} ${fmtVisits(s.visits)}`, `${T(['移动端', 'Mobile'])} ${pct(s.mobile)}`, `${T(['美国', 'US'])} ${pct(s.us_share)}`);
    const obs = c.absent
      ? `<div class="cols one"><section class="iss"><h4>${T(['观察到的', 'Observed'])}</h4>${items(c.issues)}</section></div>`
      : `<div class="cols"><section class="good"><h4>${T(['做得好的', 'What works'])}</h4>${items(c.good)}</section><section class="iss"><h4>${T(['问题', 'Issues'])}</h4>${items(c.issues)}</section></div>`;
    const svBlock = `<section><h4>${T(['服务端回传', 'Server-side reporting'])} ${lvl(sv ? sv.level : 'unknown')}</h4><p>${sv ? T(sv.change, true) : T(['浏览器端没有可用的旁证。', 'No usable indirect evidence from the browser.'], true)}</p></section>`;
    const lgBlock = ps
      ? `<section><h4>${T(['同意与退出', 'Consent and opt-out'])}</h4><p>${T(ps.load, true)}</p><p>${T(ps.optout, true)}</p><p>${T(ps.note, true)}</p></section>`
      : ab ? `<section><h4>${T(['没有像素的可能原因（假设）', 'Possible reasons for no pixel (hypotheses)'])}</h4><p>${T(ab.hyp, true)}</p></section>` : `<section><h4>${T(['同意与退出', 'Consent and opt-out'])}</h4><p>${T(['未观察到。', 'Not observed.'], true)}</p></section>`;
    return `<article class="case" id="case-${c.key}"><header><h3>${esc(s.name)}</h3>${ttPill(s)}${s.pixel ? `<span class="pix">${esc(s.pixel)}</span>` : ''}<span class="stack">${T(c.stack)}</span></header>
      <div class="meta">${meta.map((m) => `<span>${m}</span>`).join('')}</div>
      <p class="ctx">${T(x.context, true)}</p>${obs}
      <div class="cx">${svBlock}${lgBlock}
        <section class="full"><h4>${T(['影响判断', 'Impact assessment'])}</h4><p>${T(x.impact, true)}</p></section>
        <section class="full"><h4>${T(['建议动作（按顺序）', 'Actions in order'])}</h4><ol>${x.actions.map((a) => `<li>${T(a, true)}</li>`).join('')}</ol></section></div>
      <div class="unt"><b>${T(['未测', 'Not tested'])}:</b> ${T(c.untested, true)}</div></article>`;
  }
  function trafficChart() {
    const rows = D.sites.filter((s) => s.visits).sort((a, b) => b.visits - a.visits);
    const W = 640, rh = 21, top = 20, x0 = 112, bw = 236, x1 = x0 + bw + 62, mw = 150, H = top + rows.length * rh + 4;
    const lo = Math.log10(5e6), hi = Math.log10(2e9);
    let s = `<svg viewBox="0 0 ${W} ${H}" class="chart" role="img" aria-label="traffic">`;
    s += `<text x="${x0}" y="12" class="hd">${Ts(['月访问量（对数刻度）', 'Monthly visits (log scale)'])}</text><text x="${x1}" y="12" class="hd">${Ts(['移动端占比', 'Mobile share'])}</text>`;
    rows.forEach((r, i) => {
      const y = top + i * rh, w = (bw * (Math.log10(r.visits) - lo)) / (hi - lo);
      const cls = r.tiktok === 'present' ? ' hot' : r.tiktok === 'inconsistent' ? ' soft' : '';
      s += `<text x="${x0 - 8}" y="${y + 14}" text-anchor="end" class="lab${cls ? ' hot' : ''}">${esc(r.name)}</text>`;
      s += `<rect x="${x0}" y="${y + 4}" width="${bw}" height="${rh - 8}" rx="3" class="track"/><rect x="${x0}" y="${y + 4}" width="${Math.max(w, 2)}" height="${rh - 8}" rx="3" class="bar${cls}"/>`;
      s += `<text x="${x0 + bw + 6}" y="${y + 14}" class="val">${fmtVisits(r.visits)}</text>`;
      s += `<rect x="${x1}" y="${y + 4}" width="${mw}" height="${rh - 8}" rx="3" class="track"/><rect x="${x1}" y="${y + 4}" width="${mw * r.mobile}" height="${rh - 8}" rx="3" class="bar mob"/>`;
      s += `<text x="${x1 + mw + 6}" y="${y + 14}" class="val">${pct(r.mobile)}</text>`;
    });
    return s + '</svg>' + `<div class="legend"><span class="k"><i class="sw present"></i>${T(['有 TikTok 像素', 'TikTok pixel present'])}</span><span class="k"><i class="sw inconsistent"></i>${T(D.ttstatus.inconsistent)}</span><span class="k"><i class="sw" style="background:#64748b"></i>${T(['未见像素或未知', 'No pixel seen or unknown'])}</span></div>`;
  }

  function recCard(r) {
    const m = D.impact.recs[r.id];
    const row = (l, v) => `<p class="sm"><b>${T(l)}</b>${T(v, true)}</p>`;
    return `<article class="rec ${r.pri}" id="rec-${r.id}"><header><span class="rid">${r.id}</span><h3>${T(r.t, true)}</h3><span class="pill pri ${r.pri}">${r.pri} · ${T(D.pri[r.pri])}</span>${r.owners.map((o) => `<span class="pill own">${T(D.own[o])}</span>`).join('')}</header>
      <dl><dt>${T(['问题', 'Problem'], true)}</dt><dd>${T(r.problem, true)}</dd>
      <dt>${T(['证据', 'Evidence'], true)}</dt><dd>${T(r.evidence, true)}<div>${ev(r.ev)}</div></dd>
      <dt>${T(['建议', 'Action'], true)}</dt><dd><ul>${r.actions.map((a) => `<li>${T(a, true)}</li>`).join('')}</ul></dd>
      <dt>${T(['预计影响', 'Expected impact'], true)}</dt><dd><div class="imp"><p>${T(m.est, true)}</p>${row(['作用环节', 'Mechanism'], m.mech)}${row(['受影响范围', 'Exposure'], m.exposure)}${row(['验证方法', 'How to validate'], m.validate)}<div>${conf(m.conf)}</div></div></dd></dl></article>`;
  }
  const plainList = (arr, ordered) => `<${ordered ? 'ol class="steps"' : 'ul class="plain"'}>${arr.map((x) => `<li>${T(x, true)}</li>`).join('')}</${ordered ? 'ol' : 'ul'}>`;
  const evTable = () => `<table class="t"><thead><tr><th style="white-space:nowrap">${T(['证据等级', 'Evidence level'])}</th><th>${T(['含义', 'Meaning'])}</th></tr></thead><tbody>${Object.keys(D.ev).map((k) => `<tr><td style="white-space:nowrap">${ev([k])}</td><td>${T(D.evlong[k], true)}</td></tr>`).join('')}</tbody></table>`;
  function pixelTable() {
    const rows = D.sites.filter((s) => s.pixel);
    return `<table class="t"><thead><tr><th>${T(['站点', 'Site'])}</th><th>Pixel ID</th><th>${T(['标签管理', 'Tag manager'])}</th><th>${T(['状态', 'Status'])}</th></tr></thead><tbody>${rows.map((s) => `<tr><td>${esc(s.name)}</td><td class="mono">${esc(s.pixel)}</td><td>${esc(s.tms)}</td><td>${ttPill(s)}</td></tr>`).join('')}</tbody></table>`;
  }
  function hypTable() {
    const H = [['confirmed', ['已确认', 'Confirmed']], ['partial', ['部分确认', 'Partial']], ['refuted', ['被否定', 'Refuted']], ['untested', ['未测到', 'Not tested']]];
    const tot = (k) => D.hyp.reduce((a, r) => a + r[k], 0);
    return `<table class="t"><thead><tr><th>${T(['站点', 'Site'])}</th>${H.map(([, l]) => `<th class="num">${T(l)}</th>`).join('')}<th class="num">${T(['合计', 'Total'])}</th></tr></thead><tbody>${D.hyp.map((r) => `<tr><td>${esc(siteBy[r.site].name)}</td>${H.map(([k]) => `<td class="num">${r[k]}</td>`).join('')}<td class="num">${r.total}</td></tr>`).join('')}<tr><td><b>${T(['合计', 'Total'])}</b></td>${H.map(([k]) => `<td class="num"><b>${tot(k)}</b></td>`).join('')}<td class="num"><b>${tot('total')}</b></td></tr></tbody></table>`;
  }
  function findings() {
    return D.findings.map((f, i) => `<div class="finding"><div class="fn">${i + 1}</div><div><h3>${T(f.t, true)}</h3><p>${T(f.d, true)}</p><div class="fev">${ev(f.ev)}</div></div></div>`).join('');
  }

  const objectiveSummary = () => gtable(DP.objective.scols, DP.objective.srows, 'gos');
  const objectiveTable = () => gtable(DP.objective.cols, DP.objective.rows, 'gob');
  const templatesTable = () => gtable(DP.templates.cols, DP.templates.rows, 'gtp');
  const evidenceTable = () => gtable(DP.evidence.cols, DP.evidence.rows, 'gev');
  const indexTable = () => gtable(DP.index.cols, DP.index.rows, 'gix');
  const nextTable = () => gtable(DP.nexttests.cols, DP.nexttests.rows, 'gnx');
  const pxOf = (s) => (s.tiktok === 'present' ? 'seen' : s.vendors.tiktok === 2 ? 'scan' : s.scan === 'blocked' ? 'unk' : 'none');
  function objChart() {
    const PX = { seen: ['我们抓到像素', 'Pixel captured by us'], scan: ['仅第三方扫描见到', 'Third-party scans only'], none: ['没有像素', 'No pixel'], unk: ['未知（扫描被拦）', 'Unknown (scan blocked)'] };
    const order = Object.keys(PX);
    const rows = DP.objective.groups.map((g) => {
      const L = g.keys.map((k) => siteBy[k]).sort((a, b) => order.indexOf(pxOf(a)) - order.indexOf(pxOf(b)) || a.rank - b.rank);
      return `<div class="g og-${g.k}"><div class="gl"><small>${L.length}</small>${T(g.t, true)}<span class="ogn">${T(g.note, true)}</span></div><div class="chips">${L.map((s) => `<span class="chip px-${pxOf(s)}" data-site="${s.key}"><b>#${s.rank}</b>${esc(s.name)}</span>`).join('')}</div></div>`;
    });
    return `<div class="t25 og">${rows.join('')}</div><div class="legend">${order.map((k) => `<span class="k"><i class="sw px-${k}"></i>${T(PX[k])}</span>`).join('')}</div>`;
  }
  function feasibility() {
    return DP.feasibility.map((f) => `<article class="feas"><h4>${T(f.t, true)}</h4>
      <h5>${T(['怎么做', 'How it can be done'])}</h5><ul>${f.how.map((h) => `<li>${T(h, true)}</li>`).join('')}</ul>
      <h5>${T(['可能的反对意见与回应', 'Likely objections and responses'])}</h5><dl>${f.qa.map((x) => `<div class="qa"><dt>${T(x.q, true)}</dt><dd>${T(x.a, true)}</dd></div>`).join('')}</dl>
      <div class="fs"><b>${T(['什么情况下应当停止或调整', 'When to stop or change course'])}</b>${T(f.stop, true)}</div></article>`).join('');
  }

  const TS = DP.tests;
  const testClickid = () => gtable(TS.clickid.cols, TS.clickid.rows, 'gra');
  const testOptout = () => gtable(TS.optout.cols, TS.optout.rows, 'grb');
  const testSamepage = () => gtable(TS.samepage.cols, TS.samepage.rows, 'grc');
  const rLegend = () => `<div class="legend">${[['ok', ['符合预期，或已完成', 'As expected, or done']], ['warn', ['部分，或需要注意', 'Partial, or needs attention']], ['bad', ['问题', 'Problem']], ['na', ['未测或未做', 'Not tested or not done']]].map(([k, l]) => `<span class="k"><i class="sw g-${k}"></i>${T(l)}</span>`).join('')}</div>`;
  const MCLS = { worksteps: 'gws', batches: 'gbt', tools: 'gtl', rules: 'grl', scripts: 'gsc', datasets: 'gds' };
  const methodTable = (k) => gtable(D.method[k].cols, D.method[k].rows, 'gm ' + MCLS[k], true);
  const sourcesTable = () => gtable(D.datasources.cols, D.datasources.rows, 'gm gsr');

  window.R = { testClickid, testOptout, testSamepage, methodTable, sourcesTable, rLegend, D, esc, T, Ts, ev, siteBy, caseBy, fmtVisits, pct, ttPill, kpis, coverageChart, statusStrip, heatmap, hmLegend, top25, scorecard, scoreLegend, funnelMatrix, funnelLegend, caseCard, trafficChart, recCard, plainList, evTable, pixelTable, hypTable, findings, lvl, conf, modelChain, modelTable, serverTable, serverChips, serverLegend, regimeTable, postureTable, absentTable, callout, anchorsTable, impactChart, exampleChart, refs, gtable, gbars, gLegend, asks, pilot, sdkTable, parityTable, benchTable, sampleTable, landingTable, sizingProblem, sizingGrid, sizingAccounts, objectiveSummary, objectiveTable, templatesTable, evidenceTable, indexTable, nextTable, objChart, feasibility };
})();
