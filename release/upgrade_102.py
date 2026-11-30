"""Patch source snapshot from 1.0.1 to isolated release candidate 1.0.2."""
from pathlib import Path
import shutil, re

base=Path(__file__).resolve().parent.parent
src=base/'release'/'sourceview_precise.py'
if not src.is_file(): raise RuntimeError('Missing precise PDF source crop module')
shutil.copyfile(src,base/'sourceview.py')

def replace_once(name,old,new):
    p=base/name
    txt=p.read_text('utf-8')
    if txt.count(old)!=1:
        raise RuntimeError(f'{name}: expected one occurrence of {old[:50]!r}, got {txt.count(old)}')
    p.write_text(txt.replace(old,new),'utf-8')

replace_once('app.py',"""def choose_port():
    for port in range(8765,8790):
        try: return ThreadingHTTPServer(('127.0.0.1',port),Handler)
        except OSError:continue
    raise RuntimeError('Не удалось открыть локальный порт (8765–8789).')""","""def choose_port():
    # Release deliberately runs on its own port, independent from 3.0.x beta
    # (which used 8765+) and from the old 1.0.1 release.
    port=int(os.environ.get('NAVCORRECTIONS_PORT','8965'))
    try:
        return ThreadingHTTPServer(('127.0.0.1',port),Handler)
    except OSError as exc:
        raise RuntimeError(f'Порт {port} занят. Вероятно, NavCorrections 1.0.2 уже запущена. Откройте http://127.0.0.1:{port}/') from exc""")
replace_once('static/index.html',
 'NavCorrections 1.0.1 · Электронная корректура',
 'NavCorrections 1.0.2 · Электронная корректура')
replace_once('installer.iss',
 '#define AppVersion "1.0.1"',
 '#define AppVersion "1.0.2"')
print('Applied 1.0.2: deterministic PDF crop and isolated port 8965')
