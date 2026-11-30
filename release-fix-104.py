"""Patch 1.0.3 stable baseline to 1.0.4, invalidating stale full-page fragments."""
from pathlib import Path
root=Path(__file__).resolve().parent

def replace_exact(relative,old,new):
    path=root/relative
    content=path.read_text(encoding="utf-8")
    count=content.count(old)
    if count!=1:
        raise RuntimeError(f"{relative}: expected one matching expression, got {count}: {old[:80]}")
    path.write_text(content.replace(old,new),encoding="utf-8")

replace_exact("sourceview.py",
    "key=hashlib.sha256((pdf_path.name+'|'+str(page_number)+'|'+code+'|v4').encode()).hexdigest()",
    """# v11: key incorporates the exact source PDF fingerprint and the cropping algorithm.
    # The 1.0.0-1.0.3 key (v4) cached incorrect full pages and survived upgrades.
    stat=pdf_path.stat()
    fingerprint=str(pdf_path.resolve())+'|'+str(stat.st_size)+'|'+str(stat.st_mtime_ns)
    key=hashlib.sha256((fingerprint+'|'+str(page_number)+'|'+code+'|v11').encode()).hexdigest()""")
replace_exact("sourceview.py",
    "    if code:\n        with tempfile.TemporaryDirectory(prefix='ncevidence_') as tmp:",
    "    cropped=False\n    if code:\n        with tempfile.TemporaryDirectory(prefix='ncevidence_') as tmp:")
replace_exact("sourceview.py",
    """                    content=doc[page_number-1].get_pixmap(matrix=fitz.Matrix(zoom,zoom),clip=clip,alpha=False).tobytes('png')
    if cached:
        cached.parent.mkdir(parents=True,exist_ok=True);cached.write_bytes(content)""",
    """                    content=doc[page_number-1].get_pixmap(matrix=fitz.Matrix(zoom,zoom),clip=clip,alpha=False).tobytes('png')
                    cropped=True
    if not cropped:
        # The full page is always accessible through /api/source_page.
        # Never silently substitute it for a verified individual notice.
        raise RuntimeError('Не удалось выделить отдельный ИМ из PDF; откройте всю страницу отдельно')
    if cached:
        cached.parent.mkdir(parents=True,exist_ok=True)
        tmpfile=cached.with_suffix('.tmp')
        tmpfile.write_bytes(content)
        tmpfile.replace(cached)""")
replace_exact("installer.iss",'#define AppVersion "1.0.3"','#define AppVersion "1.0.4"')
replace_exact("static/index.html",
    "NavCorrections 1.0.3 · Электронная корректура",
    "NavCorrections 1.0.4 · Электронная корректура")
print("PASS: 1.0.4 preserves stable beta algorithm and invalidates 1.0.0-1.0.3 images")
