"""Regression: isolated Windows subprocess releases all SQLite handles before cleanup."""
import os,tempfile,sqlite3,subprocess,sys
from pathlib import Path

if '--worker' not in sys.argv:
    with tempfile.TemporaryDirectory(prefix='nc107_') as tmp:
        env=dict(os.environ,NAVCORRECTIONS_DATA_DIR=str(Path(tmp)/'data'))
        subprocess.run([sys.executable,__file__,'--worker'],env=env,check=True,timeout=60)
else:
    import library as lib,review3
    lib.init()
    c=lib.db()
    try:
        with c:
            c.execute("INSERT INTO books(id,code,title,edition,current_version) VALUES(1,'7407','Test',2023,1)")
            c.execute("INSERT INTO versions(id,book_id,sha,source_name,created_at) VALUES(1,1,'base','base.docx','test')")
            c.execute("INSERT INTO entries(id,version_id,pos,kind,plain,body_html) VALUES(1,1,1,'text','base','base')")
            for rid in (1,2):
                c.execute("INSERT INTO reports(id,sha,source_name,source_path,imported_at) VALUES(?,?,?,?,?)",(rid,str(rid),str(rid)+'.pdf',str(rid)+'.pdf','test'))
                c.execute("INSERT INTO notices(id,report_id,book_id,notice,ocr_text,status,idx) VALUES(?,?,1,?,'test','new',1)",(rid,rid,str(rid)+'/26'))
                c.execute("INSERT INTO review3_decisions(notice_id,version_id,operation,render_mode,verified_text,reviewed_at,committed_at) VALUES(?,1,'add','source','','test','test')",(rid,))
                c.execute("INSERT INTO review3_reports(report_id,completed_at) VALUES(?,'test')",(rid,))
        pdf=lib.PDFS/'1.pdf';pdf.write_bytes(b'original')
        result=review3.delete_report(c,1,lib.DB_PATH)
        assert result['deleted'] and pdf.read_bytes()==b'original'
        assert [x[0] for x in c.execute('SELECT id FROM reports')]==[2]
        assert [x[0] for x in c.execute('SELECT notice_id FROM review3_decisions')]==[2]
        assert [x[0] for x in c.execute('SELECT id FROM entries')]==[1]
        assert not c.execute('PRAGMA foreign_key_check').fetchall()
        backup=sqlite3.connect(result['backup'])
        try:assert backup.execute('SELECT count(*) FROM reports').fetchone()[0]==2
        finally:backup.close()
        print('PASS: report-scoped deletion, original retained, rollback backup, unrelated data intact')
    finally:c.close()
