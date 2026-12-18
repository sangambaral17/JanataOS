const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('advisor/tax/index.html','utf8'),source=html.match(/<script>([\s\S]*?)<\/script>/)[1];
class El{
 constructor(id=''){this.id=id;this.value='';this.checked=false;this.hidden=false;this.open=false;this.textContent='';this.dataset={};this.attrs={};this.listeners={};this.children=[];this.style={setProperty:()=>{}}}
 addEventListener(e,fn){this.listeners[e]=fn} setAttribute(k,v){this.attrs[k]=v} replaceChildren(){this.children=[]} append(e){this.children.push(e)} scrollIntoView(){} focus(){} closest(){return null}
}
const nodes=Object.fromEntries([...html.matchAll(/\bid="([^"]+)"/g)].map(m=>[m[1],new El(m[1])]));
for(const [id,val] of [['basic','50000'],['taxable','1200000'],['months','12'],['remaining','7'],['scheme','manual'],['remote','0']])nodes[id].value=val;
nodes.form.reset=()=>{for(const e of Object.values(nodes)){e.checked=false;e.value=''}nodes.basic.value='50000';nodes.taxable.value='1200000';nodes.months.value='12';nodes.remaining.value='7';nodes.scheme.value='manual';nodes.remote.value='0'};
let printed=false;
const document={getElementById:id=>{assert(nodes[id],id+' missing');return nodes[id]},querySelectorAll:()=>[],createElement:()=>new El(),querySelector:()=>Object.values(nodes).find(e=>e.attrs['aria-invalid']==='true'),documentElement:{lang:''},title:''};
vm.runInNewContext(source,{document,location:{hash:'#en'},window:{print(){printed=true}},Intl,matchMedia:()=>({matches:false})});
const input=()=>nodes.form.listeners.input();
const click=id=>nodes[id].listeners.click();
let n=0;function eq(a,b){assert.equal(a,b);n++}function match(a,b){assert.match(a,b);n++}
match(nodes.heroValue.textContent,/49,500\.00/);eq(nodes.bands.children.length,5);
nodes.basic.value='1,00,000';input();match(nodes.annualTax.textContent,/30,000\.00/);
nodes.exempt.checked=true;input();match(nodes.annualTax.textContent,/20,000\.00/);
click('taxMode');eq(nodes.salaryFields.hidden,true);eq(nodes.taxFields.hidden,false);
nodes.taxable.value='५०,००,०००';input();match(nodes.annualTax.textContent,/9,45,000\.00/);
nodes.taxable.value='-5';input();eq(nodes.error.hidden,false);eq(nodes.resultBody.hidden,true);
click('resetCalc');eq(nodes.error.hidden,true);match(nodes.annualTax.textContent,/30,000\.00/);
click('language');eq(document.documentElement.lang,'ne');click('language');eq(document.documentElement.lang,'en');
click('salaryMode');eq(nodes.cashSummary.hidden,false);eq(nodes.taxFields.hidden,true);
nodes.basic.value='0';input();match(nodes.annualTax.textContent,/0\.00/);
click('advancedMode');eq(nodes.advanced.open,true);nodes.basic.value='120000';nodes.basePay.value='72000';nodes.scheme.value='ssf';nodes.bonus.value='72000';nodes.exempt.checked=true;nodes.budget.value='10000';input();match(nodes.room.textContent,/2,32,160.00/);match(nodes.planTax.textContent,/34,696.00/);nodes.basePay.value='130000';input();eq(nodes.error.hidden,false);nodes.basePay.value='72000';input();click('print');eq(printed,true);
console.log(n+' simulated UI assertions passed (not browser rendering)');
