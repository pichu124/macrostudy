"""lay.py <tên> <địa chỉ>: tải và ra chữ, van-ban/<tên>.txt"""
import subprocess,sys,unicodedata,re,html
from pathlib import Path
B=Path(__file__).resolve().parent.parent
def lay(ten,url):
    f=B/'tai'/ten
    r=subprocess.run(['curl','-sSL','--compressed','-m','50','-o',str(f),'-w','%{http_code}',url],capture_output=True,text=True)
    if not f.exists(): print(ten,'HỎNG',r.stdout,r.stderr[-200:]);return
    d=f.read_bytes()
    if d[:4]==b'%PDF':
        t=subprocess.run(['pdftotext','-layout',str(f),'-'],capture_output=True).stdout.decode('utf8','replace')
        t2=subprocess.run(['pdftotext',str(f),'-'],capture_output=True).stdout.decode('utf8','replace'); t=t+'\n=====\n'+t2
    else:
        t=d.decode('utf8','replace'); t=re.sub(r'(?is)<(script|style|noscript).*?</\1>',' ',t); t=re.sub(r'(?i)<(br|/p|/div|/tr|/li|/h\d)[^>]*>','\n',t); t=html.unescape(re.sub(r'<[^>]+>',' ',t)); t=re.sub(r'[ \t\xa0]+',' ',t); t=re.sub(r'\n\s*\n+','\n',t)
    t=unicodedata.normalize('NFC',t); (B/'van-ban'/f'{ten}.txt').write_text(t)
    print(ten,r.stdout,len(d),len(t.split()),r.stderr[-150:])
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    a=sys.argv[1:]
    with ThreadPoolExecutor(4) as e: list(e.map(lambda p:lay(*p),zip(a[::2],a[1::2])))
