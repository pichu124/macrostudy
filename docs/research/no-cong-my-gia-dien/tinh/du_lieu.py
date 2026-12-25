"""Dựng du-lieu/*.csv từ tệp đã tải."""
import csv,json
from pathlib import Path
B=Path(__file__).resolve().parent.parent; F=B.parent/'fed/du-lieu'; D=B/'du-lieu'
def ghi(t,h,r):
    with open(D/t,'w',newline='') as f: w=csv.writer(f); w.writerow(h); w.writerows(r)
r=[x for x in csv.DictReader(open(F/'ngay.csv')) if x['my_2y'] and x['my_10y']]
H15='https://www.federalreserve.gov/datadownload/Output.aspx?rel=H15&filetype=zip'
ghi('lai_my_ngay.csv',['ngay','my_2y','my_10y','my_10y_thuc','nguon','dia_chi'],[[x['ngay'],x['my_2y'],x['my_10y'],x['my_10y_thuc'],'Fed H.15 (chép từ nhóm fed)',H15] for x in r])
(D/'ngay_hop_fed.csv').write_text((F/'ngay_hop_fed.csv').read_text())
L=list(csv.reader(open(B/'tai/kw.csv',errors='replace'))); i=[k for k,x in enumerate(L) if 'THREEFY1000.B' in ' '.join(x)][0]; h=L[i]
a=[k for k,x in enumerate(h) if 'THREEFY1000.B' in x][0]; b=[k for k,x in enumerate(h) if 'THREEFYTP1000.B' in x][0]
KW='https://www.federalreserve.gov/data/yield-curve-tables/feds200533.csv'
o=[]
for x in L[i+1:]:
    try: o.append([x[0],float(x[a]),float(x[b]),'Fed, mô hình Kim-Wright',KW])
    except Exception: pass
