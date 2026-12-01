"""1.0.10: compact three-action upload dialog, no browser popups or typed confirmations."""
from pathlib import Path
root=Path(__file__).resolve().parent

def once(name,old,new):
    p=root/name
    s=p.read_text(encoding='utf-8')
    if s.count(old)!=1:raise RuntimeError(f'{name}: patch mismatch: {old[:90]!r} ({s.count(old)})')
    p.write_text(s.replace(old,new),encoding='utf-8')

js=root/'static/review3.js'
s=js.read_text(encoding='utf-8')
start=s.index('const rv3BaseOpenImport=openImport;')
assert s.count('const rv3BaseOpenImport=openImport;')==1
s=s[:start]+'''// The upload dialog exposes only the three actual workflows.
openImport=function(){
 $('modalRoot').innerHTML=\x60<div class="modal-wrap"><div class="modal nc-upload-modal" role="dialog" aria-modal="true" aria-labelledby="ncUploadTitle"><h2 id="ncUploadTitle">Загрузить корректуру</h2>
 <div class="nc-upload-actions">
 <button class="btn nc-upload-action" type="button" onclick="$('ncLoadSK').click()"><span class="nc-upload-icon" aria-hidden="true">▤</span><span>Загрузить архив СК</span></button>
 <input hidden id="ncLoadSK" type="file" accept=".rar,.zip" onchange="uploadFile(this.files[0])">
 <button class="btn nc-upload-action" type="button" onclick="$('ncLoadIM').click()"><span class="nc-upload-icon" aria-hidden="true">◷</span><span>Выбрать PDF ИМ</span></button>
 <input hidden id="ncLoadIM" type="file" accept=".pdf" onchange="uploadFile(this.files[0])">
 <button class="btn nc-upload-action" type="button" onclick="$('ncReplaceSK').click()"><span class="nc-upload-icon" aria-hidden="true">↻</span><span>Заменить коллекцию СК</span></button>
 <input hidden id="ncReplaceSK" type="file" accept=".rar,.zip" onchange="rv3ReplaceUpload(this.files[0])">
 </div><input hidden id="ocrPath" value="tesseract"><div id="importProgress" aria-live="polite"></div><div class="modal-actions"><button class="btn primary" type="button" onclick="closeModal()">Готово</button></div></div></div>\x60;
};
function rv3ReplaceConfirm(label,request){
 rv3Confirm('Заменить коллекцию СК?', 'Новая СК: '+label+'. Прежняя библиотека будет сохранена в резервной копии. Архив и очередь ИМ очистятся.', 'Заменить','Отмена',async()=>{
   const root=$('modalRoot');
   root.innerHTML='<div class="modal-wrap"><div class="modal nc-review-confirm" role="dialog" aria-modal="true"><h2>Загрузка новой СК</h2><p>Загружаем документы и сохраняем резервную копию.</p><div class="progress"><div></div></div></div></div>';
   try{await request()}
   catch(e){
     closeModal();openImport();
     importProgress('Замена не выполнена: '+e.message,false);return;
   }
   closeModal();
   rv3.current=null;rv3.detail=null;rv3.reportId=null;rv3.reports=[];rv3.items=[];
   if($('ncArchiveList'))$('ncArchiveList').innerHTML='';
   if($('ncArchiveCount'))$('ncArchiveCount').textContent='';
   state.book=null;state.entry=null;state.items=[];state.verified=[];state.struck={};state.overlays=[];state.effective=[];state.offset=0;
   try{
     await refresh();await review3Load();
     if(state.books.length)await selectBook(state.books[0].code);
     toast('✓ Новая СК загружена. Архив ИМ очищен.');
   }catch(e){toast('Новая СК сохранена. Обновите окно программы: '+e.message,true)}
 },true);
 $('ncReviewCancel').onclick=()=>{closeModal();openImport()};
}
function rv3ReplaceUpload(file){
 if(!file)return;
 rv3ReplaceConfirm(file.name,async()=>{
   const content=await fileToB64(file);
   return api('/api/replace_collection_upload',{name:file.name,content,confirmation:true});
 });
}
'''
# In the generated JS, the template literal delimiters are literal backticks.
js.write_text(s,encoding='utf-8')
once('static/index.html','</style>\n</head>',"""
/* Compact import menu: exactly three actions and Done. */
.nc-upload-modal{width:min(440px,calc(100vw - 32px));max-width:440px}
.nc-upload-modal h2{margin-bottom:18px}
.nc-upload-actions{display:grid;gap:10px}
.nc-upload-actions .nc-upload-action{display:flex;align-items:center;text-align:left;gap:12px;width:100%;padding:14px 16px;font-weight:650;font-size:15px;justify-content:flex-start}
.nc-upload-icon{display:inline-grid;place-items:center;min-width:24px;font-size:21px;color:var(--text);font-weight:400}
.nc-upload-modal .modal-actions{margin-top:20px;justify-content:flex-end}
</style>
</head>""")
# Keep the existing backend import, including bundled OCR. The path is never user-facing.
once('static/index.html','NavCorrections 1.0.9 · Электронная корректура','NavCorrections 1.0.10 · Электронная корректура')
once('installer.iss','#define AppVersion "1.0.9"','#define AppVersion "1.0.10"')
print('PASS: 1.0.10 compact import dialog')
