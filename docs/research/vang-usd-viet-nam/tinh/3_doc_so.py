"""Đọc bài đã tải thành chữ gọn. Ghi tai/chu.json {url: {ngay, chu}}"""
import re,json,html
from pathlib import Path
G=Path(__file__).resolve().parent.parent
def chu(h):
    h=re.sub(r'(?is)<(script|style|noscript)[^>]*>.*?</\1>',' ',h)
    h=re.sub(r'(?i)</(p|div|tr|li|h\d)>|<br[^>]*>','\n',h); h=html.unescape(re.sub(r'<[^>]+>',' ',h))
    return '\n'.join(l for l in (re.sub(r'[ \t\xa0]+',' ',x).strip() for x in h.split('\n')) if len(l)>50)
ch=json.load(open(G/'tai/chon.json')); o={}
for k,x in ch.items():
    for m,v in x.items():
        for u in v:
            s=(G/'tai/bai'/u.split('/')[-1]).read_text(errors='replace')
            d=re.search(r'article:published_time"[^>]*content="([^"]+)',s) or re.search(r'content="([^"]+)"[^>]*article:published_time',s) or re.search(r'"datePublished":\s*"([^"]+)',s)
            t=chu(s)
            t=re.split(r'\n(?:Tin liên quan|Bình luận|TIN LIÊN QUAN)',t)[0]
            o[u]={'loai':k,'thang':m,'ngay':d and d[1][:10],'chu':t}
json.dump(o,open(G/'tai/chu.json','w'),ensure_ascii=False); print(len(o),sum(v['ngay'] is None for v in o.values()))
