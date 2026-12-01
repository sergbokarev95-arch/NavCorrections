"""1.0.11: persist UI theme outside SQLite, include it in manual save, restore on boot."""
from pathlib import Path
root=Path(__file__).resolve().parent

def once(name,old,new):
    p=root/name
    s=p.read_text(encoding='utf-8')
    n=s.count(old)
    if n!=1:raise RuntimeError(f'{name}: patch mismatch: {old[:90]!r} ({n})')
    p.write_text(s.replace(old,new),encoding='utf-8')

once('app.py','def save_snapshot():',"""def read_theme():
    # Keep UI settings independent of the replaceable correction database.
    try:
        theme=json.loads((lib.DATA/'theme.json').read_text(encoding='utf-8')).get('theme')
        if theme in ('light','dark'):return theme
    except (OSError,ValueError,TypeError,AttributeError):pass
    return 'light'

def write_theme(theme):
    if theme not in ('light','dark'):raise ValueError('Неизвестная тема')
    path=lib.DATA/'theme.json'
    fd,name=tempfile.mkstemp(prefix='theme_',suffix='.tmp',dir=lib.DATA)
    try:
        with os.fdopen(fd,'w',encoding='utf-8') as f:
            json.dump({'theme':theme},f,ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(name,path)
    finally:
        if os.path.exists(name):os.unlink(name)
    return {'theme':theme}

def save_snapshot():""")
once('app.py',"                z.write(db_copy,'data/library.sqlite3')","                z.write(db_copy,'data/library.sqlite3')\n                z.writestr('data/theme.json',json.dumps({'theme':read_theme()}))")
once('app.py',"            if path=='/api/save_status':return self.send_json(last_manual_save())","            if path=='/api/theme':return self.send_json({'theme':read_theme()})\n            if path=='/api/save_status':return self.send_json(last_manual_save())")
once('app.py',"            if u.path=='/api/save_snapshot':return self.send_json(save_snapshot())","""            if u.path=='/api/theme':return self.send_json(write_theme(payload.get('theme')))
            if u.path=='/api/save_snapshot':
                if 'theme' in payload:write_theme(payload['theme'])
                return self.send_json(save_snapshot())""")
once('static/index.html',"function toggleTheme(){document.body.classList.toggle('dark')}","""let ncThemeTouched=false;
let ncThemeQueue=Promise.resolve();
function ncCurrentTheme(){return document.body.classList.contains('dark')?'dark':'light'}
function ncApplyTheme(theme){document.body.classList.toggle('dark',theme==='dark')}
function ncQueueThemeAction(action){
 const pending=ncThemeQueue.then(action);
 ncThemeQueue=pending.catch(()=>{});
 return pending;
}
function toggleTheme(){
 ncThemeTouched=true;
 ncApplyTheme(ncCurrentTheme()==='dark'?'light':'dark');
 const theme=ncCurrentTheme();
 return ncQueueThemeAction(()=>api('/api/theme',{theme})).catch(e=>toast('Не удалось сохранить тему: '+e.message,true));
}
async function ncRestoreTheme(){
 try{
   const r=await api('/api/theme');
   if(!ncThemeTouched)ncApplyTheme(r.theme);
 }catch(e){toast('Не удалось загрузить тему: '+e.message,true)}
}""")
once('static/index.html',"let result=await api('/api/save_snapshot',{});","const theme=ncCurrentTheme();let result=await ncQueueThemeAction(()=>api('/api/save_snapshot',{theme}));")
once('static/index.html',"async function boot(){try{let m=await api('/api/save_status');","async function boot(){try{await ncRestoreTheme();let m=await api('/api/save_status');")
once('static/index.html','NavCorrections 1.0.10 · Электронная корректура','NavCorrections 1.0.11 · Электронная корректура')
once('installer.iss','#define AppVersion "1.0.10"','#define AppVersion "1.0.11"')
# Also verify theme persistence inside the packaged executable's normal isolated self-test.
once('release_launcher.py',"    library.init()\n    assert fitz.Document is not None and Document is not None","""    library.init()
    prior=app.read_theme()
    try:
        for mode in ('dark','light'):
            assert app.write_theme(mode)=={'theme':mode}
            assert app.read_theme()==mode
    finally:
        app.write_theme(prior)
    assert fitz.Document is not None and Document is not None""")
print('PASS: 1.0.11 theme persistence patch')
