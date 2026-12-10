/* Shared browser expression. Evaluate only after loading the standalone file URL. */
(async()=>{
 const assert=(ok,msg)=>{if(!ok)throw Error(msg)};
 const $=id=>document.getElementById(id);
 const go=dest=>{const b=document.querySelector('[data-go="'+dest+'"]');assert(b,'Missing route '+dest);b.click()};
 const input=(id,v)=>{$(id).value=v;$(id).dispatchEvent(new Event('input',{bubbles:true}))};
 assert(location.protocol==='file:','Expected local file');
 assert(document.documentElement.lang==='ne','Expected Nepali default');
 await document.fonts.ready;
 for(const [font,sample] of [['Inter','JanataOS'],['"Noto Sans Devanagari"','जनता']]){
 const fonts=await document.fonts.load('400 16px '+font,sample);assert(fonts.length&&fonts.every(f=>f.status==='loaded'),'Local font failed '+font)}
 $('language').click();go('tools');go('tool:loan');input('principal','१०००००');input('annualRate','0');assert($('result').textContent.includes('8,333.33'),'Offline calculator');
 go('home');input('q','janma darta');$('searchForm').dispatchEvent(new Event('submit',{cancelable:true}));go('sewa:birth');assert(document.activeElement.id==='record-birth','Offline referral search');
 go('tools');go('tool:pdf');
 const c=document.createElement('canvas');c.width=32;c.height=16;c.getContext('2d').fillRect(0,0,32,16);
 const jpeg=await new Promise(r=>c.toBlob(r,'image/jpeg'));const pdf=await jpegToPdf(jpeg,32,16);
 const dt=new DataTransfer();dt.items.add(new File([pdf],'sample1.pdf',{type:'application/pdf'}));dt.items.add(new File([pdf],'sample2.pdf',{type:'application/pdf'}));$('pdfFiles').files=dt.files;$('pdfFiles').dispatchEvent(new Event('change'));
 await runPdfEditor();assert(!$('pdfDownload').hidden&&$('result').textContent.includes('Output pages: 2'),'Offline PDF worker: '+$('result').textContent);
 go('offline');assert($('offlineState').textContent.includes('packaged HTML'),'Offline package detection');
 assert(performance.getEntriesByType('resource').every(e=>e.name.startsWith('blob:')||e.name.startsWith('data:')),'Unexpected local/external resource');
 return 'PASS: Standalone file URL fonts, calculator, referral search, PDF worker and offline guidance';
})()
