"""Đọc mục lục (sitemap công khai) của Thanh Niên, lấy địa chỉ bài về giá vàng và giá USD. Ghi tai/mucluc.txt"""
import subprocess,re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
G=Path(__file__).resolve().parent.parent
import sys
A=sorted(set(re.findall(r'sitemaps-20[0-9-]+\.xml',(G/'tai/smidx').read_text()))); A=[a for a in A if int(sys.argv[1])<=int(a.split('-')[1])<=int(sys.argv[2])]
def f(n):
    p=G/'tai/sm'/n
    if not p.exists(): subprocess.run(['curl','-sS','--compressed','-m','40','-o',str(p),'https://thanhnien.vn/sitemaps/'+n],capture_output=True)
    return re.findall(r'<loc>([^<]+)</loc>',p.read_text(errors='replace')) if p.exists() else []
with ThreadPoolExecutor(8) as e: L=[u for v in e.map(f,A) for u in v]
V=sorted({u for u in L if re.search(r'gia-vang|vang-mieng|gia-usd|usd-tu-do|do-la-tu-do|gia-do-la|ty-gia|ngoai-te|nhap-khau-vang|buon-lau-vang|vang-lau',u)})
old=set((G/'tai/mucluc.txt').read_text().split()) if (G/'tai/mucluc.txt').exists() else set()
(G/'tai/mucluc.txt').write_text('\n'.join(sorted(old|set(V)))); print(len(L),len(V))
