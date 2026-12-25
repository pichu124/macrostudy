"""python3 tinh/tai.py < danh-sach (tên địa_chỉ). Tải và rút chữ vào van-ban/."""
import sys,subprocess,re,html
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
B=Path(__file__).resolve().parent.parent
def lam(l):
    t,u=l.split(); g=B/'tai'/t
    r=subprocess.run(['curl','-sSL','--compressed','-m','50','-o',str(g),'-w','%{http_code}',u],capture_output=True,text=True)
    if not g.exists(): return t,r.stdout,r.stderr[:150]
    b=g.read_bytes(); o=B/'van-ban'/(t+'.txt')
    if b[:4]==b'%PDF': subprocess.run(['pdftotext','-layout',str(g),str(o)])
    elif b[:2]==b'PK': return t,r.stdout,'zip/office'
    else:
        s=b.decode('utf-8','replace'); s=re.sub(r'(?is)<(script|style|noscript).*?</\1>',' ',s)
        s=re.sub(r'(?i)<(br|/p|/div|/li|/tr|/h\d|/td)[^>]*>','\n',s); s=html.unescape(re.sub(r'<[^>]+>',' ',s))
        o.write_text(re.sub(r'\n\s*\n+','\n',re.sub(r'[ \t\xa0]+',' ',s)))
    return t,r.stdout,o.stat().st_size,r.stderr[:100]
with ThreadPoolExecutor(6) as e:
    for x in e.map(lam,[l for l in sys.stdin.read().splitlines() if l.strip()]): print(*x)
