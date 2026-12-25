"""du-lieu/*.csv -> ket-qua.json. Chạy: python3 -I b_tinh.py (cần numpy)"""
import csv,json,hashlib,math
from pathlib import Path
import numpy as np
G=Path(__file__).resolve().parent.parent
def doc(t): return list(csv.DictReader(open(G/'du-lieu'/t,encoding='utf-8')))
R=[]
def ra(id,gt,dv,cach,ky,n,kc=None,gc=None,lam=2):
    o=dict(id=id,gia_tri=round(gt,lam),don_vi=dv,cach=cach,ky=ky,n=n,khong_chac=dict(thap=round(kc[0],lam),cao=round(kc[1],lam),kieu=kc[2]) if kc else None,dung_ket_noi=False)
    if gc:o['ghi_chu']=gc
    R.append(o); return gt
S={(int(r['nam']),r['nhom'],r['khoan']):float(r['nghin_dong_nguoi_thang']) for r in doc('ksms_chi_tieu.csv')}
W={(r['nuoc'],r['ma'],int(r['nam'])):float(r['gia_tri']) for r in doc('nhtg_chi_so.csv')}
V={(r['ma'],r['muc']):r['gia_tri'] for r in doc('so_trich_loi_van.csv')}; v=lambda a,b:float(V[(a,b)])
Q=[f'nhom{i}' for i in range(1,6)]; NAM=list(range(2010,2025,2))
HEP=['an_ngoai','giao_duc','van_hoa']; RONG=HEP+['y_te','di_lai','khac']
f=lambda y,g,k:sum(S[(y,g,a)] for a in k)
# luật loại năm
lech={y:max(abs(f(y,g,['an_uong_hut','khong_an_uong'])/S[(y,g,'tong')]-1)*100 for g in Q) for y in NAM}
for y in NAM: ra(f'13_lech_tong_{y}',lech[y],'% lệch lớn nhất','cộng ăn uống và không phải ăn uống, so với tổng in',str(y),5,lam=1)
TOT=[y for y in NAM if lech[y]<=2]
def hq(nam,k,nhom=Q,x='thu_nhap'):
    X=[];Y=[]
    for y in nam:
        a=np.array([math.log(S[(y,g,x)]) for g in nhom]);b=np.array([math.log(f(y,g,k)) for g in nhom])
        X+=list(a-a.mean());Y+=list(b-b.mean())
    X=np.array(X);Y=np.array(Y);return float((X*Y).sum()/(X*X).sum())
def khoang(nam,k): 
    z=[hq([a for a in nam if a!=y],k) for y in nam]+[hq(nam,k,[h for h in Q if h!=g]) for g in Q]
    return min(z),max(z),'bỏ lần lượt từng năm, từng nhóm'
dv='% chi / +1% thu nhập'; ky=', '.join(map(str,TOT))
ra('13_A_hep',hq(TOT,HEP),dv,'A: 5 nhóm thu nhập, hằng số riêng từng năm; ăn ngoài + giáo dục + văn hóa',ky,5*len(TOT),khoang(TOT,HEP))
ra('13_A_rong',hq(TOT,RONG),dv,'A, thêm y tế, đi lại, khoản khác',ky,5*len(TOT),khoang(TOT,RONG))
for a in HEP+['y_te','di_lai','khac']: ra(f'13_A_{a}',hq(TOT,[a]),dv,'A, riêng một khoản',ky,5*len(TOT),khoang(TOT,[a]))
ra('13_A_giu_2020',hq(sorted(TOT+[2020]),HEP),dv,'A, giữ năm 2020 bị lỗi tổng','2010–2020, 2024',5*len(TOT)+5)
ra('13_A_moi_nam',hq(NAM,HEP),dv,'A, giữ cả 2020 và 2022','2010–2024',40)
ra('13_A_2024',hq([2024],HEP),dv,'A, riêng 2024','2024',5)
ra('13_A_2010',hq([2010],HEP),dv,'A, riêng 2010','2010',5)
ra('13_khong_gao',hq(TOT,['luong_thuc']),dv,'phép thử phải gần 0: lương thực',ky,5*len(TOT),khoang(TOT,['luong_thuc']))
def cpi(y): return W[('VNM','FP.CPI.TOTL',y)]
def B(g,a,b,k):
    gg='chung' if g=='chung' else g
    return math.log(f(b,gg,k)/f(a,gg,k)*cpi(a)/cpi(b))/math.log(S[(b,gg,'thu_nhap')]/S[(a,gg,'thu_nhap')]*cpi(a)/cpi(b))
