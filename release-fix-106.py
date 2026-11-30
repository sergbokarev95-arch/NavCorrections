"""NavCorrections 1.0.6 fixes on top of validated 1.0.5 stable baseline."""
from pathlib import Path
root=Path(__file__).resolve().parent

def once(name, old, new):
    p=root/name
    src=p.read_text(encoding='utf8')
    hits=src.count(old)
    if hits!=1: raise RuntimeError(f'{name}: expected exactly once, got {hits}: {old[:80]}')
    p.write_text(src.replace(old,new),encoding='utf8')

js='static/review3.js'
once(js,"let mode=d?.render_mode||'text',op=d?.operation||'';","let mode=d?.render_mode||'source',op=d?.operation||'';")
once(js," if(!confirm(`Сохранить проверенное ИМ ${n.notice} для книги ${n.book_code}?\\nИсходники останутся без изменений.`))return;\n",'')
once(js,"  let previousId=rv3.current;await review3Load(rv3.reportId);","  toast('✓ Сохранено');\n  await review3Load(rv3.reportId);")
once(js,"<strong>${rv3ArchiveLabel(r)}</strong><small>${esc(r.source_name)} · ${esc(r.imported_at?.slice(0,10)||'')}</small>","<strong>${esc(r.source_name||'Выпуск ИМ')}</strong><small>${rv3ArchiveLabel(r)} · ${esc(r.imported_at?.slice(0,10)||'')}</small>")
once(js,"${rv3ArchiveLabel(r)} · ${r.reviewed}/${r.total}","${esc(r.source_name||'Выпуск ИМ')} · ${rv3ArchiveLabel(r)} · ${r.reviewed}/${r.total}")
once(js,"<b>ИМ ${esc(n.notice)}</b><small>Книга ${esc(n.book_code)} · PDF стр. ${n.source_page}</small>","<span class=\"rv3-q-notice\">ИМ ${esc(n.notice)}</span><small>Книга <strong>${esc(n.book_code)}</strong> · PDF стр. ${n.source_page}</small>")
once(js,"<div style=\"font-weight:750\">ИМ ${esc(n.notice)} · ${esc(n.book_code)}</div>","<div class=\"rv3-edit-title\">ИМ ${esc(n.notice)} · Книга <strong>${esc(n.book_code)}</strong></div>")
app='app.py'
once(app,"            for d in related:print_notice(d,ambiguous=(d in by_page.get(r['id'],[])))\n            if full and not history:continue","            if full and not history:\n                for d in related:print_notice(d,ambiguous=(d in by_page.get(r['id'],[])))\n                continue")
once(app,"            out.append('</section>')\n            for m in add_by_target.get(r['id'],[]):","            out.append('</section>')\n            for d in related:print_notice(d,ambiguous=(d in by_page.get(r['id'],[])))\n            for m in add_by_target.get(r['id'],[]):")
once(app,"            candidate=next((r for r in rows if page is not None and r['book_page']==page),None)","            same_page=[r for r in rows if page is not None and r['book_page']==page]\n            line=d.get('book_line')\n            candidate=(min(same_page,key=lambda r:(0 if line is not None and r.get('book_line') is not None else 1, abs(int(r['book_line'])-int(line)) if line is not None and r.get('book_line') is not None else r['pos'])) if same_page else None)")
html='static/index.html'
style='''
/* 1.0.6: neutral notice labels, only book code bold. */
.review3-qitem .rv3-q-notice{font-weight:400;color:var(--text)}
.review3-qitem small{color:var(--text);font-weight:400}
.review3-qitem small strong{font-weight:750;color:var(--text)}
.rv3-edit-title{font-weight:400;color:var(--text)}
.rv3-edit-title strong{font-weight:750}
.nc-archive-row strong{color:var(--text);font-weight:750}
.nc-archive-row small{color:var(--muted);font-weight:400}
'''
once(html,'</style>\n</head>',style+'</style>\n</head>')
once(html,'NavCorrections 1.0.5 · Электронная корректура','NavCorrections 1.0.6 · Электронная корректура')
iss='installer.iss'
once(iss,'#define AppVersion "1.0.5"','#define AppVersion "1.0.6"')
once(iss,'DisableProgramGroupPage=yes','DisableProgramGroupPage=yes\nCloseApplications=force\nRestartApplications=no\nUsePreviousAppDir=yes\nUsePreviousTasks=yes\nSetupMutex=NavCorrectionsSetupMutex')
with (root/'requirements-build.txt').open('a',encoding='utf8') as req: req.write('\nPillow==11.3.0\n')
(root/'make_icon.py').write_text('''from PIL import Image, ImageDraw
from pathlib import Path
root=Path(__file__).resolve().parent
icons=[]
for side in (16,24,32,48,64,128,256):
    factor=4
    S=side*factor
    im=Image.new('RGBA',(S,S),(0,0,0,0))
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,S-1,S-1),radius=round(.23*S),fill=(60,114,212,255))
    cx=S/2;cy=S/2;span=.205*S
    pts=[(cx,cy-span),(cx+span,cy),(cx,cy+span),(cx-span,cy)]
    d.line(pts+[pts[0]],fill=(240,247,255,255),width=max(2,round(.055*S)),joint='curve')
    im=im.resize((side,side),Image.Resampling.LANCZOS)
    icons.append(im)
icons[-1].save(root/'navcorrections.ico',format='ICO',sizes=[(s,s) for s in (16,24,32,48,64,128,256)])
print('Created icon in app-header style')
''',encoding='utf8')
ps='build_windows.ps1'
once(ps,'py -3.12 -m PyInstaller --noconfirm --clean --onedir --windowed --name NavCorrections','py -3.12 make_icon.py\nif ($LASTEXITCODE -ne 0) { throw "Icon build failed" }\npy -3.12 -m PyInstaller --noconfirm --clean --onedir --windowed --icon navcorrections.ico --name NavCorrections')
once(iss,'UninstallDisplayIcon={app}\\NavCorrections.exe','UninstallDisplayIcon={app}\\NavCorrections.exe\nSetupIconFile=navcorrections.ico')
print('PASS: 1.0.6 patch applied')
