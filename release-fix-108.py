"""1.0.8: remove issue-specific IM numbering restriction; never silently display an invalid crop."""
from pathlib import Path
root=Path(__file__).resolve().parent

def once(name,old,new):
    p=root/name
    s=p.read_text(encoding='utf-8')
    n=s.count(old)
    if n!=1:raise RuntimeError(f'{name}: expected 1 match, got {n}: {old[:100]!r}')
    p.write_text(s.replace(old,new),encoding='utf-8')

# Keep the stable crop geometry and the OCR settings verified by 1.0.7.
# A header is a number preceding "Книга", not the book number after it.
once('sourceview.py',"if not re.fullmatch(r'\\d{4,5}',code):code=''","if not re.fullmatch(r'\\d{1,5}',code):code=''")
once('sourceview.py',"'|v11'","'|v12-all-notice-numbers'")
once('sourceview.py',"""            for words in lines.values():
                if not any(re.match(r'^[КKкk]ниг',v[0],re.I) for v in words):continue
                for val,x,y,w,h in words:
                    n=re.sub(r'[^0-9]','',val)
                    if len(n)==4 and 4500<=int(n)<=9999 and x<width*.42:
                        headers.append((n,y))""",
"""            for words in lines.values():
                words=sorted(words,key=lambda v:v[1])
                for i,(val,x,y,w,h) in enumerate(words):
                    if i==0 or not re.match(r'^[КKкk]ниг',val,re.I):continue
                    number,nx,ny,nw,nh=words[i-1]
                    n=number.strip('.,:;()')
                    if re.fullmatch(r'\\d{1,5}',n) and nx<width*.42:
                        headers.append((n,min(ny,y)))""")
# Ambiguous matches must not silently choose another notice.
once('sourceview.py',"        target=[y for n,y in headers if n==code]\n        if target:","        target=sorted(set(y for n,y in headers if n==code))\n        if len(target)==1:")
once('engine.py',r"(\d{4})\s+Книга",r"(\d{1,5})\s+Книга")
# Keep the full-page button independent. If the preview cannot be rendered, show
# an explicit warning and a full-page preview, never substitute it as a saved crop.
once('static/review3.js',"function rv3OpenPdfZoom(id){",
"""function rv3SourceUnavailable(img,id){
 if(!img.isConnected)return;
 const box=document.createElement('div');
 box.className='review3-toolbox';
 box.innerHTML='<b>Не удалось выделить отдельное ИМ</b><p class="review3-small">Ниже — вся исходная страница, а не отдельное извещение. Сверьте номер ИМ. Сохранение отдельного PDF-фрагмента недоступно, пока его границы не определены.</p><a class="btn" target="_blank" href="/api/source_page?id='+Number(id)+'">Открыть всю страницу PDF</a>';
 const full=document.createElement('img');full.className='review3-doc';full.alt='Вся исходная страница PDF';full.src='/api/source_page?id='+Number(id);
 full.addEventListener('error',()=>{full.replaceWith(document.createTextNode('Не удалось открыть исходную страницу PDF. Проверьте наличие файла.'))});
 box.appendChild(full);
 img.closest('.review3-source-thumb').replaceWith(box);
}
function rv3OpenPdfZoom(id){""")
once('static/review3.js','src="/api/source_fragment?id=${id}" alt="Оригинальное изображение извещения"','src="/api/source_fragment?id=${id}" onerror="rv3SourceUnavailable(this,${id})" alt="Оригинальное изображение извещения"'.replace(r'${','${'))
# Fail closed on a source-mode save if we cannot reproduce the actual crop.
# Text/table decisions and no-new decisions remain available for manual review.
once('app.py',"""            if u.path=='/api/review_save':
                with lib.db() as c:""",
"""            if u.path=='/api/review_save':
                if payload.get('render_mode')=='source' and payload.get('operation') in ('add','supplement','replace'):
                    nt=lib.report_path(int(payload['notice_id']))
                    if not nt:raise ValueError('Источник не найден')
                    try:
                        sourceview.render_notice_fragment(nt['source_path'],nt['source_page'],nt['notice'],
                            os.environ.get('NAVCORRECTIONS_TESSERACT') or 'tesseract',zoom=1.9,cache_dir=lib.DATA/'fragments')
                    except Exception as exc:
                        raise ValueError('Не удалось выделить отдельное ИМ из PDF. Откройте всю страницу и сверяйте оригинал; выберите проверенный текст или таблицу, либо отложите сохранение.') from exc
                with lib.db() as c:""")
once('static/index.html','NavCorrections 1.0.7 · Электронная корректура','NavCorrections 1.0.8 · Электронная корректура')
once('installer.iss','#define AppVersion "1.0.7"','#define AppVersion "1.0.8"')
print('PASS: 1.0.8 removes fixed notice number range and guards missing source crops')
