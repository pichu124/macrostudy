"""Tải trang, đổi ra chữ, ghi van-ban/<ten>.txt. python3 tai_van_ban.py ten url [ten url ...]"""
import sys,subprocess,re,html
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
G=Path(__file__).resolve().parent.parent
def chu(h):
    h=re.sub(r'(?is)<(script|style|noscript)[^>]*>.*?</\1>',' ',h)
    h=re.sub(r'(?i)</(p|div|tr|li|h\d)>|<br[^>]*>','\n',h)
    h=html.unescape(re.sub(r'<[^>]+>',' ',h))
    return '\n'.join(l for l in (re.sub(r'[ \t\xa0]+',' ',x).strip() for x in h.split('\n')) if l)
def f(a):
    n,u=a; p=G/'tai'/n
    for k in range(3):
        r=subprocess.run(['curl','-sSL','--compressed','-m','50','-o',str(p),'-w','%{http_code} %{content_type}',u],capture_output=True,text=True)
        if r.returncode==0: break
    if r.returncode: return n,'LOI',r.stderr.strip()[-120:]
    b=p.read_bytes()
    if b[:4]==b'%PDF':
        subprocess.run(['pdftotext','-layout',str(p),str(G/'van-ban'/(n+'.txt'))])
    else: (G/'van-ban'/(n+'.txt')).write_text(chu(b.decode('utf-8','replace')))
    return n,r.stdout,(G/'van-ban'/(n+'.txt')).stat().st_size
v=sys.argv[1:]
with ThreadPoolExecutor(6) as e:
    for r in e.map(f,zip(v[::2],v[1::2])): print(*r)
