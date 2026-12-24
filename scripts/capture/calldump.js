(() => {
  const safe = (x) => { try { return JSON.parse(JSON.stringify(x, (k, v) => typeof v === 'function' ? '[fn]' : (typeof Node !== 'undefined' && v instanceof Node ? '[node]' : v))); } catch (e) { return String(x); } };
  const q = (arr) => { if (!arr || typeof arr.length !== 'number') return null; return Array.from(arr).slice(0, 150).map(it => safe(it && typeof it === 'object' && typeof it.length === 'number' ? Array.from(it) : [it])); };
  const ck = Object.fromEntries(document.cookie.split('; ').filter(Boolean).map(c => { const i = c.indexOf('='); return [c.slice(0, i), c.slice(i + 1)]; }));
  const pick = ['_ttp', 'ttclid', '_tt_enable_cookie', '_fbp', '_fbc', '_scid', '_rdt_uuid', '_pin_unauth', '_gcl_au', '_gcl_aw', '_uetsid'];
  const t = window.ttq, queues = {};
  if (t) { queues.ttq = q(t); if (t._i) for (const k in t._i) queues['ttq:' + k] = q(t._i[k]); }
  const add = (n, a) => { const v = q(a); if (v && v.length) queues[n] = v; };
  add('fbq', window.fbq && window.fbq.queue); add('pintrk', window.pintrk && window.pintrk.queue); add('snaptr', window.snaptr && window.snaptr.queue);
  add('rdt', window.rdt && window.rdt.callQueue); add('twq', window.twq && window.twq.queue); if (Array.isArray(window.uetq)) add('uetq', window.uetq);
  const dl = Array.isArray(window.dataLayer) ? window.dataLayer : [];
  return JSON.stringify({
    title: document.title.slice(0, 90), url: location.href.slice(0, 300), ts: new Date().toISOString(), ageSec: Math.round(performance.now() / 1000),
    adCookies: Object.fromEntries(pick.filter(k => k in ck).map(k => [k, ck[k].slice(0, 80)])),
    ttq: { type: typeof t, isArray: Array.isArray(t), pixelIds: t && t._i ? Object.keys(t._i) : null, partner: t && t._partner || null },
    globals: { fbq: typeof window.fbq, pintrk: typeof window.pintrk, snaptr: typeof window.snaptr, rdt: typeof window.rdt, twq: typeof window.twq, uetq: Array.isArray(window.uetq) ? 'array' : typeof window.uetq, satellite: typeof window._satellite, utag: typeof window.utag },
    tealiumEvent: window.utag && window.utag.data ? window.utag.data.tealium_event || null : null,
    dataLayerEvents: dl.map(e => e && (e.event || (e[0] === 'event' ? 'gtag:' + e[1] : null))).filter(Boolean).slice(-60),
    queues
  });
})()
