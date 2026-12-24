(() => { const t = window.ttq; const out = {title: document.title.slice(0, 90), url: location.href.slice(0, 200)};
 out.ttqType = typeof t;
 if (t) { out.ttqIsArray = Array.isArray(t); out.pixelIds = t._i ? Object.keys(t._i) : null; out.queue = Array.isArray(t) ? Array.from(t).slice(0, 40) : null;
   out.perPixelQueue = t._i ? Object.fromEntries(Object.entries(t._i).map(([k, v]) => [k, Array.isArray(v) ? Array.from(v).slice(0, 30) : typeof v])) : null; }
 out.cookies = document.cookie.split('; ').map(c => c.split('=')[0]);
 out.globals = {fbq: typeof window.fbq, gtm: window.google_tag_manager ? Object.keys(window.google_tag_manager).filter(k => /^(GTM|G|AW|DC)-/.test(k)) : null, utag: typeof window.utag, satellite: typeof window._satellite, pintrk: typeof window.pintrk, snaptr: typeof window.snaptr, rdt: typeof window.rdt, twq: typeof window.twq, uetq: typeof window.uetq, shopify: typeof window.Shopify};
 out.ttScripts = [...document.scripts].map(s => s.src).filter(s => /tiktok/i.test(s)).map(s => s.slice(0, 160));
 out.iframes = [...document.querySelectorAll('iframe')].map(f => (f.src || f.id || f.name || '').slice(0, 120)).filter(Boolean).slice(0, 12);
 out.productLinks = [...new Set([...document.querySelectorAll('a[href]')].map(a => a.href).filter(h => /\/(products?|p)\/[^/?#]+/.test(h) && h.startsWith(location.origin)))].slice(0, 3);
 return JSON.stringify(out) })()
