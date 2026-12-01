"""1.0.9: one in-app replacement confirmation, safe frozen SK replacement, reset archive."""
from pathlib import Path
root=Path(__file__).resolve().parent
def once(name,old,new):
    p=root/name
    s=p.read_text(encoding='utf-8')
    if s.count(old)!=1:raise RuntimeError(f'{name}: patch mismatch: {old[:90]!r} ({s.count(old)})')
    p.write_text(s.replace(old,new),encoding='utf-8')

(root/'collection3.py').write_text((root/'collection_109.py').read_text(encoding='utf-8'),encoding='utf-8')
once('release_launcher.py',"    try:\n        if '--self-test' in sys.argv:",
"""    try:
        if len(sys.argv)==4 and sys.argv[1]=='--stage-sk':
            import collection3
            return collection3.stage_worker(sys.argv[2],sys.argv[3])
        if '--self-test' in sys.argv:""")
# All library operations run serially while the baseline is replaced.
once('app.py',"class Handler(SimpleHTTPRequestHandler):","_LIBRARY_REQUEST_LOCK=threading.RLock()\n\nclass Handler(SimpleHTTPRequestHandler):")
once('app.py',"    def do_GET(self):\n        u=urllib.parse.urlsplit(self.path);path=u.path;params=urllib.parse.parse_qs(u.query)",
"""    def do_GET(self):
        with _LIBRARY_REQUEST_LOCK:return self._do_GET()
    def _do_GET(self):
        u=urllib.parse.urlsplit(self.path);path=u.path;params=urllib.parse.parse_qs(u.query)""")
once('app.py',"    def do_POST(self):\n        u=urllib.parse.urlsplit(self.path)",
"""    def do_POST(self):
        with _LIBRARY_REQUEST_LOCK:return self._do_POST()
    def _do_POST(self):
        u=urllib.parse.urlsplit(self.path)""")
p=root/'app.py'
s=p.read_text(encoding='utf-8')
old="""                if payload.get('confirmation')!='ЗАМЕНИТЬ':
                    raise ValueError('Для замены коллекции введите ЗАМЕНИТЬ')"""
assert s.count(old)==2
p.write_text(s.replace(old,"""                if payload.get('confirmation') is not True:
                    raise ValueError('Подтвердите замену коллекции')"""),encoding='utf-8')
js=root/'static/review3.js'
s=js.read_text(encoding='utf-8')
start=s.index('async function review3ReplaceCollection(){')
assert s.count('async function rv3ReplaceUpload(file){')==1
s=s[:start]+'''function rv3ReplaceConfirm(label,request){
 const previousPath=$('folderPath')?.value||'';
 rv3Confirm('Заменить сводную корректуру?', 'Новая СК: '+label+'. Все старые книги и выпуски ИМ будут заменены. Архив и очередь ИМ очистятся. Убедитесь, что новая СК включает нужные выпуски. Прежняя библиотека будет сохранена в резервной копии.', 'Заменить','Отмена',async()=>{
   const root=$('modalRoot');
   root.innerHTML='<div class="modal-wrap"><div class="modal nc-review-confirm" role="dialog" aria-modal="true"><h2>Загрузка новой СК</h2><p>Проверяем комплект и сохраняем прежнюю библиотеку. Не закрывайте программу.</p><div class="progress"><div></div></div></div></div>';
   let result;
   try{result=await request()}
   catch(e){
     closeModal();openImport();if($('folderPath'))$('folderPath').value=previousPath;
     importProgress('Замена не выполнена: '+e.message,false);return;
   }
   closeModal();
   rv3.current=null;rv3.detail=null;rv3.reportId=null;rv3.reports=[];rv3.items=[];
   $('ncArchiveList').innerHTML='';$('ncArchiveCount').textContent='';
   state.book=null;state.entry=null;state.items=[];state.verified=[];state.struck={};state.overlays=[];state.effective=[];state.offset=0;
   try{
     await refresh();await review3Load();
     if(state.books.length)await selectBook(state.books[0].code);
     toast('✓ Новая СК загружена. Архив ИМ очищен.');
   }catch(e){toast('Новая СК сохранена. Обновите окно программы: '+e.message,true)}
 },true);
 $('ncReviewCancel').onclick=()=>{closeModal();openImport();if($('folderPath'))$('folderPath').value=previousPath};
}
function review3ReplaceCollection(){
 const path=$('folderPath')?.value.trim();
 if(!path)return toast('Укажи папку новой СК',true);
 rv3ReplaceConfirm(path,()=>api('/api/replace_collection_folder',{path,confirmation:true}));
}
function rv3ReplaceUpload(file){
 if(!file)return;
 rv3ReplaceConfirm(file.name,async()=>{
   const content=await fileToB64(file);
   return api('/api/replace_collection_upload',{name:file.name,content,confirmation:true});
 });
}
'''
js.write_text(s,encoding='utf-8')
once('static/review3.js','Проверим новый комплект, сделаем резервную копию, затем заменим всю библиотеку. Старые книги и ИМ не переносятся.','Проверим новую СК, сохраним резервную копию и заменим библиотеку. Архив и очередь ИМ будут очищены.')
once('static/index.html','NavCorrections 1.0.8 · Электронная корректура','NavCorrections 1.0.9 · Электронная корректура')
once('installer.iss','#define AppVersion "1.0.8"','#define AppVersion "1.0.9"')
print('PASS: 1.0.9 single confirmation and isolated baseline replacement')