for g,t in (('chung','ca_nuoc'),('thanh_thi','thanh_thi'),('nong_thon','nong_thon')):
    ra(f'13_B_{t}',B(g,2010,2024,HEP),dv,'B: đổi theo thời gian, trừ CPI chung','2010–2024',2)
    ra(f'13_B_{t}_2018',B(g,2010,2018,HEP),dv,'B: tới trước dịch','2010–2018',2)
    ra(f'13_B_{t}_rong',B(g,2010,2024,RONG),dv,'B, dịch vụ rộng','2010–2024',2)
for a in(2012,2018): ra(f'13_B_ca_nuoc_{a}_2024',B('chung',a,2024,HEP),dv,'B: chỉ đổi năm đầu, để xem số có đứng vững không',f'{a}–2024',2)
C={y:math.log(f(y,'thanh_thi',HEP)/f(y,'nong_thon',HEP))/math.log(S[(y,'thanh_thi','thu_nhap')]/S[(y,'nong_thon','thu_nhap')]) for y in NAM}
ra('13_C_hep',float(np.mean(list(C.values()))),dv,'C: chênh thành thị – nông thôn, bình quân 8 năm','2010–2024',8,(min(C.values()),max(C.values()),'thấp nhất, cao nhất trong 8 năm'))
ra('13_C_gao',float(np.mean([math.log(S[(y,'thanh_thi','luong_thuc')]/S[(y,'nong_thon','luong_thuc')])/math.log(S[(y,'thanh_thi','thu_nhap')]/S[(y,'nong_thon','thu_nhap')]) for y in NAM])),dv,'C với lương thực, phải gần 0','2010–2024',8)
for g in Q+['thanh_thi','nong_thon']: ra(f'13_ty_trong_2024_{g}',f(2024,g,HEP)/f(2024,g,['an_uong_hut','khong_an_uong'])*100,'% chi đời sống','dịch vụ hẹp trong chi đời sống','2024',1,lam=1)
ra('13_gap_nhom5_nhom1',f(2024,'nhom5',HEP)/f(2024,'nhom1',HEP),'lần','chi dịch vụ hẹp nhóm giàu nhất so với nghèo nhất','2024',1,lam=1)
# 2026
an=v('tang_doanh_thu_11t_2026','Dịch vụ lưu trú, ăn uống');pg=v('cpi_bq_11t_2026','Ăn uống ngoài gia đình')
ra('13_an_uong_gia',pg,'%','CPI ăn uống ngoài gia đình, bình quân 11 tháng','11 tháng 2026',1,lam=1)
ra('13_an_uong_thuc',((1+an/100)/(1+pg/100)-1)*100,'%','doanh thu lưu trú, ăn uống chia giá ăn ngoài','11 tháng 2026',1,lam=1)
tn=ra('13_thu_nhap_thuc_2026',((1+v('thu_nhap_ld_9t_2026','tăng')/100)/(1+v('cpi_bq_9t_2026','chung')/100)-1)*100,'%','thu nhập bình quân người lao động chia CPI','9 tháng 2026',1,lam=1)
ra('13_gtgt_8_len_10',(110/108-1)*100,'%','giá thanh toán tăng nếu người bán chuyển hết phần thuế từ 8% lên 10%','từ 1/1/2027',1,lam=1)
def nam9(k): return [float(x.replace('.','').replace(',','.')) for x in V[('doanh_thu_9t_2026_dong',k)].split('|')[:6]]
dvu=[nam9(k) for k in('Dịch vụ lưu trú, ăn uống','Du lịch lữ hành','Dịch vụ khác')]
T=sum(x[2] for x in dvu);T0=sum(x[2]/(1+x[5]/100) for x in dvu)
ra('13_dich_vu_9t_tang',(T/T0-1)*100,'%','lưu trú ăn uống + lữ hành + dịch vụ khác','9 tháng 2026',3,lam=1)
kh=v('xk_du_lich_9t_2026','tỷ USD')*v('ty_gia_ban_30_9_2026','Vietcombank')/1000;kh0=kh/(1+v('xk_du_lich_9t_2026','tăng')/100)
ra('13_khach_quoc_te_ty_trong_tran',kh/T*100,'%','trần: coi mọi khoản khách quốc tế chi đều rơi vào ba nhóm dịch vụ','9 tháng 2026',1,gc='đổi ra đồng theo giá bán 30/9/2026; khách còn mua hàng và vé bay nên số thật thấp hơn',lam=0)
ra('13_khach_quoc_te_dong_gop_tran',(kh-kh0)/(T-T0)*100,'% phần tăng','như trên, coi tỷ giá không đổi','9 tháng 2026',1,lam=0)
b={int(r['nam']):r for r in doc('ban_le.csv')}
ra('13_ban_le_an_uong_22_24',(float(b[2024]['luu_tru_an_uong'])/float(b[2022]['luu_tru_an_uong'])-1)*100,'%','doanh thu lưu trú, ăn uống','2022–2024',1,lam=0)
for y in(2020,2022): ra(f'13_an_ngoai_{y}',S[(y,'chung','an_ngoai')],'nghìn đồng/người/tháng','hộ khai chi ăn ngoài, cả nước',str(y),1,gc='bảng in năm này có lỗi cộng (xem 13_lech_tong)',lam=1)
ra('13_ksms_an_ngoai_22_24',(S[(2024,'chung','an_ngoai')]/S[(2022,'chung','an_ngoai')]-1)*100,'%','hộ khai chi ăn ngoài, theo đầu người','2022–2024',1,lam=0)
# THẺ 14
cb={int(r['nam']):float(r['phan_nghin']) for r in doc('ty_suat_sinh_tho.csv') if r['khu_vuc']=='chung'}
sinh={y:cb[y]*W[('VNM','SP.POP.TOTL',y)]/1e9 for y in cb}
for y in range(2019,2026): ra(f'14_sinh_{y}',sinh[y],'triệu trẻ','tỷ suất sinh thô × dân số',str(y),1)
ks=v('khai_sinh_2025','trong 365 ngày')/v('khai_sinh_2025','tỷ lệ đăng ký')*100/1e6
ra('14_sinh_2025_ho_tich',ks,'triệu trẻ','khai sinh chia tỷ lệ đăng ký','2025',1)
tc=(.75*sinh[2019]+sum(sinh[y] for y in range(2020,2024))+.25*sinh[2024])
ra('14_khong_doi_chieu_0_4',(tc/(v('dieu_tra_1_4_2024','0-4 tuổi')/1e6)-1)*100,'% lệch','phép thử phải gần 0: cộng số sinh so với điều tra 1/4/2024','4/2019–3/2024',1,lam=1)
kb={}
for t,g in(('cao',1.0),('thap',.97)):
    s=dict(sinh)
    for y in range(2026,2031): s[y]=s[y-1]*g
    kb[t]=s
