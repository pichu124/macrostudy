"""Gom 3 nhóm con ăn uống (cả nước) và bảng địa phương từ tệp Cục Thống kê đã tải (tep/)."""
import glob,re,subprocess,json,csv,sys,unicodedata
from pathlib import Path
import openpyxl
B=Path(__file__).resolve().parent.parent
T=Path('../../soat-cuoi-so/ban/tai-ve/nso/tep')
ax=json.load(open('../../the-mau/tai-ve/nso/anh_xa.json')) 
url={a:u for v in ax.values() for a,u in v}
NH={'1':'luong_thuc','2':'thuc_pham','3':'an_ngoai'}
def f(x):
    try: return float(str(x).replace(',','.'))
    except: return None
import pandas as pd
REF=pd.read_csv('../../gop/kho/docs/research/gia-xang-cpi/du-lieu/cpi_viet_nam_nhom.csv').set_index(['ky','nhom']).mom_pct.to_dict()
qg=[];dp=[]
def cot(ky,hang):
    # Cột 'so với tháng trước': cột mà cả lương thực và thực phẩm khớp bộ số đã kiểm của nhóm gia-xang-cpi
    a,b=hang.get('luong_thuc'),hang.get('thuc_pham'); r1,r2=REF.get((ky,'luong_thuc')),REF.get((ky,'thuc_pham'))
    if not a or not b or r1 is None or r2 is None: return None
    for i in range(-1,-len(a)-1,-1):
        if i>=-len(b) and abs(a[i]-100-r1)<.006 and abs(b[i]-100-r2)<.006: return i
TP=['Hà Nội','TP. Hồ Chí Minh','Thái Nguyên','Hải Phòng','Huế','Đà Nẵng','Khánh Hoà','Gia Lai','Vĩnh Long','Cần Thơ']
def tinh_pdf(ky,k,x,ten):
    # Bảng địa phương trong PDF 9/2020-11/2021: 10 cột, thứ tự như bảng xlsx (đã xem tiêu đề bảng 10/2020)
    if '2020-09'<=ky<='2021-11': dp.extend((ky,'tinh',a,k,round(b-100,4),ten) for a,b in zip(TP,x))
def ghi(ky,hang,ten):
    i=cot(ky,hang)
    if i is None: return
    for n,v in hang.items():
        if i>=-len(v): qg.append((ky,n,v[i],v[i-2] if len(v)>=-(i-2) else 100,ten))
for g in sorted(T.glob('20??-??__*')):
    ky=g.name[:7]
    if g.suffix in('.xlsx',):
        wb=openpyxl.load_workbook(g,data_only=True,read_only=True)
        for s in wb.sheetnames:
            hang={}
            rows=[[c for c in r if c not in(None,'')] for r in wb[s].iter_rows(values_only=True)]
            head=None
            for r in rows:
                t=str(r[0]) if r else ''
                m=re.match(r'\s*([123])\s*-\s*(Lương thực|Thực phẩm|Ăn uống)',t)
                num=[x for x in map(f,r[1:]) if x is not None]
                if s.strip().lower() in('cả nước','ca nuoc') or re.match(r'\d+\.\d+\.\d+',s):
                    if m: 
                        v=[x for x in num if x>40]
                        hang.setdefault(NH[m[1]],v)
                elif 'ịa phương' in s or s=='Vùng':
                    if len(r)>=6 and all(isinstance(x,str) for x in r) and 'CHỈ SỐ' not in t: head=[' '.join(str(x).split()) for x in r]
                    k=NH[m[1]] if m else 'giao_duc' if t.startswith('IX.') else 'buu_chinh' if t.startswith('VIII.') else 'chung' if t.strip().startswith('CHỈ SỐ GIÁ TIÊU DÙNG') and len(num)>5 else None
                    if k and head and len(num)==len(head):
                        for a,b in zip(head,num): dp.append((ky,'vung' if s=='Vùng' else 'tinh',a,k,round(b-100,4),g.name))
            if hang: ghi(ky,hang,g.name)
    elif g.suffix=='.pdf':
        hang={}
        t=subprocess.run(['pdftotext','-layout',str(g),'-'],capture_output=True,text=True).stdout
        t=unicodedata.normalize('NFC',t)
        for l in t.splitlines():
            k=re.match(r'\s*(?:1\s*-\s*)?(IX|VIII)\s*\.',l); x=[f(z) for z in re.findall(r'(?<![\d.,])\d{2,3}(?:[.,]\d+)?(?![\d])',l[30:])]
            if k and len(x)==10: tinh_pdf(ky,'giao_duc' if k[1]=='IX' else 'buu_chinh',x,g.name)
            m=re.match(r'\s*(?:[I ]*)([123])\s*-\s*(Lương thực|Thực phẩm|Ăn uống ngoài)\D*(.*)',l)
            if m:
                v=[f(x) for x in re.findall(r'\d+[.,]\d+',l)]
                if NH[m[1]] not in hang and len(v)<8: hang[NH[m[1]]]=v
                if len(x)==10: tinh_pdf(ky,NH[m[1]],x,g.name)
                elif len(v)>=8: dp.append((ky,'pdf%d'%len(v),'?',NH[m[1]],json.dumps(v),g.name))
        ghi(ky,hang,g.name)
d={}
for q in qg: d.setdefault(q[:2],q)
with open(B/'du-lieu/cpi_an_uong_3_nhom.csv','w') as o:
    w=csv.writer(o); w.writerow(['ky','nhom','mom_pct','nguon','dia_chi'])
    for (k,n),q in sorted(d.items()): w.writerow([k,n,round(q[2]-100,4),'Cục Thống kê',url.get(q[4],q[4])])
s=set(); 
with open(B/'du-lieu/cpi_dia_phuong.csv','w') as o:
    w=csv.writer(o); w.writerow(['ky','loai','noi','nhom','mom_pct','nguon','dia_chi'])
    for x in dp:
        x=(x[0],x[1],'Huế' if 'Huế' in x[2] else x[2],*x[3:]) 
        if x[1].startswith('pdf') or x[2].upper()=='MÃ SỐ' or x[:4] in s: continue
        s.add(x[:4]); w.writerow([*x[:5],'Cục Thống kê',url.get(x[5],x[5])])
json.dump([x for x in dp if x[1].startswith('pdf')],open(B/'tai/dp_pdf.json','w'))
