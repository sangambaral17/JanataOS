/* Runs only inside a disposable Web Worker. The build prepends pinned pdf-lib. */
'use strict';
const LIMIT=12*1024*1024, MAX_PAGES=100;
const forbiddenKeys=new Set(['AcroForm','XFA','Annots','OpenAction','AA','JavaScript','JS','EmbeddedFiles','EF','RichMedia','Launch','Collection','Perms','AF','3D','Movie','Sound']);
const forbiddenNames=new Set(['JavaScript','Launch','RichMedia','EmbeddedFile','SubmitForm','ImportData','GoToR','GoToE','URI','Rendition','Movie','Sound','FileAttachment','Sig']);
function fail(code){throw new Error(code)}
function inspect(doc){
  if(doc.isEncrypted)fail('encrypted');
  const {PDFDict,PDFArray,PDFName,PDFStream}=self.PDFLib;
  const indirect=doc.context.enumerateIndirectObjects();
  if(indirect.length>50000)fail('complex');
  const seen=new Set(),stack=indirect.map(x=>x[1]);let count=0;
  while(stack.length){
    const value=stack.pop();
    if(!value||seen.has(value))continue;
    seen.add(value);
    if(++count>200000)fail('complex');
    if(value instanceof PDFName && forbiddenNames.has(value.decodeText()))fail('interactive');
    if(value instanceof PDFStream)stack.push(value.dict);
    if(value instanceof PDFDict){
      for(const [key,val] of value.entries()){
        if(forbiddenKeys.has(key.decodeText()))fail('interactive');
        stack.push(val);
      }
    }else if(value instanceof PDFArray){
      if(value.size()>50000)fail('complex');
      for(let i=0;i<value.size();i++)stack.push(value.get(i));
    }
  }
}
self.onmessage=async event=>{
 try{
  const {mode,buffers,start,end,angle,list}=event.data;
  if(!['merge','extract','rotate','reorder','remove','compress'].includes(mode)||!Array.isArray(buffers)||buffers.length<1||buffers.length>8||(mode==='merge'?buffers.length<2:buffers.length!==1))fail('selection');
  let total=0;
  for(const buffer of buffers){
    if(!(buffer instanceof ArrayBuffer)||buffer.byteLength<8||(total+=buffer.byteLength)>LIMIT)fail('limit');
    if(String.fromCharCode(...new Uint8Array(buffer,0,5))!=='%PDF-')fail('format');
  }
  const {PDFDocument,degrees}=self.PDFLib;
  const out=await PDFDocument.create();let sourcePages=0;
  for(const buffer of buffers){
    let doc;try{doc=await PDFDocument.load(buffer,{ignoreEncryption:false,throwOnInvalidObject:true,updateMetadata:false,parseSpeed:100})}catch(err){if(/encrypted/i.test(String(err)))fail('encrypted');fail('format')}
    inspect(doc);
    const pages=doc.getPageCount();sourcePages+=pages;
    if(pages<1||sourcePages>MAX_PAGES)fail('limit');
    if(mode==='compress'){
      // Preserve the parsed document rather than rebuilding pages. Only compact PDF object
      // serialization; no lossy image conversion, no active-content exceptions.
      const bytes=await doc.save({useObjectStreams:true,addDefaultPage:false,updateFieldAppearances:false});
      if(bytes.byteLength>=buffer.byteLength)fail('noSavings');
      self.postMessage({ok:true,pages,bytes:bytes.buffer},[bytes.buffer]);
      return;
    }
    let indices=doc.getPageIndices();
    if(mode==='extract'){
      if(!Number.isInteger(start)||!Number.isInteger(end)||start<1||end<start||end>pages)fail('range');
      indices=indices.slice(start-1,end);
    }
    if(['reorder','remove'].includes(mode)){
      if(!Array.isArray(list)||list.length<1||list.length>MAX_PAGES||new Set(list).size!==list.length||list.some(n=>!Number.isInteger(n)||n<1||n>pages))fail('list');
      indices=mode==='reorder'?list.map(n=>n-1):indices.filter(i=>!list.includes(i+1));
      if(!indices.length)fail('list');
    }
    if(mode==='rotate'&&![90,180,270].includes(angle))fail('angle');
    for(const page of await out.copyPages(doc,indices)){
      if(mode==='rotate')page.setRotation(degrees((page.getRotation().angle+angle+360)%360));
      out.addPage(page);
    }
  }
  inspect(out);
  const bytes=await out.save({useObjectStreams:false,addDefaultPage:false,updateFieldAppearances:false});
  if(bytes.byteLength>24*1024*1024)fail('limit');
  self.postMessage({ok:true,pages:out.getPageCount(),bytes:bytes.buffer},[bytes.buffer]);
 }catch(err){
  const codes=['selection','limit','format','encrypted','interactive','complex','range','angle','list','noSavings'];
  self.postMessage({ok:false,code:codes.includes(err.message)?err.message:'format'});
 }
};