ghi('kim_wright.csv',['ngay','lai_10_nam','phan_bu_ky_han','nguon','dia_chi'],sorted(o))
OM='https://www.federalreserve.gov/monetarypolicy/openmarket.htm'
ghi('fed_doi_lai.csv',['dot','ngay_tang_dau','ngay_tang_cuoi','ghi_chu','nguon','dia_chi'],[
['2004-2006','2004-06-30','2006-06-29','ngày quyết định',"Fed",OM],['2015-2018','2015-12-16','2018-12-19','trang ghi ngày áp dụng 17/12/2015 và 20/12/2018; lùi một ngày về ngày họp','Fed',OM],
['2022-2023','2022-03-16','2023-07-26','trang ghi 17/3/2022 và 27/7/2023; lùi một ngày','Fed',OM],['2026','2026-09-16','','trang ghi 17/9/2026; lùi một ngày; chưa kết thúc','Fed',OM]])
d=json.load(open(B/'tai/weo_us.raw'))['series']['docs'][0]
ghi('no_cong_my.csv',['nam','no_tren_gdp_pct','nguon','dia_chi'],[[p,v,'IMF WEO 4/2025, qua DBnomics','https://db.nomics.world/IMF/WEO:2025-04/USA.GGXWDG_NGDP.pcent_gdp'] for p,v in zip(d['period'],d['value']) if v!='NA' and int(p)<=2024])
C='https://www.federalreserve.gov/econres/feds/files/2026031pap.pdf'
import re
u=[l.split(' ',1)[1].strip() for l in open(B/'tai/dia-chi.txt') if l.startswith('causal ')]; C=u[0] if u else C
ghi('uoc_luong_no.csv',['ma','diem_co_ban_moi_1_diem_no_gdp','dai_luong','cach','nguon','dia_chi'],[
['georgia_10n_thuc',2.58,'lãi thực 10 năm (p=0,11)','sự kiện bầu cử Georgia 1/2021, một ngày','Bhatt và cộng sự 2026, bảng 1',C],
['georgia_5n5n_thuc',3.96,'lãi thực 10 năm, tính từ 5 năm sau (p=0,05)','như trên','Bhatt và cộng sự 2026, bảng 1',C],
['georgia_hep',2.61,'lãi thực 10 năm, trong ngày','như trên, tới 12:50 ngày 6/1','Bhatt và cộng sự 2026, bảng 1',C],
['du_phong_cbo',4,'lãi 10 năm tính từ 5 năm sau','hồi quy theo dự phóng nợ của CBO 1985-2025','Bhatt và cộng sự 2026, bảng 3',C],
['plante',3,'lãi 10 năm tính từ 5 năm sau','hồi quy theo nợ/GDP','Plante, Richter, Zubairy 2026, dẫn trong Bhatt và cộng sự',C],
['bi',1.5,'phần bù kỳ hạn 10 năm','thông báo đấu thầu trái phiếu','Bi, Phillot, Zubairy 2026, dẫn trong Bhatt và cộng sự',C]])
A={l.split(' ',1)[0]:l.split(' ',1)[1].strip() for l in open(B/'tai/dia-chi.txt') if ' ' in l}
g=[('2010-03-01','',''),] ; g=[
('2011-03-01',1242,'cv3874'),('2011-12-20',1304,'btc1304'),('2012-07-01',1369,'moit1369'),('2012-12-22',1437,'moit1437'),('2013-08-01',1508.85,'hacin'),('2015-03-16',1622.01,'moit_2015'),
('2017-12-01',1720.65,'cv10292'),('2019-03-20',1864.44,'tn_ganh'),('2023-05-04',1920.3732,'m0405'),('2023-11-09',2006.79,'m0911'),('2024-10-11',2103.1159,'xd3cs'),('2025-05-10',2204.0655,'tn_1027'),('2026-11-01',2159.9037,'gd1111')]
ghi('gia_dien.csv',['tu_ngay','binh_quan_dong_kwh_chua_thue','nguon_tep','dia_chi'],[['2010-12-31',1077,'cv3874',A.get('cv3874','')]]+[[a,b,c,A.get(c,'')] for a,b,c in g])
ghi('gia_thanh.csv',['nam','gia_thanh','gia_ban_thuc_hien','nguon_tep','dia_chi'],[[2018,1727.41,1731.04,'cp2018',A['cp2018']],[2019,1848.85,1851.36,'cp2019',A['cp2019']],[2020,1826.22,round(394892.09/216.95,2),'cp2020',A['cp2020']],[2021,1859.90,1855.57,'cp2122',A['cp2122']],[2022,2032.26,1882.73,'cp2122',A['cp2122']],[2023,2088.90,1953.57,'cpsx2023',A['cpsx2023']]])
ghi('cpi_dien.csv',['ky','dien_sinh_hoat_pct','gop_cpi_diem','nguon','tep'],[['9 tháng 2024',8.08,0.27,'Cục Thống kê','nso_53351'],['cả năm 2024',7.68,0.25,'Cục Thống kê','nso_cpi_2025_01_pdf0'],['11 tháng 2025',7.43,0.36,'Cục Thống kê','nso_cpi_2025_12_pdf0']])
cu=[(50,1984),(100,2050),(200,2380),(300,2998),(400,3350),(9e9,3460)]; moi=[(100,1901),(200,2289),(400,2894),(700,3456),(9e9,3844)]
ghi('bieu_gia.csv',['bieu','nhom','toi_kwh','dong_kwh','nguon','dia_chi'],[['cu','sinh hoạt',int(a) if a<1e9 else '',b,'QĐ 1279/QĐ-BCT',A.get('qd1279','')] for a,b in cu]+[['moi','sinh hoạt',int(a) if a<1e9 else '',b,'QĐ 2892/QĐ-BCT',A['qd2892']] for a,b in moi]+[['cu','kinh doanh dưới 6 kV, giờ bình thường','',3152,'QĐ 1279/QĐ-BCT',A.get('qd1279','')],['moi','kinh doanh hạ áp, giờ bình thường','',3089,'QĐ 2892/QĐ-BCT',A['qd2892']],['cu','kinh doanh dưới 6 kV, cao điểm','',5422,'QĐ 1279/QĐ-BCT',''],['moi','kinh doanh hạ áp, cao điểm','',5313,'QĐ 2892/QĐ-BCT',A['qd2892']],['cu','nhà trẻ, mẫu giáo dưới 6 kV','',2072,'QĐ 1279/QĐ-BCT',''],['moi','cơ sở giáo dục hạ áp','',2030,'QĐ 2892/QĐ-BCT',A['qd2892']]])
