"""Đọc bảng tải về (tai/) ra du-lieu/*.csv. Chạy trên máy tạm."""
import json, re, unicodedata, urllib.request
from pathlib import Path
import pandas as pd
G=Path(__file__).resolve().parents[1]; T=G/'tai'; D=G/'du-lieu'
URL={2018:'https://www.nso.gov.vn/wp-content/uploads/2019/11/V{i}-2018.xls',2020:'https://www.nso.gov.vn/wp-content/uploads/2020/10/V0{i}-2020-3.xls',2021:'https://www.nso.gov.vn/wp-content/uploads/2021/03/V0{i}-2021-10.xls',2022:'https://www.nso.gov.vn/wp-content/uploads/2022/03/V0{i}-2022-10.xls',2023:'https://www.nso.gov.vn/wp-content/uploads/2023/03/V0{i}-2023-8.xls',2024:'https://www.nso.gov.vn/wp-content/uploads/2024/03/V0{i}-2024-6.xls',2025:'https://www.nso.gov.vn/wp-content/uploads/2025/03/V0{i}-2025-12.xls',2026:'https://www.nso.gov.vn/wp-content/uploads/2026/03/V0{i}-2026-7.xls'}
nz=lambda s:re.sub(r'\s+',' ',unicodedata.normalize('NFC',str(s))).strip()
def bang(i,y):
    d=pd.read_excel(T/f'V0{i}-{y}.xls',header=None); out=[]
    h=next(r for r in range(8) if sum(bool(re.match(r'^(Sơ bộ )?tháng 0?\d+$',nz(v).replace('Tháng','tháng'))) for v in d.iloc[r])>=4)
    cot={}
    cs=[c for c in d.columns if re.match(r'^(Sơ bộ )?tháng 0?\d+$',nz(d.iloc[h][c]).replace('Tháng','tháng'))]
    for c in cs:
        m=int(re.search(r'\d+',nz(d.iloc[h][c]))[0]); cot[m]=c+1   # cột trị giá đứng sau cột lượng
    nuoc=None
    for r in range(h+1,len(d)):
        a=nz(d.iloc[r,0]) if pd.notna(d.iloc[r,0]) else ''; b=nz(d.iloc[r,1]) if pd.notna(d.iloc[r,1]) else ''
        if a and not re.search(r'\d{2}',a): nuoc=a; b='TONG'
        if not b or b.startswith('Trong') or b.startswith('Khối'): continue
        for m,c in cot.items():
            v=pd.to_numeric(d.iloc[r][c],errors='coerce')
            out.append((y,m,nuoc,b,v))
    return pd.DataFrame(out,columns='nam thang nuoc mat_hang nghin_usd'.split()).assign(nguon='Cục Thống kê',dia_chi=URL[y].format(i=i))
for i,ten in ((4,'xuat_khau_nuoc_mat_hang'),(5,'nhap_khau_nuoc_mat_hang')):
    x=pd.concat([bang(i,y) for y in URL]); x.to_csv(D/f'{ten}.csv',index=False)
    print(ten,len(x),x.groupby('nam').thang.max().to_dict()); print(x.nuoc.unique()); print(sorted(x.mat_hang.unique()))
S=[('BEA/NIPA-T20303/DGDSRA-Q','tieu dung hang hoa that, My'),('BEA/NIPA-T50305/B935RC-Q','dau tu may tinh, My, ty USD nam hoa'),('BEA/NIPA-T50306/B935RX-Q','dau tu may tinh, My, da bo gia'),('IMF/DOT/M.US.TMG_CIF_USD.VN','My nhap tu Viet Nam'),('IMF/DOT/M.US.TMG_CIF_USD.CN','My nhap tu Trung Quoc'),('IMF/DOT/M.US.TMG_CIF_USD.W00','My nhap tat ca')]
o=[]
for s,t in S:
    u=f'https://api.db.nomics.world/v22/series/{s}?observations=1'
    d=json.load(urllib.request.urlopen(u,timeout=50))['series']['docs'][0]
    o+= [(s,t,p,v,'BEA qua DBnomics' if s[0]=='B' else 'IMF DOT qua DBnomics',u) for p,v in zip(d['period'],d['value']) if v not in (None,'NA')]
z=pd.DataFrame(o,columns='chuoi ten ky gia_tri nguon dia_chi'.split()); z.to_csv(D/'my_vi_mo.csv',index=False); print(z.groupby('chuoi').ky.agg(['min','max','size']))
