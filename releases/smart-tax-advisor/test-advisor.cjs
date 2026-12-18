const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const src=fs.readFileSync('advisor/tax/index.html','utf8').match(/<script>([\s\S]*?)<\/script>/)[1];
const engine=vm.runInNewContext(src.split('const $=')[0]+';Tax2083');
const P=n=>Math.round(n*100);let passes=0;
const eq=(actual,expected,label)=>{assert.equal(actual,expected,label);passes++};
const sample={mode:'salary',basic:P(50000),bonus:0,employee:0,employer:0,benefits:0,life:0,health:0,house:0,tuition:0,other:0,relief:0,taxable:0,exempt:false,female:false,disability:false,credit:0,tds:0};
for(const [income,tax] of [[0,0],[1e6,1e4],[1.2e6,3e4],[1.5e6,6e4],[2.5e6,260000],[4e6,665000],[5e6,955000]]) {eq(engine.slab(P(income)).before,P(tax),'slab '+income);eq(engine.slab(P(income),true).before,P(tax-Math.min(income,1e6)*.01),'exempt '+income)}
for(const boundary of [1e6,1.5e6,2.5e6,4e6]){for(const delta of [-1,0,1]){const n=P(boundary+delta);const r=engine.slab(n);eq(r.rows.reduce((s,x)=>s+x.amount,0),n,'sum at '+boundary+delta);assert(r.before>=engine.slab(n-100).before);passes++}}
for(const [s,n] of [['०',0],['५०,०००',P(50000)],['1,00,000.01',P(100000.01)],['1,000,000',P(1000000)],['50000.20',P(50000.2)],['',0],['12,34',null],['-1',null],['1e3',null],['1.123',null],['1,000,000,001',null],['NaN',null]])eq(engine.parse(s),n,'parse '+s);
let r=engine.calculate(sample);eq(r.tax,P(6000),'default tax');eq(r.takeHome,P(594000),'default net');
r=engine.calculate({...sample,basic:P(150000),employee:P(25000),life:P(40000),health:P(20000)});eq(r.taxable,P(1440000),'BSR example taxable');eq(r.tax,P(54000),'BSR example tax');eq(r.takeHome,P(1446000),'net with retirement');eq(engine.calculate({...sample,basic:P(150000),employee:P(25000),life:P(40000),health:P(20000),female:true}).tax,P(48600),'female');eq(engine.calculate({...sample,basic:P(150000),employee:P(25000),life:P(40000),health:P(20000),exempt:true}).tax,P(44000),'SSF first band exempt');
r=engine.calculate({...sample,basic:P(200000),employee:P(20000),employer:P(20000)});eq(r.assessable,P(2640000),'employer inclusion');eq(r.retirement,P(480000),'combined eligible);');eq(r.taxable,P(2160000),'combined taxable');
r=engine.calculate({...sample,basic:P(300000),employee:P(60000),employer:P(50000)});eq(r.retirement,P(500000),'absolute cap');eq(r.retirementCapped,true,'cap warning');
r=engine.calculate({...sample,basic:P(30000),employee:P(20000)});eq(r.retirement,P(120000),'one-third cap');
r=engine.calculate({...sample,basic:P(100000),life:P(50000),health:P(30000),house:P(20000),tuition:P(200000),disability:true});eq(r.insurance,P(70000),'insurance caps');eq(r.education,P(25000),'tuition cap');eq(r.taxable,P(605000),'disability relief');
r=engine.calculate({...sample,basic:P(100000),tuition:P(40000)});eq(r.education,P(10000),'tuition 25%');
r=engine.calculate({...sample,mode:'tax',taxable:P(1200000),credit:P(50000),tds:P(1000)});eq(r.tax,0,'credit cannot make tax negative');eq(r.balance,P(-1000),'excess TDS');eq(r.taxable,P(1200000),'direct taxable');
r=engine.calculate({...sample,basic:0,employee:P(1000)});eq(r.invalidCash,true,'negative cash warning');
console.log(passes+' engine assertions passed');
const ssf={...sample,basic:P(120000),basePay:P(72000),scheme:'ssf',bonus:P(72000),months:12,remaining:7,budget:P(10000),exempt:true};
r=engine.calculate(ssf);
for(const [k,v] of Object.entries({autoEmp:7920,autoEr:14400,assessable:1684800,usedRet:267840,room:232160,tax:41696,maxTax:18480,maxSave:23216,planned:70000,planTax:34696,planSave:7000,netCost:63000,takeHome:1375264,afterHome:1312264}))eq(r[k],P(v),k);
assert(r.extraUseful<=r.room&&r.extraUseful>=r.room-10);passes++;
const low=engine.calculate({...sample,basic:P(90000),months:12,remaining:12,budget:P(100000),exempt:true});eq(low.maxTax,0,'zero feasible');assert(low.extraUseful>=P(79999.90)&&low.extraUseful<=P(80000));passes++;
const epf=engine.calculate({...ssf,scheme:'epf',gratuity:true,exempt:false});eq(epf.autoEmp,P(7200),'EPF employee');eq(epf.autoEr,P(13197.60),'EPF employer');
const d=engine.calculate({...sample,basic:P(200000),donation:P(400000),donationBase:P(2000000),medical:P(30000),remote:P(50000)});eq(d.otherRelief,P(150000),'donation and remote');eq(d.credits,P(1500),'medical credit cap');
let seed=12345;const rand=()=>((seed=(seed*1664525+1013904223)>>>0)/2**32);
function refTax(n,ex){const b1=Math.min(n,100000000),b2=Math.min(Math.max(n-100000000,0),50000000),b3=Math.min(Math.max(n-150000000,0),100000000),b4=Math.min(Math.max(n-250000000,0),150000000),b5=Math.max(n-400000000,0);return [b1*(ex?0:.01),b2*.1,b3*.2,b4*.27,b5*.29].map(v=>Math.floor(v+.50000001)).reduce((a,b)=>a+b,0);}
for(let i=0;i<1000;i++){const x={...sample,basic:P(Math.floor(rand()*500000)),employee:P(Math.floor(rand()*50000)),employer:P(Math.floor(rand()*50000)),bonus:P(Math.floor(rand()*100000)),budget:P(Math.floor(rand()*40000)),remaining:1+Math.floor(rand()*12),exempt:rand()>.5};const y=engine.calculate(x),ass=x.basic*12+x.bonus+x.employer*12,cap=Math.min(Math.floor(ass/3),50000000),paid=(x.employee+x.employer)*12,base=ass-Math.min(cap,paid);eq(y.tax,refTax(base,x.exempt),'independent tax');eq(y.room,Math.max(cap-paid,0),'independent room');eq(y.maxTax,refTax(Math.max(0,base-y.room),x.exempt),'independent minimum');eq(y.planTax,refTax(Math.max(0,base-y.planned),x.exempt),'independent plan');assert(y.extraUseful===0||refTax(Math.max(0,base-y.extraUseful+1),x.exempt)>y.maxTax);assert(y.planned<=x.budget*x.remaining&&y.planned<=y.extraUseful&&y.planSave>=0);passes+=2;}
console.log(passes+' total reference and invariant assertions passed');
const withDonation={...sample,basic:P(200000),employee:P(10000),donation:P(300000),donationBase:P(2280000),remaining:7,budget:P(20000),exempt:true};
const q=engine.calculate(withDonation);
eq(q.donation,P(114000),'existing ordinary donation base');
eq(q.planned,P(140000),'budget contribution exact');
eq(q.planDonation,P(107000),'donation decreases after extra contribution');
eq(q.planTaxable,P(2033000),'taxable income accounts for lost donation deduction');
eq(q.tax-q.planTax,P(26600),'net tax savings after donation interaction');
for(let rem=1;rem<=12;rem++){
 for(let b=0;b<100;b++){
  const a=engine.calculate({...sample,basic:P(120000),remaining:rem,budget:b,exempt:true});
  eq(a.higherInstallments*a.perMonth+(rem-a.higherInstallments)*a.finalInstallment,a.planned,'installment sum');
  assert(a.perMonth<=b);passes++;
 }
}
console.log(passes+' total assertions including donation interactions and payment scheduling');
