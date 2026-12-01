const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
const source=fs.readFileSync('static/review3.js','utf8');
const tail=source.slice(source.indexOf('// The upload dialog exposes only'));
const nodes={modalRoot:{innerHTML:''},ncReviewCancel:{}};
let confirmArgs, requestArgs, refreshed=0, selected=null, message=null;
const ctx={
 $:id=>nodes[id]||null,
 openImport:null,rv3:{current:1,detail:{},reportId:45,reports:[45],items:[1]},
 state:{book:{code:'old'},books:[{code:'new'}]},
 rv3Confirm:(...args)=>{confirmArgs=args},
 closeModal:()=>{nodes.modalRoot.innerHTML=''},
 importProgress:()=>{},
 fileToB64:async()=> 'encoded',
 api:async(...a)=>{requestArgs=a;return {books:1,entries:1}},
 refresh:async()=>{refreshed++},
 review3Load:async()=>{},
 selectBook:async code=>{selected=code},
 toast:s=>{message=s},
};
vm.createContext(ctx);vm.runInContext(tail,ctx);
(async()=>{
 ctx.openImport();
 const html=nodes.modalRoot.innerHTML;
 assert.equal((html.match(/<button\b/g)||[]).length,4);
 for(const label of ['Загрузить архив СК','Выбрать PDF ИМ','Заменить коллекцию СК','Готово'])assert(html.includes(label));
 assert(!html.includes('folderPath')&&!html.includes('Program Files')&&!html.includes('Tesseract OCR'));
 assert.equal((html.match(/type="file"/g)||[]).length,3);
 ctx.rv3ReplaceUpload({name:'new.zip'});
 assert.equal(confirmArgs[0],'Заменить коллекцию СК?');
 assert.equal(confirmArgs[2],'Заменить');
 assert(!confirmArgs[1].includes('Убедитесь'));
 assert(!/\b(?:confirm|prompt)\s*\(/.test(tail));
 await confirmArgs[4]();
 assert.equal(requestArgs[0],'/api/replace_collection_upload');
 assert.equal(requestArgs[1].confirmation,true);
 assert.equal(ctx.rv3.reports.length,0);
 assert.equal(ctx.rv3.items.length,0);
 assert.equal(refreshed,1);
 assert.equal(selected,'new');
 assert(message.includes('Архив ИМ очищен'));
 console.log('PASS: four visible buttons, three file selectors, single confirmation and UI reset without optional archive nodes');
})().catch(e=>{console.error(e);process.exitCode=1});
