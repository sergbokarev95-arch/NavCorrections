from pathlib import Path
root=Path(__file__).resolve().parent
def patch(fn, pairs):
    p=root/fn
    s=p.read_text(encoding='utf-8')
    for old,new in pairs:
        if old not in s: raise RuntimeError(f'Patch mismatch in {fn}: {old[:75]}')
        s=s.replace(old,new)
    p.write_text(s,encoding='utf-8')

(root/'ocr_subprocess.py').write_text('''"""Silent OCR process launches on Windows."""
import os, subprocess
def run_hidden(*a,**kw):
    if os.name=='nt':
        kw['creationflags']=kw.get('creationflags',0)|getattr(subprocess,'CREATE_NO_WINDOW',0x08000000)
    return subprocess.run(*a,**kw)
''',encoding='utf-8')
for fn in ('sourceview.py','engine.py','fieldreview.py'):
    patch(fn,[
        ('from __future__ import annotations\n','from __future__ import annotations\nfrom ocr_subprocess import run_hidden\n'),
        ('subprocess.run(', 'run_hidden(')
    ])
patch('release_launcher.py',[
    ('from subprocess import run\n','from ocr_subprocess import run_hidden as run\n'),
    ('from subprocess import run as _run\n','from ocr_subprocess import run_hidden as _run\n')
])
patch('app.py',[
    ('import base64, html, io, json, os, re, shutil, socket, subprocess, sys, tempfile, threading, time, traceback, urllib.parse, webbrowser, zipfile',
     'import base64, html, io, json, os, re, shutil, socket, subprocess, sys, tempfile, threading, time, traceback, urllib.parse, webbrowser, zipfile\nfrom ocr_subprocess import run_hidden'),
    ('subprocess.run(','run_hidden(')
])
patch('sourceview.py',[
    ("'|v4'","'|v5'"),
    ('''            for words in lines.values():
                if not any(re.match(r'^[КKкk]ниг',v[0],re.I) for v in words):continue
                for val,x,y,w,h in words:
                    n=re.sub(r'[^0-9]','',val)
                    if len(n)==4 and 4500<=int(n)<=9999 and x<width*.42:
                        headers.append((n,y))''',
     '''            for words in lines.values():
                words=sorted(words,key=lambda w:w[1])
                for i,(val,x,y,w,h) in enumerate(words):
                    n=val.strip().strip('.,:;')
                    if not re.fullmatch(r'\d{4,5}',n):continue
                    if not (4000<=int(n)<=99999 and width*.055<x<width*.31):continue
                    following=' '.join(w[0] for w in words[i+1:i+5]).lower()
                    if ('книг' in following or 'knig' in following or len(words)<=12):
                        headers.append((n,y))''')
])
p=root/'static/review3.js'
s=p.read_text(encoding='utf-8')
old="let mode=d?.render_mode||'text',op=d?.operation||'';"
if old not in s:raise RuntimeError('mode default changed')
s=s.replace(old,"let mode=d?.render_mode||'source',op=d?.operation||'';")
lines=s.splitlines(keepends=True)
lines=[line for line in lines if not ('if(!confirm(' in line and 'Сохранить проверенное ИМ' in line)]
s=''.join(lines)
old='  let previousId=rv3.current;await review3Load(rv3.reportId);'
if old not in s:raise RuntimeError('save handler changed')
s=s.replace(old,"  toast('✓ Сохранено');\n  await review3Load(rv3.reportId);")
p.write_text(s,encoding='utf-8')
patch('static/index.html',[
    ('NavCorrections 3.0.7 · Электронная корректура','NavCorrections 1.0.1 · Электронная корректура')
])
patch('installer.iss',[
    ('#define AppVersion "1.0.0"','#define AppVersion "1.0.1"')
])
print('Hotfix applied')
