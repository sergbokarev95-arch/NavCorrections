"""Regression test for notice numbering, crop boundaries, and missing/duplicate headers."""
import tempfile
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
import fitz
import sourceview
from engine import HEADER

def tsv(rows):
    out=['level\tpage_num\tblock_num\tpar_num\tline_num\tword_num\tleft\ttop\twidth\theight\tconf\ttext']
    for i,(num,book,y) in enumerate(rows,1):
        for j,(word,x) in enumerate(((num,100),('Книга',180),(book,270),('изд.',360),('2023',420),('г.',500)),1):
            out.append(f'5\t1\t1\t1\t{i}\t{j}\t{x}\t{y}\t60\t20\t95\t{word}')
    return '\n'.join(out)+'\n'

with tempfile.TemporaryDirectory(prefix='nc108_') as tmp:
    path=Path(tmp)/'test.pdf'
    with fitz.open() as pdf:
        pdf.new_page(width=600,height=800)
        pdf.save(path)
    for num in ('1','99','4269','4277','4278','4688','4706','9999','10000'):
        assert HEADER.search(f'{num} Книга 1426.2 изд. 2023 г.').group(1)==num
        fixture=tsv([(num,'7407',100),('5000','4269',400)])
        with patch.object(sourceview.subprocess,'run',return_value=SimpleNamespace(returncode=0,stdout=fixture)):
            result=sourceview.render_notice_fragment(path,1,num+'/26',zoom=1.9,cache_dir=Path(tmp)/'cache')
            pix=fitz.Pixmap(result)
            assert 200<pix.height<400,(num,pix.height)
            assert pix.height<800*1.9
    for fixture,num in ((tsv([('5000','4269',100)]),'4269'),(tsv([('1234','7407',100),('1234','7407',400)]),'1234')):
        with patch.object(sourceview.subprocess,'run',return_value=SimpleNamespace(returncode=0,stdout=fixture)):
            try:sourceview.render_notice_fragment(path,1,num+'/26',zoom=1.9)
            except RuntimeError:pass
            else:raise AssertionError('Invalid or ambiguous header accepted: '+num)
print('PASS: early/late IM numbers, actual crop height, book-number exclusion, duplicate/missing header rejection')
