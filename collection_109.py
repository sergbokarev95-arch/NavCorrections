"""Safe full SK replacement: stage in a separate process, archive, then atomically replace SQLite contents."""
from __future__ import annotations
import json, os, shutil, sqlite3, subprocess, sys, tempfile, uuid, zipfile
from pathlib import Path
from datetime import datetime
from threading import Lock

_LOCK=Lock()

def _check_database(path, expected=None, empty_reports=False):
    c=sqlite3.connect(path)
    try:
        if c.execute('PRAGMA integrity_check').fetchone()[0]!='ok' or c.execute('PRAGMA foreign_key_check').fetchone():
            raise ValueError('База не прошла проверку целостности')
        books=c.execute('SELECT count(*) FROM books').fetchone()[0]
        entries=c.execute('SELECT count(*) FROM entries').fetchone()[0]
        if expected is not None:
            if books!=expected or not entries or c.execute('SELECT 1 FROM books b WHERE NOT EXISTS (SELECT 1 FROM entries e WHERE e.version_id=b.current_version) LIMIT 1').fetchone():
                raise ValueError('Новая СК содержит неполные или пустые книги')
        if empty_reports:
            for table in ('reports','notices','review3_reports','review3_decisions','overlays','field_changes','im_cancellations','effective_amendments','notice_links'):
                if c.execute('SELECT 1 FROM '+table+' LIMIT 1').fetchone():
                    raise ValueError('Новая СК содержит старые данные ИМ')
        return books,entries
    finally:c.close()

def _archive_old(data):
    backups=data.parent/'BACKUPS'
    backups.mkdir(parents=True,exist_ok=True)
    name='NavCorrections_before_new_SK_'+datetime.now().strftime('%Y%m%d_%H%M%S')+'_'+uuid.uuid4().hex[:8]+'.zip'
    target=backups/name
    partial=target.with_suffix('.tmp')
    try:
        with tempfile.TemporaryDirectory(prefix='nc_dbback_',dir=data.parent) as tmp:
            snapshot=Path(tmp)/'library.sqlite3'
            src=sqlite3.connect(data/'library.sqlite3',timeout=30)
            dst=sqlite3.connect(snapshot)
            try:src.backup(dst)
            finally:dst.close();src.close()
            _check_database(snapshot)
            with zipfile.ZipFile(partial,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
                z.write(snapshot,'data/library.sqlite3')
                for directory in ('originals','pdfs','assets'):
                    for f in (data/directory).rglob('*'):
                        if f.is_file():z.write(f,'data/'+f.relative_to(data).as_posix())
            with zipfile.ZipFile(partial) as z:
                if z.testzip() is not None or 'data/library.sqlite3' not in z.namelist():
                    raise ValueError('Не удалось проверить резервную копию')
        partial.replace(target)
        return target
    finally:
        if partial.exists():partial.unlink()

def stage_worker(folder,result_path):
    """Entrypoint in both source and frozen EXE. The parent sets an isolated data path."""
    import library as lib
    result=lib.import_folder(folder)
    Path(result_path).write_text(json.dumps(result,ensure_ascii=False),encoding='utf-8')
    return 0

def _copy_sources(stage,data):
    # Originals and assets are named by content hash. Never overwrite unequal bytes.
    for directory in ('originals','assets'):
        dest=data/directory
        dest.mkdir(exist_ok=True)
        for f in (stage/directory).iterdir():
            if not f.is_file():continue
            target=dest/f.name
            if target.exists():
                if target.read_bytes()!=f.read_bytes():raise ValueError('Конфликт исходного файла: '+f.name)
            else:
                temp=dest/(f.name+'.'+uuid.uuid4().hex+'.tmp')
                try:
                    shutil.copyfile(f,temp)
                    temp.replace(target)
                finally:
                    if temp.exists():temp.unlink()

def replace_with_folder(root,folder,worker_exe=None):
    import library as lib
    folder=Path(folder).expanduser().resolve()
    if not folder.is_dir():raise ValueError('Папка с новой сводной корректурой не найдена')
    docs=[p for p in folder.rglob('*.docx') if lib.RE_BOOK.match(p.name) and not p.name.startswith('~$')]
    if not docs:raise ValueError('В новой рассылке нет документов с номерами книг')
    if len({p.name.casefold() for p in docs})!=len(docs):raise ValueError('В новой СК повторяются номера книг')
    if not _LOCK.acquire(blocking=False):raise ValueError('Другая замена коллекции ещё выполняется')
    try:
        data=lib.DATA.resolve()
        with tempfile.TemporaryDirectory(prefix='nc_stage_',dir=data.parent) as working:
            stage=Path(working)/'data'
            stage.mkdir()
            result_path=Path(working)/'result.json'
            env=dict(os.environ,NAVCORRECTIONS_DATA_DIR=str(stage),NAVCORRECTIONS_NO_BROWSER='1',PYINSTALLER_RESET_ENVIRONMENT='1')
            if worker_exe or getattr(sys,'frozen',False):
                cmd=[str(worker_exe or sys.executable),'--stage-sk',str(folder),str(result_path)]
            else:
                cmd=[sys.executable,str(Path(__file__).resolve().parent/'release_launcher.py'),'--stage-sk',str(folder),str(result_path)]
            run=subprocess.run(cmd,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                timeout=300,creationflags=(getattr(subprocess,'CREATE_NO_WINDOW',0) if os.name=='nt' else 0))
            if run.returncode or not result_path.is_file():
                raise ValueError('Не удалось подготовить новую СК. Прежняя библиотека не изменена.')
            details=json.loads(result_path.read_text(encoding='utf-8'))
            if details['errors'] or details['added']!=len(docs):
                raise ValueError('Новая коллекция не прошла проверку: '+str(details['errors'][:5]))
            staged_db=stage/'library.sqlite3'
            count,n=_check_database(staged_db,len(docs),True)
            saved=_archive_old(data)
            # Copy immutable content before committing. A failure leaves old DB unchanged.
            _copy_sources(stage,data)
            # SQLite backup API replaces the destination in one transaction. No rename
            # of an open Windows DB or modification of installed program files.
            src=sqlite3.connect(staged_db,timeout=30)
            dst=sqlite3.connect(lib.DB_PATH,timeout=30)
            try:src.backup(dst)
            finally:dst.close();src.close()
            # Stage was already checked; the same contents are now the active database.
            return {'state':'replaced','books':count,'entries':n,'backup':str(saved),
                    'message':'Новая СК загружена. Архив и очередь ИМ очищены.'}
    finally:_LOCK.release()
