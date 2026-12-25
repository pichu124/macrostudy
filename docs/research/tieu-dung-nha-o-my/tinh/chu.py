"""HTML ở tai/ -> chữ ở van-ban/. python3 chu.py a.html b.html"""
import sys,re,html
from pathlib import Path
G=Path(__file__).resolve().parents[1]
for n in sys.argv[1:]:
    s=(G/'tai'/n).read_text(errors='replace'); s=re.sub(r'(?s)<(script|style)[^>]*>.*?</\1>','',s)
    s=re.sub(r'(?i)</(p|div|tr|li|h\d)>|<br[^>]*>','\n',s); s=html.unescape(re.sub(r'<[^>]+>',' ' if 0 else '',s))
    s='\n'.join(l for l in (re.sub(r'\s+',' ',x).strip() for x in s.split('\n')) if l)
    (G/'van-ban'/(Path(n).stem+'.txt')).write_text(s); print(n,len(s))
