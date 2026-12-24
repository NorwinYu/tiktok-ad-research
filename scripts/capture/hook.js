// Records request bodies sent to ad-vendor endpoints into window.__adcap (and sessionStorage),
// as a second channel in case the HAR misses sendBeacon / keepalive bodies.
(() => {
  if (window.__adcap) return;
  const RE = /tiktok\.com|tiktokw\.us|facebook\.com\/tr|tr\.snapchat\.com|ct\.pinterest\.com|alb\.reddit\.com|bat\.bing\.com/i;
  const cap = window.__adcap = [];
  const save = (via, url, body) => {
    try {
      url = String(url);
      if (!RE.test(url)) return;
      let b = body;
      if (b instanceof URLSearchParams) b = b.toString();
      else if (b instanceof FormData) b = JSON.stringify([...b.entries()].map(([k, v]) => [k, typeof v === 'string' ? v : '[file]']));
      else if (b instanceof Blob) { b.text().then(t => save(via + ':blob', url, t)); return; }
      else if (b && typeof b !== 'string') { try { b = new TextDecoder().decode(b); } catch (e) { b = String(b); } }
      cap.push({ t: Date.now(), via, url: url.slice(0, 600), body: b ? String(b).slice(0, 20000) : null });
      try { sessionStorage.setItem('__adcap', JSON.stringify(cap.slice(-200))); } catch (e) {}
    } catch (e) {}
  };
  const sb = navigator.sendBeacon && navigator.sendBeacon.bind(navigator);
  if (sb) navigator.sendBeacon = (u, d) => { save('beacon', u, d); return sb(u, d); };
  const of = window.fetch;
  if (of) window.fetch = function (input, init) {
    try { save('fetch', typeof input === 'string' ? input : input && input.url, init && init.body); } catch (e) {}
    return of.apply(this, arguments);
  };
  const xo = XMLHttpRequest.prototype.open, xs = XMLHttpRequest.prototype.send;
  XMLHttpRequest.prototype.open = function (m, u) { this.__u = u; return xo.apply(this, arguments); };
  XMLHttpRequest.prototype.send = function (b) { save('xhr', this.__u, b); return xs.apply(this, arguments); };
})();
