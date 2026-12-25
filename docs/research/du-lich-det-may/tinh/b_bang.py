"""Từ bảng .xlsx hằng tháng và Niên giám của Cục Thống kê -> du-lieu/khach_thang.csv, khach_nam.csv, det_may_thang.csv"""
import openpyxl,re,csv,json,unicodedata
from pathlib import Path
B=Path(__file__).resolve().parent.parent; T=B.parent/'gdp/tai/thang'
URL=json.load(open(B.parent/'gdp/tai/tep_thang.json'))
nz=lambda s: re.sub(r'\s+',' ',unicodedata.normalize('NFC',str(s))).strip()
kh={}; dm=[]
for f in sorted(T.glob('*.xlsx')):
    k=f.stem; y,m=map(int,k.split('-'))
    w=openpyxl.load_workbook(f,data_only=True)
    for ws in w:
        dau=nz(' '.join(str(c.value) for r in ws.iter_rows(max_row=4) for c in r if c.value)).lower()
        if 'khách quốc tế đến việt nam' in dau and 'quý' not in ws.title.lower() and 'các quý' not in dau:
            for r in ws.iter_rows(values_only=True):
                v=[x for x in r if x is not None and str(x).strip()]
                if len(v)>=4 and isinstance(v[0],str) and all(isinstance(x,(int,float)) for x in v[1:]):
                    n=nz(v[0]);
                    if n.startswith('Một số nước khác'): continue
                    kh.setdefault(n,{})[k]=(v[1],v[2],v[3],v[4] if len(v)>4 else None)
        if 'sử dụng lao động' in dau and 'địa phương' not in dau:
            for r in ws.iter_rows(values_only=True):
                v=[x for x in r if x is not None and str(x).strip()]
                if len(v)>=3 and nz(v[0]) in ('Dệt','Sản xuất trang phục','Sản xuất da và các sản phẩm có liên quan','Công nghiệp chế biến, chế tạo','TOÀN NGÀNH CÔNG NGHIỆP','Sản xuất sản phẩm điện tử, máy vi tính và sản phẩm quang học'): dm.append([k,'lao_dong',nz(v[0]),v[1],v[2],URL.get(k,'')])
        if 'chỉ số sản xuất công nghiệp' in dau and 'địa phương' not in dau and 'quý' not in ws.title.lower():
            for r in ws.iter_rows(values_only=True):
                v=[x for x in r if x is not None and str(x).strip()]
                if len(v)>=4 and nz(v[0]) in ('Dệt','Sản xuất trang phục','Sản xuất da và các sản phẩm có liên quan','Công nghiệp chế biến, chế tạo'): dm.append([k,'san_xuat',nz(v[0])]+v[1:5]+[URL.get(k,'')])
# mức tháng: ưu tiên số đã sửa ở cột "tháng trước" của tệp tháng sau
out={}
for n,d in kh.items():
    for k,(tr,nay,lk,yoy) in d.items():
        y,m=map(int,k.split('-')); p=f'{y}-{m-1:02d}' if m>1 else f'{y-1}-12'
        out[(n,p)]=(tr,'số thực hiện (tệp tháng sau)')
        out.setdefault((n,k),(nay,'số ước tính (tệp tháng đó)'))
with open(B/'du-lieu/khach_thang.csv','w') as g:
    w=csv.writer(g); w.writerow('ky nuoc luot loai nguon'.split())
    for (n,k),(v,l) in sorted(out.items()): w.writerow([k,n,round(v),l,'Cục Thống kê, bảng số liệu báo cáo tháng'])
with open(B/'du-lieu/det_may_thang.csv','w') as g:
    w=csv.writer(g); w.writerow('ky loai nganh cot1 cot2 cot3 cot4 dia_chi'.split())
    for r in dm: w.writerow(r if len(r)==8 else r[:5]+['','',r[5]])
# năm
NAM={'ng2017':(26505,26560,[2010,2014,2015,2016,2017]),'ng2018':(29352,29400,[2010,2015,2016,2017,2018]),'ngtt2025':(13083,13180,[2020,2022,2023,2024,2025]),'ngtt2022':None}
import subprocess
rows={}
for f,q in NAM.items():
    L=(B/f'tai/{f}.txt').read_text(errors='replace').split('\n')
    if q is None:
        i=[j for j,x in enumerate(L) if 'Dutch' in x][0]; a,b,ys=i-60,i+60,[2018,2019,2020,2021,2022]
    else: a,b,ys=q
    truoc=''
    for x in L[a:b]:
        s=nz(x); m=re.search(r'((?:[\d.]+,\d\s+){4}[\d.]+,\d)$',s)
        if m:
            nh=s[:m.start()].strip(); e=re.search(r'- ([A-Z][A-Za-z ,]+)$',nh) or re.search(r'^([A-Z][A-Za-z ,]+)$',nh)
            ten=(e[1] if e else nh); 
            for yy,v in zip(ys,m[1].split()): rows.setdefault((ten,yy),{})[f]=float(v.replace('.','').replace(',','.'))
with open(B/'du-lieu/khach_nam.csv','w') as g:
    w=csv.writer(g); w.writerow('nuoc nam nghin_luot nguon'.split())
    for (n,y),d in sorted(rows.items()):
        f=max(d,key=lambda z:int(z[-4:])); w.writerow([n,y,d[f],{'ng2017':'Niên giám thống kê 2017','ng2018':'Niên giám thống kê 2018','ngtt2022':'Niên giám tóm tắt 2022','ngtt2025':'Niên giám tóm tắt 2025'}[f]])
if __name__=='__main__':
    N={}
    for (n,y) in rows: N.setdefault(n,[]).append(y)
    for n in N: print(n,sorted(N[n]))
    M={}
    for (n,k) in out: M.setdefault(n,[]).append(k)
    for n in M: print(n,len(M[n]),min(M[n]),max(M[n]))
    print(dm[:2],dm[-3:],len(dm))
