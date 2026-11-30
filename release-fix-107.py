"""1.0.7: review completion, centered notices, archive deletion and explicit Windows icon."""
from pathlib import Path
root=Path(__file__).resolve().parent

def once(name,old,new):
    p=root/name
    s=p.read_text(encoding='utf-8')
    n=s.count(old)
    if n!=1:raise RuntimeError(f'{name}: expected 1 match, got {n}: {old[:100]!r}')
    p.write_text(s.replace(old,new),encoding='utf-8')

def replace_line(name,needle,new):
    p=root/name
    s=p.read_text(encoding='utf-8')
    lines=s.splitlines(keepends=True)
    hits=[i for i,x in enumerate(lines) if needle in x]
    if len(hits)!=1:raise RuntimeError(f'{name}: expected one line: {needle}: {hits}')
    lines[hits[0]]=new+'\n'
    p.write_text(''.join(lines),encoding='utf-8')

js='static/review3.js'
replace_line(js,'id="rv3Checked"','')
replace_line(js,"let checked=$('rv3Checked').checked",'')
once(js,"  toast('✓ Сохранено');\n  await review3Load(rv3.reportId);", "  await review3Load(rv3.reportId);")
once(js,"  if(next)await review3Select(next.id);\n  else toast('Все доступные ИМ проверены. Можно завершить выпуск.');",
"""  if(next){await review3Select(next.id);toast('✓ Сохранено');}
  else if(!$('review3Finish').disabled){$('toastRoot').innerHTML='';review3Finish();}
  else toast('✓ Сохранено');""")
once(js,"async function review3Finish(){\n const item=rv3.reports.find(x=>x.id===rv3.reportId);if(!item)return;\n if(!confirm('Все извещения проверены?\\nПосле завершения они станут действующей корректурой в библиотеке и печати.'))return;",
"""function rv3Confirm(title,body,primary,secondary,action,danger=false){
 const root=$('modalRoot');
 root.innerHTML='<div class="modal-wrap"><div class="modal nc-review-confirm" role="dialog" aria-modal="true" aria-labelledby="ncReviewConfirmTitle"><h2 id="ncReviewConfirmTitle">'+esc(title)+'</h2><p>'+esc(body)+'</p><div class="nc-review-confirm-actions"><button class="btn" id="ncReviewCancel" type="button">'+esc(secondary)+'</button><button class="btn '+(danger?'nc-delete-confirm':'primary')+'" id="ncReviewAccept" type="button">'+esc(primary)+'</button></div></div></div>';
 $('ncReviewCancel').onclick=closeModal;
 $('ncReviewAccept').onclick=async function(){
   this.disabled=true;$('ncReviewCancel').disabled=true;
   try{await action()}finally{
     if($('ncReviewAccept'))$('ncReviewAccept').disabled=false;
     if($('ncReviewCancel'))$('ncReviewCancel').disabled=false;
   }
 };
 $('ncReviewCancel').focus();
}
function review3Finish(){
 const item=rv3.reports.find(x=>x.id===rv3.reportId);
 if(!item||$('review3Finish').disabled)return;
 rv3Confirm('Завершить проверку выпуска?','Все ИМ проверены. После завершения они войдут в действующую корректуру библиотеки и печати. Можно продолжить просмотр и завершить выпуск позже.','Завершить','Продолжить проверку',()=>rv3CommitFinish(item.id));
}
async function rv3CommitFinish(reportId){
 const item=rv3.reports.find(x=>x.id===reportId);
 if(!item||rv3.reportId!==reportId)return;""")
once(js,"  let result=await api('/api/review_finish',{report_id:item.id});",
"""  let result=await api('/api/review_finish',{report_id:item.id});
  closeModal();""")
once(js," if(!confirm('Открыть этот завершённый выпуск на повторную проверку? До нового завершения его дополнения перестанут считаться действующими.'))return;\n try{let id=rv3.reportId;await api('/api/review_reopen',{report_id:id});await review3Load(id);await refresh();if(state.book)await loadBook()}catch(e){toast(e.message,true)}",
""" const id=rv3.reportId;
 rv3Confirm('Открыть выпуск повторно?','До нового завершения ИМ этого выпуска перестанут считаться действующей корректурой.','Открыть','Отмена',async()=>{
   try{await api('/api/review_reopen',{report_id:id});closeModal();await review3Load(id);await refresh();if(state.book)await loadBook()}catch(e){toast(e.message,true)}
 });""")
