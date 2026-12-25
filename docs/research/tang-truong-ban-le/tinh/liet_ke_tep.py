"""Liệt kê tệp Excel, Word của Cục Thống kê qua cổng dữ liệu công khai của trang."""
import json,subprocess,re
from concurrent.futures import ThreadPoolExecutor
def g(a):
    y,m=a; r=[]
    after=f'{y}-{m:02d}-01T00:00:00'; before=f'{y+(m==12)}-{m%12+1:02d}-01T00:00:00'
    for p in (1,2):
        t=subprocess.run(['curl','-sS','-m','50','--compressed',f'https://www.nso.gov.vn/wp-json/wp/v2/media?media_type=application&per_page=100&page={p}&after={after}&before={before}&_fields=source_url,date'],capture_output=True,text=True).stdout
        try: d=json.loads(t)
        except Exception: break
        if not isinstance(d,list) or not d: break
        r+=[(x['date'][:10],x['source_url']) for x in d]
        if len(d)<100: break
    return r
ks=[(y,m) for y in range(2020,2027) for m in range(1,13)]
with ThreadPoolExecutor(4) as ex: R=[x for r in ex.map(g,ks) for x in r]
json.dump(R,open('./tai/tep_nso.json','w'),ensure_ascii=False,indent=0)
print(len(R))
for d,u in R:
    n=u.rsplit('/',1)[1]
    if re.search(r'\.xlsx?$',n) and re.search('bieu',n,re.I) and not re.search('CPI|EN|SXKD|KTTG|SCOLI|DN',n): print(d,u.split('uploads/')[1])