A5={(int(r['nam']),int(r['tuoi'])):int(r['nguoi'])/1e6 for r in doc('nhtg_dan_so_tung_tuoi.csv')}
nh04=sum(A5[(2024,t)] for t in range(5))
KD='chuỗi trượt ngưỡng 5% đặt trước (14_nhtg_lech_0_4_2024): không dùng mức tuyệt đối'
ra('14_nhtg_0_4_2024',nh04,'triệu trẻ','cộng dân số 0–4 tuổi, Ngân hàng Thế giới','2024',5,gc=KD)
ra('14_nhtg_lech_0_4_2024',(nh04/(v('dieu_tra_1_4_2024','0-4 tuổi')/1e6)-1)*100,'% lệch','Ngân hàng Thế giới so với điều tra 1/4/2024','2024',1,gc='ngưỡng đặt trước là 5%',lam=1)
def p35(s,S0): return sum(s[S0-k] for k in(3,4,5))
def w35(S0): return sum(A5[(y,t)] for y in(S0,S0+1) for t in(3,4,5))/2
for S0 in range(2025,2031):
    a,c=p35(kb['thap'],S0),p35(kb['cao'],S0); n=f'{S0}–{S0+1}'
    ra(f'14_tre_3_5_{S0}',(a+c)/2,'triệu trẻ','cộng số sinh ba năm; Cục Thống kê','năm học '+n,3,(a,c,'hai kịch bản số sinh từ 2026') if a!=c else None)
    ra(f'14_tre_3_5_{S0}_nhtg',w35(S0),'triệu trẻ','dân số từng tuổi, Ngân hàng Thế giới','năm học '+n,3,gc=KD)
for e in(2026,2027,2028,2029,2030):
    ra(f'14_doi_3_5_{e}',(p35(kb['cao'],e)/p35(kb['cao'],2025)-1)*100,'% so với năm học 2025–2026','cộng số sinh','năm học '+f'{e}–{e+1}',3,((p35(kb['thap'],e)/p35(kb['cao'],2025)-1)*100,(p35(kb['cao'],e)/p35(kb['cao'],2025)-1)*100,'hai kịch bản số sinh') if e>2028 else None,lam=1)
    ra(f'14_doi_3_5_{e}_nhtg',(w35(e)/w35(2025)-1)*100,'% so với năm học 2025–2026','Ngân hàng Thế giới','năm học '+f'{e}–{e+1}',3,lam=1)