replace_line(js,"$('ncArchiveList').innerHTML=completed.length?",
""" $('ncArchiveList').innerHTML=completed.length?completed.map(r=>'<div class="nc-archive-row"><button type="button" class="nc-archive-open" onclick="review3Load('+Number(r.id)+',true)"><span><strong>'+esc(r.source_name||'Выпуск ИМ')+'</strong><small>'+rv3ArchiveLabel(r)+' · '+esc(r.imported_at?.slice(0,10)||'')+'</small></span></button><div class="nc-archive-actions"><span class="nc-archive-state">✓ Проверено '+Number(r.committed)+'/'+Number(r.total)+'</span><button type="button" class="btn iconbtn nc-archive-delete" title="Удалить выпуск" aria-label="Удалить выпуск '+esc(r.source_name)+'" onclick="rv3DeleteReport('+Number(r.id)+')"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 6h18M8 6V4h8v2M6 6l1 14h10l1-14M10 10v6M14 10v6"/></svg></button></div></div>').join(''):'<p class="secondary">В архиве пока нет завершённых выпусков.</p>';""")
once(js,"async function rv3BackToInbox(){await review3Load()}",
"""function rv3DeleteReport(id){
 const item=rv3.reports.find(r=>r.id===id);
 if(!item)return;
 rv3Confirm('Удалить выпуск ИМ?','Выпуск '+item.source_name+' и его корректуры будут удалены из библиотеки. Перед удалением будет сохранена резервная копия базы; исходные PDF останутся на диске.','Удалить','Отмена',async()=>{
   try{
     await api('/api/review_delete',{report_id:id,confirmation:true});
     closeModal();
     rv3.current=null;rv3.detail=null;rv3.reportId=null;
     await review3Load();await refresh();if(state.book)await loadBook();
     rv3OpenArchive();toast('✓ Выпуск удалён');
   }catch(e){toast('Не удалось удалить выпуск: '+e.message,true)}
 },true);
}
async function rv3BackToInbox(){await review3Load()}""")
# Nearest row for a page; if not anchored on the current view, retain in top list.
once(js,"  if(index<0&&note.book_page!=null)index=state.items.findIndex(x=>Number(x.book_page)===Number(note.book_page));",
"""  if(index<0&&note.book_page!=null){
   const same=state.items.map((x,i)=>({x,i})).filter(v=>v.x.book_page!=null&&Number(v.x.book_page)===Number(note.book_page));
   if(note.book_line!=null) same.sort((a,b)=>(a.x.book_line==null?Infinity:Math.abs(Number(a.x.book_line)-Number(note.book_line)))-(b.x.book_line==null?Infinity:Math.abs(Number(b.x.book_line)-Number(note.book_line)))||a.i-b.i);
   if(same.length)index=same[0].i;
  }""")
once(js,"Остальные проверенные ИМ · ","Проверенные ИМ без привязки на этой странице · ")
# The original source and data validation stay unchanged.
app='app.py'
once(app,"        for d in unplaced:print_notice(d,ambiguous=True)\n        if unplaced:out.append('<div class=\"meta\">Извещения без однозначной позиции показаны в конце соответствующей книги; ни одно проверенное ИМ не потеряно.</div>')\n",'')
once(app,"        for r in rows:\n            if r['kind']=='text'",
"""        if unplaced:
            out.append('<div class="meta">Извещения без однозначной позиции показаны в начале выбранной корректуры. Точное место сверяйте с оригиналом ИМ.</div>')
            for d in unplaced:print_notice(d,ambiguous=True)
        for r in rows:
            if r['kind']=='text'""")
once(app,"Точное место внутри страницы не задано. Извещение расположено рядом с найденной страницей для проверки.","Точное место не задано. Сверяйте позицию по оригиналу ИМ.")
once(app,"            if u.path=='/api/review_reopen':",
"""            if u.path=='/api/review_delete':
                if payload.get('confirmation') is not True:raise ValueError('Подтвердите удаление выпуска')
                with lib.db() as c:return self.send_json(review3.delete_report(c,int(payload['report_id']),lib.DB_PATH))
            if u.path=='/api/review_reopen':""")
