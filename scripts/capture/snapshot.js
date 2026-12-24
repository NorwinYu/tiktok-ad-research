(() => {
  const ck = Object.fromEntries(document.cookie.split('; ').filter(Boolean).map(c => { const i = c.indexOf('='); return [c.slice(0, i), c.slice(i + 1)]; }));
  const pick = ['_ttp', 'ttclid', '_tt_enable_cookie', '_fbp', '_fbc', '_scid', '_rdt_uuid', '_pin_unauth', '_gcl_au', '_gcl_aw', '_uetsid', '_uetmsclkid', 'ScCid', 'rdt_cid', 'twclid'];
  const t = window.ttq;
  const out = { title: document.title.slice(0, 90), url: location.href.slice(0, 300), ts: new Date().toISOString(), ua: navigator.userAgent.slice(0, 160), vw: window.innerWidth };
  out.adCookies = Object.fromEntries(pick.filter(k => k in ck).map(k => [k, ck[k].slice(0, 80)]));
  out.cookieNames = Object.keys(ck);
  out.ttq = { type: typeof t, pixelIds: t && t._i ? Object.keys(t._i) : null, partner: t && t._partner || null };
  if (t && t._i) out.ttq.stubQueue = Object.fromEntries(Object.entries(t._i).map(([k, v]) => [k, Array.isArray(v) ? Array.from(v).slice(0, 40) : typeof v]));
  out.tiktokResources = performance.getEntriesByType('resource').filter(r => { try { return /tiktok/i.test(new URL(r.name).hostname); } catch (e) { return false; } }).map(r => ({ url: r.name.slice(0, 140), status: r.responseStatus, bytes: r.transferSize, ms: Math.round(r.duration) })).slice(0, 25);
  out.tiktokSdkLoaded = out.tiktokResources.some(r => /pixel\/(events|static|sdk)/.test(r.url) && (r.status === 200 || r.bytes > 0));
  const dl = Array.isArray(window.dataLayer) ? window.dataLayer : [];
  out.dataLayerEvents = dl.map(e => e && (e.event || (e[0] === 'event' ? 'gtag:' + e[1] : null))).filter(Boolean).slice(-80);
  out.globals = { fbq: typeof window.fbq, pintrk: typeof window.pintrk, snaptr: typeof window.snaptr, rdt: typeof window.rdt, twq: typeof window.twq, uetq: typeof window.uetq, utag: typeof window.utag, satellite: typeof window._satellite, shopify: typeof window.Shopify, gtm: window.google_tag_manager ? Object.keys(window.google_tag_manager).filter(k => /^(GTM|G|AW|DC)-/.test(k)) : null, gpc: navigator.globalPrivacyControl === true };
  out.tealiumEvent = window.utag && window.utag.data ? window.utag.data.tealium_event || null : null;
  let stored = []; try { stored = JSON.parse(sessionStorage.getItem('__adcap') || '[]'); } catch (e) {}
  out.hookInstalled = !!window.__adcap;
  out.hookCaptures = ((window.__adcap && window.__adcap.length ? window.__adcap : stored) || []).slice(-120);
  out.productLinks = [...new Set([...document.querySelectorAll('a[href]')].map(a => a.href).filter(h => /\/(products?|p|product)\/[^/?#]+/.test(h) && h.startsWith(location.origin)))].slice(0, 5);
  return JSON.stringify(out);
})()