for y in range(2025,2031):
    a,c=[sum(kb[t][y-k] for k in range(6)) for t in('thap','cao')]
    ra(f'14_tre_0_5_{y}',(a+c)/2,'triệu trẻ','cộng số sinh sáu năm','cuối '+str(y),6,(a,c,'hai kịch bản số sinh từ 2026') if a!=c else None)
    ra(f'14_tre_0_5_{y}_nhtg',sum(A5[(z,t)] for z in(y,y+1) for t in range(6))/2,'triệu trẻ','Ngân hàng Thế giới','cuối '+str(y),6,gc=KD)
g=lambda m,k:v(m,k)
ra('14_tu_du_thao',g('tre_mam_non_du_thao_2025','ngoài công lập')/g('tre_mam_non_du_thao_2025','tổng')*100,'% trẻ ở trường ngoài công lập','chia thẳng','năm học 2023–2024',1,gc='nguồn khác nêu 24,9% cho cùng năm học (h61, chưa mở được)',lam=0)
ra('14_tu_2025_2026',g('tre_mam_non_2025_2026','ngoài công lập')/g('tre_mam_non_2025_2026','tổng')*100,'% trẻ ở trường ngoài công lập','chia thẳng','năm học 2025–2026',1,lam=0)
ra('14_tong_tre_doi',(g('tre_mam_non_2025_2026','tổng')/g('tre_mam_non_2024_2025','tổng')-1)*100,'%','4,91 triệu so với 4,76 triệu','2024–2025 tới 2025–2026',1,gc='hai kỳ có thể đếm hai phạm vi khác nhau',lam=1)
for m in('tphcm_7_2026','tphcm_11_2026'): ra(f'14_{m}_tu',(1-g(m,'công lập')/g(m,'tổng'))*100,'% trẻ ngoài công lập, TP.HCM','chia thẳng',m[6:].replace('_','/'),1,lam=1)
ra('14_tphcm_tong_doi',(g('tphcm_11_2026','tổng')/g('tphcm_7_2026','tổng')-1)*100,'%','11/2026 so với 7/2026','2026',1,gc='đầu năm học thường chưa đủ trẻ và chưa đủ cơ sở báo cáo',lam=0)
K=lambda m,y:W[('KOR',m,y)]
tu={y:K('SE.PRE.ENRL',y)*K('SE.PRE.PRIV.ZS',y)/100 for y in(2013,2018)};co={y:K('SE.PRE.ENRL',y)-tu[y] for y in tu}
ra('14_han_tong',(K('SE.PRE.ENRL',2018)/K('SE.PRE.ENRL',2013)-1)*100,'%','tổng trẻ mẫu giáo Hàn Quốc','2013–2018',2,lam=0)
ra('14_han_tu',(tu[2018]/tu[2013]-1)*100,'%','trẻ trường tư Hàn Quốc','2013–2018',2,lam=0)
ra('14_han_cong',(co[2018]/co[2013]-1)*100,'%','trẻ trường công Hàn Quốc','2013–2018',2,lam=0)
ra('14_ho_tro_so_hoc_phi',180/3000*100,'% số tiền phụ huynh trả','180.000 đồng hỗ trợ ở TP.HCM chia 3 triệu đồng một lớp tư thu mỗi tháng, gồm tiền ăn','2023 và 2025–2026',1,gc='một lớp duy nhất, chỉ để thấy cỡ',lam=0)
ra('14_vi_du_100_tre',100+next(x['gia_tri'] for x in R if x['id']=='14_doi_3_5_2028'),'trẻ','ví dụ: trường đang có 100 trẻ 3–5 tuổi, giữ nguyên phần của mình; không phải dự báo cho một trường','năm học 2028–2029',1,lam=0)
o={'phuong_phap_sha256':hashlib.sha256((G/'phuong-phap.md').read_bytes()).hexdigest(),'so':R}
(G/'ket-qua.json').write_text(json.dumps(o,ensure_ascii=False,indent=1),'utf-8')
for x in R: print(x['id'],x['gia_tri'],(x['khong_chac'] or {}).get('thap',''),(x['khong_chac'] or {}).get('cao',''),x['don_vi'],x['ky'])
