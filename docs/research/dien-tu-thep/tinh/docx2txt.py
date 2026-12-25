"""docx ra chữ, mỗi đoạn một dòng, mỗi hàng bảng một dòng"""
import zipfile,re,sys,html
from pathlib import Path
for f in sys.argv[2:]:
    x=zipfile.ZipFile(f).read('word/document.xml').decode('utf8')
    x=re.sub(r'<w:tab/>|</w:tc>','\t',x); x=re.sub(r'(<w:tc[ >].*?</w:tc>|<w:tc[ >].*?\t)',lambda m:m[0].replace('</w:p>',' '),x,flags=re.S)
    x=re.sub(r'</w:p>|</w:tr>','\n',x); t=html.unescape(re.sub(r'<[^>]+>','',x)); t=re.sub(r'\n\s*\n+','\n',t)
    Path(sys.argv[1],Path(f).stem+'.txt').write_text(t)
