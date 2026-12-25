import json,re,csv
from pathlib import Path
B=Path(__file__).resolve().parent.parent
M='JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split()
U='https://www.federalreserve.gov/releases/h10/hist/dat00_ja.htm'
R=[(f'20{y}-{M.index(m)+1:02d}-{int(d):02d}',float(v)) for d,m,y,v in re.findall(r'(\d+)-([A-Z]{3})-(\d\d)\n+\s*([\d.]+)',(B/'van-ban/h10jp.txt').read_text())]
def luu(n,rows,ng,dc):
    with open(B/'du-lieu'/n,'w',newline='') as f:
        w=csv.writer(f); w.writerow(['ky','gia_tri','nguon','dia_chi']); w.writerows([*r,ng,dc] for r in rows)
luu('yen_moi_usd.csv',[r for r in R if r[0]>='2020-12-01'],'Fed H.10',U)
def dbn(f,code=None):
    for x in json.load(open(B/'tai'/f))['series']['docs']:
        if code is None or x['series_code']==code: return [(p,float(v)) for p,v in zip(x['period'],x['value']) if v not in('NA',None)]
J=dbn('ecb_M.JP.JPY.4F.BB.JP10YT_RR.YLDA.json'); luu('jgb10.csv',[r for r in J if r[0]>='2020-01'],'ECB qua DBnomics','https://db.nomics.world/ECB/FM/M.JP.JPY.4F.BB.JP10YT_RR.YLDA')
C={k:dbn('STATJP_CPIm.json',c) for k,c in(('chung','001'),('loi','733'),('loi_loi','740'))}
for k,v in C.items(): luu(f'cpi_{k}.csv',[r for r in v if r[0]>='2019-01'],'Cục Thống kê Nhật Bản qua DBnomics','https://db.nomics.world/STATJP/CPIm')
T=dbn('STATJP_MIm.json','M.UR.B.PCT.SA'); luu('that_nghiep.csv',[r for r in T if r[0]>='2019-01'],'Cục Thống kê Nhật Bản qua DBnomics','https://db.nomics.world/STATJP/MIm/M.UR.B.PCT.SA')
so=[]
def a(i,g,dv,cach,ky,n=1,**k): so.append(dict(id=i,gia_tri=round(g,2),don_vi=dv,cach=cach,ky=ky,n=n,khong_chac=None,dung_ket_noi=False,**k))
d=dict(R); L=R[-1]
a('jp_yen_moi',L[1],'yên/USD','số cuối trong H.10',L[0])
a('jp_yen_cuoi_2025',d['2025-12-31'],'yên/USD','H.10','2025-12-31')
a('jp_yen_dinh_2026',max(v for k,v in R if k>='2026'),'yên/USD','cao nhất 2026, trưa New York',max((v,k) for k,v in R if k>='2026')[1])
a('jp_yen_sau_can_thiep',d['2026-08-03'],'yên/USD','thấp nhất từ 29/7 tới 10/8',min((v,k) for k,v in R if '2026-07-29'<=k<='2026-08-10')[1])
a('jp_yen_manh_len_can_thiep',(d['2026-07-29']/d['2026-08-03']-1)*100,'%','yên lên giá so với USD, 29/7 tới 3/8','2026-07-29/2026-08-03')
a('jp_yen_doi_2026',(d['2025-12-31']/L[1]-1)*100,'%','giá trị yên tính bằng USD, cuối 2025 tới nay','2025-12-31/'+L[0])
a('jp_yen_doi_tu_2020',(d['2020-12-31']/L[1]-1)*100,'%','giá trị yên tính bằng USD, cuối 2020 tới nay','2020-12-31/'+L[0])
j=dict(J)
a('jp_10nam_moi',J[-1][1],'%','bình quân tháng',J[-1][0]); a('jp_10nam_truoc',J[-2][1],'%','bình quân tháng',J[-2][0])
a('jp_10nam_dinh',max(v for k,v in J if k>='2026'),'%','bình quân tháng cao nhất 2026',max((v,k) for k,v in J if k>='2026')[1])
a('jp_10nam_nam_truoc',j['2025-11'],'%','bình quân tháng','2025-11')
for k,v in C.items():
    q=dict(v); m=v[-1][0]; y=f'{int(m[:4])-1}{m[4:]}'; p=[x for x in v][-2][0]; py=f'{int(p[:4])-1}{p[4:]}'
    a(f'jp_cpi_{k}',(q[m]/q[y]-1)*100,'% so với cùng kỳ','chỉ số/chỉ số cùng tháng năm trước - 1',m); a(f'jp_cpi_{k}_truoc',(q[p]/q[py]-1)*100,'% so với cùng kỳ','như trên',p)
a('jp_that_nghiep',T[-1][1],'%','đã trừ mùa vụ',T[-1][0]); a('jp_that_nghiep_truoc',T[-2][1],'%','đã trừ mùa vụ',T[-2][0])
c=[x for x in so if x['id']=='jp_cpi_loi'][0]['gia_tri']
a('jp_ls_thuc',1.5-c,'điểm %','lãi suất 1,5% trừ CPI không gồm thực phẩm tươi tháng 10/2026','2026-12')
D=json.load(open(B/'tai/dm_GGXWDG_NGDP.json'))['values']['GGXWDG_NGDP']['JPN']
luu('no_cong_gdp.csv',[(k,v) for k,v in D.items() if int(k)>=2015],'IMF DataMapper, WEO 10/2026','https://www.imf.org/external/datamapper/GGXWDG_NGDP/JPN')
a('jp_no_2022',D['2022'],'% GDP','IMF WEO 10/2026','2022'); a('jp_no_2026',D['2026'],'% GDP','IMF WEO 10/2026, dự báo','2026')
G=json.load(open(B/'tai/dm_NGDP_RPCH.json'))['values']['NGDP_RPCH']['JPN']
a('jp_gdp_2025',G['2025'],'%','IMF WEO 10/2026','2025'); a('jp_gdp_2026',G['2026'],'%','IMF WEO 10/2026, dự báo','2026'); a('jp_gdp_2027',G['2027'],'%','IMF WEO 10/2026, dự báo','2027')
P=json.load(open(B/'tai/dm_PCPIPCH.json'))['values']['PCPIPCH']['JPN']
a('jp_cpi_nam_2026',P['2026'],'%','IMF WEO 10/2026, dự báo','2026'); a('jp_cpi_nam_2027',P['2027'],'%','IMF WEO 10/2026, dự báo','2027')
x,y,z=d['2026-07-29'],d['2026-08-03'],L[1]; a('jp_yen_mat_lai',(z-y)/(x-y)*100,'%','phần tăng sau can thiệp đã mất lại',L[0])
json.dump({'phuong_phap_sha256':None,'so':so},open(B/'ket-qua.json','w'),ensure_ascii=False,indent=1)
for x in so: print(x['id'],x['gia_tri'],x['don_vi'],x['ky'])
