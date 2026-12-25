"""Đổi trang tải về thành chữ: tai/*.html, *.pdf -> van-ban/*.txt"""
import html,re,subprocess,sys
from pathlib import Path
G=Path(__file__).resolve().parents[1]
for f in sorted((G/'tai').iterdir()):
    o=G/'van-ban'/(f.stem+'.txt')
    if f.suffix=='.pdf': subprocess.run(['pdftotext',str(f),str(o)],stderr=subprocess.DEVNULL)
    elif f.suffix=='.html':
        t=f.read_text('utf-8',errors='replace'); t=re.sub(r'(?is)<(script|style|noscript)[^>]*>.*?</\1>',' ',t)
        t=re.sub(r'(?i)</?(p|div|br|li|h\d|tr|td|table)[^>]*>','\n',t); t=html.unescape(re.sub(r'<[^>]+>','',t))
        o.write_text(re.sub(r'\n\s*\n+','\n',re.sub(r'[ \t\xa0]+',' ',t)))
