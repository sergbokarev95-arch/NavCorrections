"""Precise cropped original IM notice for review and printing (without PDF mutation)."""
from __future__ import annotations
import csv, hashlib, io, os, re, subprocess, tempfile
from pathlib import Path
import fitz

CACHE_VERSION = 'v8-cropped-heading'

def _notice_headers(tsv, page_width):
    lines = {}
    for row in csv.DictReader(io.StringIO(tsv), delimiter='\t'):
        if row.get('level') != '5' or not row.get('text', '').strip():
            continue
        try:
            x,y,w,h=(int(row[k]) for k in ('left','top','width','height'))
        except (TypeError,ValueError,KeyError):
            continue
        key=(row.get('block_num'),row.get('par_num'),row.get('line_num'))
        lines.setdefault(key,[]).append((row['text'].strip(),x,y,w,h))
    headers=[]
    for words in lines.values():
        words.sort(key=lambda w:w[1])
        line=' '.join(w[0] for w in words)
        match=re.match(r'^\s*(\d{4,5})\s+[КKкk][нHh][иuIі][гrg][аa]?\b',line,re.I)
        if match:
            number=match.group(1)
        else:
            if len(words)<3 or not re.fullmatch(r'\d{4,5}',words[0][0]):continue
            nearby=''.join(w[0] for w in words[1:4]).lower()
            if not (nearby.startswith('книг') or nearby.startswith('khur') or nearby.startswith('кнпг')):continue
            number=words[0][0]
        if words[0][1]>page_width*.45:continue
        headers.append((number,min(w[2] for w in words)))
    return sorted(set(headers),key=lambda item:item[1])

def render_notice_fragment(pdf_path,page_number,notice,tesseract='tesseract',zoom=1.7,cache_dir=None):
    pdf_path=Path(pdf_path)
    code=str(notice).split('/')[0]
    if not re.fullmatch(r'\d{4,5}',code):raise ValueError('Некорректный номер ИМ')
    stamp=f'{pdf_path.resolve()}|{pdf_path.stat().st_size}|{pdf_path.stat().st_mtime_ns}|{page_number}|{code}|{CACHE_VERSION}'
    key=hashlib.sha256(stamp.encode()).hexdigest()
    cached=Path(cache_dir)/(key+'.png') if cache_dir else None
    if cached and cached.is_file():return cached.read_bytes()
    with fitz.open(pdf_path) as doc:
        if not 1<=int(page_number)<=len(doc):raise ValueError('Страница вне PDF')
        page=doc[page_number-1]
        zoom_ocr=1.8
        pix=page.get_pixmap(matrix=fitz.Matrix(zoom_ocr,zoom_ocr),alpha=False)
        width,height=pix.width,pix.height
        with tempfile.TemporaryDirectory(prefix='ncevidence_') as folder:
            path=Path(folder)/'ocr.png'
            pix.save(str(path))
            del pix
            flags=getattr(subprocess,'CREATE_NO_WINDOW',0) if os.name=='nt' else 0
            result=subprocess.run([str(tesseract),str(path),'stdout','-l','rus+eng','--psm','3','tsv'],
                capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=45,
                env={**os.environ,'OMP_THREAD_LIMIT':'1'},creationflags=flags)
        if result.returncode:raise RuntimeError('OCR не смог определить границы извещения')
        headers=_notice_headers(result.stdout,width)
        matches=[i for i,(num,y) in enumerate(headers) if num==code]
        if len(matches)!=1:
            raise RuntimeError(f'Не удалось выделить ИМ {code}. Откройте полную страницу отдельно.')
        i=matches[0]
        y_top=headers[i][1]
        y_bottom=headers[i+1][1] if i+1<len(headers) else height-22
        y0=max(0,(y_top-14)/zoom_ocr)
        y1=min(page.rect.height,(y_bottom-8)/zoom_ocr)
        if y1-y0<24:raise RuntimeError('Недостаточная высота фрагмента ИМ')
        clip=fitz.Rect(12,y0,page.rect.width-12,y1)
        out=page.get_pixmap(matrix=fitz.Matrix(min(float(zoom),2),min(float(zoom),2)),clip=clip,alpha=False).tobytes('png')
    if cached:
        cached.parent.mkdir(parents=True,exist_ok=True)
        temp=cached.with_suffix('.tmp')
        temp.write_bytes(out)
        temp.replace(cached)
    return out
