/* Hosted-only registration; no citizen inputs are written to storage. */
(() => {
  const status = document.getElementById('pwaStatus');
  if (!status) return;
  const show = (message) => { status.textContent = message; };
  if (!window.isSecureContext || !('serviceWorker' in navigator) || !['http:', 'https:'].includes(location.protocol)) {
    show('अफलाइन स्थापना उपलब्ध छैन / Offline installation unavailable in this context');
    return;
  }
  const controlled = () => {
    if (navigator.serviceWorker.controller) show('अफलाइन प्रतिलिपि तयार / Offline app shell ready');
  };
  navigator.serviceWorker.addEventListener('controllerchange', controlled);
  navigator.serviceWorker.register('./sw.js', {scope: './', updateViaCache: 'none'})
    .then(() => navigator.serviceWorker.ready)
    .then(controlled)
    .catch(() => show('अफलाइन प्रतिलिपि तयार भएन / Offline setup failed; use the standalone file'));
  controlled();
})();
