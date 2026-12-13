/* Hosted-only registration; no citizen inputs are written to storage. */
(() => {
  const status = document.getElementById('pwaStatus');
  if (!status) return;
  const show = (message) => { status.textContent = message; };
  if (!window.isSecureContext || !('serviceWorker' in navigator) || !['http:', 'https:'].includes(location.protocol)) {
    show('अफलाइन स्थापना उपलब्ध छैन / Offline installation unavailable in this context');
    return;
  }
  const pdfButton=document.getElementById('pwaPdfOffline');
  const pdfStatus=document.getElementById('pwaPdfStatus');
  const pdfURL=new URL('./pdf-engine.js',location.href).href;
  async function pdfReady(){
    try{return Boolean(await caches.match(pdfURL))}catch{return false}
  }
  const controlled = async () => {
    if (!navigator.serviceWorker.controller) return;
    show('अफलाइन प्रतिलिपि तयार / Offline app shell ready');
    if(pdfButton){
      pdfButton.disabled=false;
      if(await pdfReady())pdfStatus.textContent='अफलाइन PDF तयार / Offline PDF ready';
    }
  };
  if(pdfButton)pdfButton.addEventListener('click',async()=>{
    if(!navigator.serviceWorker.controller)return;
    pdfButton.disabled=true;
    pdfStatus.textContent='PDF डाउनलोड हुँदैछ / Preparing PDF engine…';
    const marker=document.getElementById('pdfWorkerPayload').textContent.trim();
    const integrity=marker.slice('HOSTED_PDF_WORKER:'.length);
    const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),20000);
    try{
      if(!marker.startsWith('HOSTED_PDF_WORKER:')||!/^sha256-[A-Za-z0-9+/]{43}=$/.test(integrity))throw Error('Invalid asset marker');
      const response=await fetch(pdfURL,{integrity,credentials:'same-origin',redirect:'error',signal:controller.signal});
      if(!response.ok)throw Error('Asset unavailable');
      await response.arrayBuffer();
      if(!await pdfReady())throw Error('Offline copy unavailable');
      pdfStatus.textContent='अफलाइन PDF तयार / Offline PDF ready';
    }catch{
      pdfStatus.textContent='PDF अफलाइन तयार भएन। अनलाइन हुँदा पुनः प्रयास गर्नुहोस्। / Offline PDF setup failed. Retry online.';
    }finally{clearTimeout(timer);pdfButton.disabled=false}
  });
  navigator.serviceWorker.addEventListener('controllerchange', controlled);
  navigator.serviceWorker.register('./sw.js', {scope: './', updateViaCache: 'none'})
    .then(() => navigator.serviceWorker.ready)
    .then(controlled)
    .catch(() => show('अफलाइन प्रतिलिपि तयार भएन / Offline setup failed; use the standalone file'));
  controlled();
})();
