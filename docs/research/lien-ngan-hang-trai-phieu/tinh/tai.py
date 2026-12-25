"""python3 tinh/tai.py <tệp danh sách "tên địa-chỉ">: tải và lưu chữ vào van-ban/."""
import subprocess,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode=True
sys.path.insert(0,'.')
from macrostudy.quet import de_doc
B=Path(__file__).resolve().parent.parent
def f(l):
    t,u=l.split(None,1); u=u.strip(); r=B/'tai'/(t+'.raw')
    if not r.exists() or r.stat().st_size<2000:
        subprocess.run(['curl','-sSL','--compressed','-m','60','-o',str(r),u],capture_output=True)
    b=r.read_bytes() if r.exists() else b''
    o=B/'van-ban'/(t+'.txt')
    if b[:4]==b'%PDF': subprocess.run(['pdftotext',str(r),str(o)])
    else: o.write_text(de_doc(b.decode('utf-8','replace'),u))
    return t,len(b),o.stat().st_size
L=[l for l in open(sys.argv[1]).read().splitlines() if l.strip()]
with ThreadPoolExecutor(6) as p:
    for x in p.map(f,L): print(*x)
