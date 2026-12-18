const {chromium}=require('playwright'), assert=require('node:assert/strict'), fs=require('node:fs'),http=require('node:http'),path=require('node:path');
(async()=>{
 const root=path.resolve(process.argv[2]||'advisor'),full=fs.existsSync(path.join(root,'sw.js'));
 const server=http.createServer((req,res)=>{
  const u=new URL(req.url,'http://localhost'),file=path.resolve(root,'.'+u.pathname+(u.pathname.endsWith('/')?'index.html':''));
  if(!file.startsWith(root+path.sep)||!fs.existsSync(file)){res.writeHead(404);res.end('Not found');return}
  const type={'.html':'text/html; charset=UTF-8','.js':'application/javascript','.css':'text/css','.woff2':'font/woff2','.svg':'image/svg+xml','.json':'application/json'}[path.extname(file)]||'application/octet-stream';res.writeHead(200,{'Content-Type':type});res.end(fs.readFileSync(file));
 });
 await new Promise(r=>server.listen(0,'127.0.0.1',r));
 const base='http://127.0.0.1:'+server.address().port;
 let browser;
 try{
  browser=await chromium.launch({headless:true,...(process.env.CHROMIUM_PATH?{executablePath:process.env.CHROMIUM_PATH}:{})});
  const context=await browser.newContext({viewport:{width:1280,height:900}});
  const page=await context.newPage(),errors=[],offsite=[],csp=[];
  page.on('pageerror',e=>errors.push(e.message));page.on('console',m=>{if(m.type()==='error'&&/Content Security Policy/.test(m.text()))csp.push(m.text())});
  page.on('request',r=>{if(!r.url().startsWith(base))offsite.push(r.url())});
  await page.goto(base+'/tax/#en');await page.waitForFunction(()=>document.getElementById('heroValue').textContent!=='—');
  const loc=id=>page.locator('#'+id);const fill=async(id,v)=>loc(id).fill(String(v));const expect=async(id,re)=>assert.match(await loc(id).innerText(),re,id);
  await expect('heroValue',/49,500\.00/);assert.equal(await loc('scenarioRows').locator('tr').count(),3);
  await loc('advancedMode').click();await fill('basic',120000);await fill('basePay',72000);await loc('scheme').selectOption('ssf');await fill('bonus',72000);await loc('exempt').check();await fill('budget',10000);
  await expect('annualTax',/41,696\.00/);await expect('room',/2,32,160\.00/);await expect('planTax',/34,696\.00/);
  await fill('actualEmp',7920);await fill('actualEr',14400);await expect('remitCheck',/match/);await fill('festival',0);await expect('compliance',/below indicative/);
  await fill('basePay',130000);assert(await loc('error').isVisible());assert(!(await loc('resultBody').isVisible()));await fill('basePay',72000);
  await loc('taxMode').click();assert(!(await loc('salaryFields').isVisible()));await fill('taxable','५०,००,०००');await expect('annualTax',/9,45,000\.00/);
  await loc('language').click();assert.equal(await page.locator('html').getAttribute('lang'),'ne');await loc('language').click();
  await loc('advancedMode').click();await fill('donation',100000);await fill('donationBase',1000000);await page.locator('.deductions summary').click();await expect('donationAllowed',/50,000\.00/);await expect('planDonation',/46,500\.00/);
  await page.emulateMedia({media:'print'});assert(await loc('printSummary').isVisible());assert(!(await page.locator('.input-panel').isVisible()));assert.match(await loc('printInputs').innerText(),/120000/);
  const pdf=await page.pdf({format:'A4',printBackground:true});assert(pdf.length>5000);fs.mkdirSync('browser-evidence',{recursive:true});fs.writeFileSync('browser-evidence/tax-report.pdf',pdf);
  await page.emulateMedia({media:'screen'});await page.screenshot({path:'browser-evidence/tax-desktop.png',fullPage:true});
  for(const width of [320,390,768,1280]){
   await page.setViewportSize({width,height:900});
   const overflow=await page.evaluate(()=>({width:innerWidth,scroll:document.documentElement.scrollWidth,offenders:[...document.querySelectorAll('body *')].filter(e=>e.getBoundingClientRect().right>innerWidth+1).slice(0,10).map(e=>[e.tagName,e.id,e.className,Math.round(e.getBoundingClientRect().right)])}));assert(overflow.scroll<=overflow.width+1,'horizontal page overflow: '+JSON.stringify(overflow));
  }
  await page.setViewportSize({width:390,height:844});await page.screenshot({path:'browser-evidence/tax-mobile.png',fullPage:true});
  assert.deepEqual(await page.evaluate(()=>[localStorage.length,sessionStorage.length]),[0,0]);assert.deepEqual(await context.cookies(),[]);
  await loc('resetCalc').click();await expect('annualTax',/6,000\.00/);assert.deepEqual(errors,[]);assert.deepEqual(csp,[]);assert.deepEqual(offsite,[]);
  if(full){
   await page.goto(base+'/#tools');const shortcut=page.locator('button[data-go="tool:salary-tax"]').first();await shortcut.click();await page.waitForURL('**/tax/#*');
   assert.match(page.url(),/\/tax\//);
  }
  console.log('Browser QA passed: desktop/mobile, bilingual, SSF, invalid fields, tax-only, donation, PDF, privacy, reset'+(full?', JanataOS home navigation':' (standalone page fixture)'));
 }finally{if(browser)await browser.close();server.close()}
})().catch(e=>{console.error(e);process.exit(1)});
