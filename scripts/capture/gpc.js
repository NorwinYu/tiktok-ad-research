// Makes the page see the Global Privacy Control signal, as a browser with GPC switched on would.
// The Sec-GPC request header is set separately by capture.sh.
(() => {
  try { Object.defineProperty(Navigator.prototype, 'globalPrivacyControl', { get: () => true, configurable: true }); } catch (e) {}
})();