# Remove only report-scoped rows, never the base library or originals. Keep the PDF for restoration.
py='review3.py'
once(py,"def committed(c,book_id,version=None):",
"""def delete_report(c,report_id,db_path):
    import sqlite3, uuid
    rid=int(report_id)
    schema(c)
    backup_dir=Path(db_path).parent/'BACKUPS'
    backup_dir.mkdir(parents=True,exist_ok=True)
    backup=backup_dir/('before_report_delete_'+str(rid)+'_'+uuid.uuid4().hex+'.sqlite3')
    temp=backup.with_suffix('.tmp')
    try:
        c.execute('BEGIN IMMEDIATE')
        if not c.execute('SELECT 1 FROM reports WHERE id=?',(rid,)).fetchone():
            raise ValueError('Выпуск не найден')
        # WAL: separate read connection makes a consistent pre-delete backup
        # while the primary connection reserves the write lock.
        src=sqlite3.connect(str(db_path),timeout=30)
        dst=sqlite3.connect(str(temp))
        try:
            src.backup(dst)
            if dst.execute('PRAGMA integrity_check').fetchone()[0]!='ok':
                raise RuntimeError('Не удалось проверить резервную копию базы')
        finally:
            dst.close()
            src.close()
        temp.replace(backup)
        sub='SELECT id FROM notices WHERE report_id=?'
        c.execute('DELETE FROM im_cancellation_history WHERE cancellation_id IN (SELECT id FROM im_cancellations WHERE notice_id IN ('+sub+'))',(rid,))
        for table in ('review3_decisions','overlays','field_changes','im_cancellations','effective_amendments','notice_links'):
            c.execute('DELETE FROM '+table+' WHERE notice_id IN ('+sub+')',(rid,))
        c.execute('DELETE FROM review3_reports WHERE report_id=?',(rid,))
        c.execute('DELETE FROM notices WHERE report_id=?',(rid,))
        c.execute('DELETE FROM reports WHERE id=?',(rid,))
        c.commit()
        return {'deleted':True,'report_id':rid,'backup':str(backup)}
    except Exception:
        c.rollback()
        raise
    finally:
        if temp.exists():temp.unlink()


def committed(c,book_id,version=None):""")
html='static/index.html'
once(html,'NavCorrections 1.0.6 · Электронная корректура','NavCorrections 1.0.7 · Электронная корректура')
once(html,'</title>','</title>\n<link rel="icon" type="image/png" href="/static/navcorrections-107.png">')
once(html,'</style>\n</head>',"""
/* 1.0.7: application-native review dialogs and centered transient messages. */
.toast{right:auto;bottom:auto;left:50%;top:50%;transform:translate(-50%,-50%);width:max-content;max-width:min(460px,90vw);text-align:center;pointer-events:none}
.nc-review-confirm{max-width:490px;text-align:center}
.nc-review-confirm p{line-height:1.6;color:var(--muted)}
.nc-review-confirm-actions{display:flex;gap:10px;justify-content:center;margin-top:22px;flex-wrap:wrap}
.nc-archive-open{flex:1;min-width:0;display:block;border:0;background:transparent;color:var(--text);text-align:left;padding:0;overflow-wrap:anywhere}
.nc-archive-actions{display:flex;align-items:center;gap:14px;flex-shrink:0}
.nc-archive-delete,.nc-delete-confirm{color:var(--danger)}
.nc-delete-confirm{border:1px solid var(--danger)}
.nc-archive-delete{display:grid;place-items:center}
</style>
</head>""")
once(html,"function toast(msg,error=false){let root=$('toastRoot');root.innerHTML='<div class=\"toast\" style=\"'+(error?'background:#a52b40':'')+'\">'+esc(msg)+'</div>';setTimeout(()=>root.innerHTML='',6000)}",
"""let ncToastTimer;
function toast(msg,error=false){let root=$('toastRoot');clearTimeout(ncToastTimer);root.innerHTML='<div role="'+(error?'alert':'status')+'" class="toast" style="'+(error?'background:#a52b40':'')+'">'+esc(msg)+'</div>';ncToastTimer=setTimeout(()=>root.innerHTML='',error?6000:2200)}""")
# Windows shortcut must reference a dedicated, versioned icon file, not a cached EXE resource.
iss='installer.iss'
once(iss,'#define AppVersion "1.0.6"','#define AppVersion "1.0.7"')
once(iss,'UninstallDisplayIcon={app}\\NavCorrections.exe','UninstallDisplayIcon={app}\\NavCorrections-107.ico')
once(iss,'Name: "{autoprograms}\\NavCorrections"; Filename: "{app}\\NavCorrections.exe"','Name: "{autoprograms}\\NavCorrections"; Filename: "{app}\\NavCorrections.exe"; IconFilename: "{app}\\NavCorrections-107.ico"')
once(iss,'Name: "{autodesktop}\\NavCorrections"; Filename: "{app}\\NavCorrections.exe"; Tasks: desktopicon','Name: "{autodesktop}\\NavCorrections"; Filename: "{app}\\NavCorrections.exe"; IconFilename: "{app}\\NavCorrections-107.ico"; Check: ShouldCreateDesktopIcon')
once(iss,'[Code]\n','[Code]\nfunction ShouldCreateDesktopIcon: Boolean;\nbegin\n  Result := WizardIsTaskSelected('+"'desktopicon'"+') or FileExists(ExpandConstant('+"'{autodesktop}\\NavCorrections.lnk'"+'));\nend;\n')
once('make_icon.py',"print('Created icon in app-header style')",
"""icons[-1].save(root/'static'/'navcorrections-107.png',format='PNG')
with Image.open(root/'navcorrections.ico') as check:
    assert {(16,16),(32,32),(256,256)}.issubset(check.ico.sizes())
print('Created and checked app-header icon')""")
once('build_windows.ps1',"if ($LASTEXITCODE -ne 0) { throw \"PyInstaller failed\" }",
"""if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed" }
Copy-Item -LiteralPath 'navcorrections.ico' -Destination 'dist\\NavCorrections\\NavCorrections-107.ico' -Force
if (!(Test-Path 'dist\\NavCorrections\\NavCorrections-107.ico')) { throw 'Shortcut icon missing' }""")
print('PASS: 1.0.7 patch applied')
