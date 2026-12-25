"""python3 -I chu.py vào.html ra.txt: bỏ thẻ HTML, giữ chữ"""
import sys,re,html
from pathlib import Path
s=Path(sys.argv[1]).read_bytes().decode('utf-8','replace')
s=re.sub(r'(?is)<(script|style|noscript)\b.*?</\1>',' ',s)
s=re.sub(r'(?i)</?(p|div|br|tr|li|h\d|td|th|table)\b[^>]*>','\n',s)
s=html.unescape(re.sub(r'<[^>]+>','',s)).replace('\xa0',' ')
s='\n'.join(l for l in (re.sub(r'[ \t]+',' ',x).strip() for x in s.split('\n')) if l)
Path(sys.argv[2]).write_text(s,'utf-8'); print(sys.argv[2],len(s))
