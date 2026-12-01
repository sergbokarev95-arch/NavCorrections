"""Test full baseline replacement on actual data directory and frozen worker, if supplied."""
import os,sys,subprocess,tempfile,sqlite3,zipfile
from pathlib import Path
from contextlib import closing

if '--worker' not in sys.argv:
    with tempfile.TemporaryDirectory(prefix='nc109_') as tmp:
        base=Path(tmp)
        env=dict(os.environ,NAVCORRECTIONS_DATA_DIR=str(base/'live'/'data'))
        (base/'live').mkdir()
        subprocess.run([sys.executable,__file__,'--worker',str(base),*sys.argv[1:]],env=env,check=True,timeout=240)
else:
    from docx import Document
    import library as lib,collection3,review3
    base=Path(sys.argv[2])
    exe=Path(sys.argv[4]).resolve() if len(sys.argv)>4 and sys.argv[3]=='--frozen' else None
    old=base/'old';old.mkdir()
    new=base/'new';new.mkdir()
    invalid=base/'invalid';invalid.mkdir()
    def make(folder,code,text):
        d=Document();d.add_paragraph('Сводная корректура к лоции изд. 2023 г.');d.add_paragraph('Стр. 5. Строка 2. '+text);d.save(folder/(code+'.docx'))
    make(old,'1426.2','Old baseline')
    make(new,'1987.3','New baseline')
    (invalid/'9999.docx').write_bytes(b'bad docx')
    lib.import_folder(old)
    original=next(lib.ORIGINALS.glob('*.docx'))
    original_bytes=original.read_bytes()
    pdf=lib.PDFS/'fixture.pdf';pdf.write_bytes(b'original PDF fixture')
    with closing(lib.db()) as c, c:
        bid,version=c.execute('SELECT id,current_version FROM books').fetchone()
        for rid in (45,46,47,48):
            c.execute('INSERT INTO reports(id,sha,source_name,source_path,imported_at) VALUES(?,?,?,?,?)',(rid,str(rid),str(rid)+'.pdf',str(pdf),'test'))
            c.execute("INSERT INTO notices(id,report_id,book_id,notice,ocr_text,status,idx) VALUES(?,?,?,?, 'fixture','pending',1)",(rid,rid,bid,str(rid)+'/26'))
            c.execute("INSERT INTO review3_decisions(notice_id,version_id,operation,render_mode,verified_text,reviewed_at,committed_at) VALUES(?,?,'add','source','','test','test')",(rid,version))
            c.execute("INSERT INTO review3_reports(report_id,completed_at) VALUES(?,'test')",(rid,))
    try:collection3.replace_with_folder(base/'unused-install-dir',invalid,worker_exe=exe)
    except ValueError:pass
    else:raise AssertionError('Invalid SK accepted')
    with closing(lib.db()) as c:
        assert c.execute('SELECT count(*) FROM reports').fetchone()[0]==4
        assert c.execute('SELECT code FROM books').fetchone()[0]=='1426.2'
    result=collection3.replace_with_folder(base/'unused-install-dir',new,worker_exe=exe)
    assert result['state']=='replaced' and result['books']==1
    assert Path(result['backup']).parent==lib.DATA.parent/'BACKUPS'
    assert not (base/'unused-install-dir').exists()
    with closing(lib.db()) as c:
        assert c.execute('SELECT code FROM books').fetchone()[0]=='1987.3'
        assert c.execute("SELECT count(*) FROM entries WHERE plain LIKE '%New baseline%'").fetchone()[0]==1
        for table in ('reports','notices','review3_reports','review3_decisions','overlays'):
            assert c.execute('SELECT count(*) FROM '+table).fetchone()[0]==0,table
        assert not review3.list_reports(c)
        assert not c.execute('PRAGMA foreign_key_check').fetchall()
    assert original.read_bytes()==original_bytes and pdf.read_bytes()==b'original PDF fixture'
    with zipfile.ZipFile(result['backup']) as z:
        assert z.testzip() is None
        assert z.read('data/pdfs/fixture.pdf')==pdf.read_bytes()
        z.extract('data/library.sqlite3',base/'restored')
    with closing(sqlite3.connect(base/'restored/data/library.sqlite3')) as c:
        assert c.execute('SELECT count(*) FROM review3_reports').fetchone()[0]==4
        assert c.execute('SELECT code FROM books').fetchone()[0]=='1426.2'
    # Verify a second replacement does not bring back the previous weekly archive.
    result2=collection3.replace_with_folder(base/'unused-install-dir',old,worker_exe=exe)
    with closing(lib.db()) as c:
        assert not review3.list_reports(c)
        assert c.execute('SELECT code FROM books').fetchone()[0]=='1426.2'
    assert Path(result2['backup']).is_file()
    print('PASS: invalid SK preserved old library; full replacement cleared weekly archive; backup restored; repeat replacement; worker='+str(exe or 'source'))
