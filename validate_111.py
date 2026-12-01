"""Exercise real local HTTP handlers and persistence in fresh Python processes."""
import os,sys,subprocess,tempfile,json,zipfile,threading,urllib.request,urllib.error
from pathlib import Path

if len(sys.argv)==1:
    with tempfile.TemporaryDirectory(prefix='nc111_') as tmp:
        base=Path(tmp)
        env=dict(os.environ,NAVCORRECTIONS_DATA_DIR=str(base/'data'),NAVCORRECTIONS_SAVES_DIR=str(base/'SAVES'))
        for step in ('dark','light','check'):
            subprocess.run([sys.executable,__file__,step],env=env,check=True,timeout=60)
else:
    import app,library as lib
    lib.init()
    server=app.ThreadingHTTPServer(('127.0.0.1',0),app.Handler)
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    base='http://127.0.0.1:'+str(server.server_port)
    def call(path,payload=None):
        data=json.dumps(payload).encode() if payload is not None else None
        req=urllib.request.Request(base+path,data=data,headers={'Content-Type':'application/json'})
        with urllib.request.urlopen(req,timeout=20) as r:return json.load(r)
    try:
        mode=sys.argv[1]
        if mode=='dark':
            assert call('/api/theme')=={'theme':'light'}
            assert call('/api/theme',{'theme':'dark'})=={'theme':'dark'}
            info=call('/api/save_snapshot',{'theme':'dark'})
            with zipfile.ZipFile(Path(info['folder'])/info['filename']) as z:
                assert json.loads(z.read('data/theme.json'))=={'theme':'dark'}
                assert z.testzip() is None
            try:call('/api/theme',{'theme':'invalid'})
            except urllib.error.HTTPError as e:assert e.code==400
            else:raise AssertionError('Invalid theme accepted')
            assert call('/api/theme')=={'theme':'dark'}
        elif mode=='light':
            assert call('/api/theme')=={'theme':'dark'},'Dark theme lost after restart'
            info=call('/api/save_snapshot',{'theme':'light'})
            with zipfile.ZipFile(Path(info['folder'])/info['filename']) as z:
                assert json.loads(z.read('data/theme.json'))=={'theme':'light'}
            assert call('/api/theme')=={'theme':'light'}
            from docx import Document
            import collection3
            folder=lib.DATA.parent/'new_sk';folder.mkdir()
            d=Document();d.add_paragraph('Сводная корректура к лоции изд. 2023 г.');d.add_paragraph('Стр. 5. Строка 2. Test');d.save(folder/'1987.3.docx')
            collection3.replace_with_folder(None,folder)
            assert call('/api/theme')=={'theme':'light'},'Theme lost on SK replacement'
        else:
            assert call('/api/theme')=={'theme':'light'},'Light theme lost after restart'
        print('PASS: theme HTTP persistence / snapshot / restart / SK replacement:',mode)
    finally:
        server.shutdown();thread.join();server.server_close()
