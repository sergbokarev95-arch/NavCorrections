"""1.0.5: Repair standalone Tesseract TSV configuration and enforce OCR output test."""
from pathlib import Path
root=Path(__file__).resolve().parent

def replace_one(rel,old,new):
    p=root/rel
    s=p.read_text('utf-8')
    if s.count(old)!=1:
        raise RuntimeError(f'{rel}: expected one occurrence, found {s.count(old)} of {old[:100]!r}')
    p.write_text(s.replace(old,new),'utf-8')

old="""foreach ($lng in @('rus','eng','osd')) {
  $src=Join-Path $TesseractSource "tessdata\$lng.traineddata"
  if (!(Test-Path $src)) { throw "Missing language: $src" }
  if (Test-Path $src) { Copy-Item $src (Join-Path $dst 'tessdata') -Force }
}"""
new=old+"""
# The "tsv" argument of tesseract is NOT a builtin mode, it loads
# tessdata/configs/tsv. Previous installers omitted this file, which
# made the notice cropper receive plain text instead of TSV coordinates.
$cfg=Join-Path $dst 'tessdata\configs'
New-Item -ItemType Directory -Force $cfg | Out-Null
Set-Content -LiteralPath (Join-Path $cfg 'tsv') -Value 'tessedit_create_tsv 1' -Encoding ascii
if (!(Test-Path (Join-Path $cfg 'tsv'))) { throw 'TSV config missing in bundled OCR' }
"""
replace_one('build_windows.ps1',old,new)

old="""    assert 'rus' in check.stdout and 'eng' in check.stdout, 'OCR language data missing'
    # Prove actual Russian OCR works; --list-langs alone misses broken OCR DLLs."""
new="""    assert 'rus' in check.stdout and 'eng' in check.stdout, 'OCR language data missing'
    # End-to-end test: tesseract TSV with a rendered PDF. Checking --list-langs alone
    # did not catch missing tessdata/configs/tsv in releases 1.0.0..1.0.4.
    import subprocess, tempfile, fitz
    with tempfile.TemporaryDirectory(prefix='nc_ocr_') as folder:
        test_pdf=fitz.open()
        page=test_pdf.new_page(width=600,height=250)
        page.insert_text((50,80),'4688 TEST SOURCE',fontsize=24)
        png=Path(folder)/'ocr_smoke.png'
        page.get_pixmap(matrix=fitz.Matrix(2,2),alpha=False).save(str(png))
        test_pdf.close()
        flags=(getattr(subprocess,'CREATE_NO_WINDOW',0) if os.name=='nt' else 0)
        result=subprocess.run([str(exe),str(png),'stdout','-l','rus+eng','--psm','6','tsv'],
            capture_output=True,text=True,encoding='utf-8',errors='replace',
            timeout=30,creationflags=flags)
        if result.returncode != 0 or not result.stdout.startswith('level\\tpage_num\\t'):
            raise RuntimeError('Bundled OCR is not producing TSV coordinates: '+repr(result.stderr[:400])+
                               ' output='+repr(result.stdout[:120]))
    # Prove actual Russian OCR works; --list-langs alone misses broken OCR DLLs."""
replace_one('release_launcher.py',old,new)
replace_one('installer.iss','#define AppVersion "1.0.4"','#define AppVersion "1.0.5"')
replace_one('static/index.html','NavCorrections 1.0.4 · Электронная корректура',
            'NavCorrections 1.0.5 · Электронная корректура')
print('PASS 1.0.5 packaging: TSV config bundled and OCR coordinate output tested')
