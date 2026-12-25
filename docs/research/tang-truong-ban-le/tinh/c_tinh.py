"""Mọi phép tính của thẻ 28 và 29. Chạy: python3 tinh/c_tinh.py (dưới 1 phút, không cần mạng)."""
import csv,json,hashlib,math
from pathlib import Path
import numpy as np
G=Path(__file__).resolve().parent.parent
SO=[]
def ghi(id,v,dv,cach,ky,n,kc=None,gc=None):
    r=dict(id=id,gia_tri=round(float(v),3),don_vi=dv,cach=cach,ky=ky,n=int(n),khong_chac=kc,dung_ket_noi=False)
    if gc: r['ghi_chu']=gc
    SO.append(r)
D={}
for r in csv.DictReader(open(G/'du-lieu/tinh_63_2020_2024.csv')): D[r['tinh'],r['muc']]=np.array([float(r[y]) for y in ('2020','2021','2022','2023','2024')])
T=sorted({t for t,_ in D}); Y=[2020,2021,2022,2023,2024]
def ols(y,X,nhom):
    """bình phương nhỏ nhất, sai số gộp theo nhóm; trả hệ số cột đầu, thấp, cao"""
    X=np.asarray(X,float); y=np.asarray(y,float); inv=np.linalg.pinv(X.T@X); b=inv@X.T@y; u=y-X@b
    S=np.zeros((X.shape[1],)*2); gs=sorted(set(nhom)); nhom=np.array(nhom)
    for g in gs:
        s=X[nhom==g].T@u[nhom==g]; S+=np.outer(s,s)
    k=len(gs); V=inv@S@inv*k/(k-1)*(len(y)-1)/max(1,len(y)-np.linalg.matrix_rank(X))
    se=math.sqrt(V[0,0]); return b[0],b[0]-2.0*se,b[0]+2.0*se
def bang(yf,xfs,nam,tinh_fe=True,loc=None,cat=None):
    rows=[]
    for t in T:
        for a in nam:
            i=a-2020
            try: y=yf(t,i); x=[f(t,i) for f in xfs]
            except (KeyError,IndexError): continue
            if any(v is None or not np.isfinite(v) for v in [y,*x]): continue
            if loc and not loc(t,i,y,x): continue
            rows.append((t,a,y,*x))
    if cat:
        v=np.array([r[3] for r in rows]); lo,hi=np.quantile(v,[cat/2,1-cat/2]); rows=[r for r in rows if lo<=r[3]<=hi]
    X=[[*r[3:]]+[1.0*(r[1]==a) for a in nam]+([1.0*(r[0]==t) for t in T[1:]] if tinh_fe else []) for r in rows]
    return (*ols([r[2] for r in rows],X,[r[0] for r in rows]),len(rows))
def pt(k): return lambda t,i: (D[t,k][i]/D[t,k][i-1]-1)*100 if i>=1 else None
def gop(k,lech=0):
    def f(t,i):
        j=i+lech
        if j<1 or j>4: return None
        return (D[t,k][j]-D[t,k][j-1])/D[t,'grdp_hh'][j-1]*100
    return f
tang=lambda t,i:D[t,'tang_grdp'][i]-100
nong=lambda t,i:D[t,'tang_nong'][i]-100
def hq(id,mo,r,ky,dv='điểm % tăng trưởng GRDP khi vốn tăng thêm bằng 1% GRDP',gc=None):
    ghi(id,r[0],dv,mo,ky,r[3],dict(thap=round(r[1],3),cao=round(r[2],3),kieu='khoảng 95%, '+('sai số gộp theo tỉnh' if '63 tỉnh' in mo or 'Như A' in mo and '28_A8' not in id or 'Như E1' in mo or id in('28_Z1','28_Z2','28_A9_tu_nhan','29_E1z') else 'sai số chịu được phương sai đổi, mẫu nhỏ')),gc); print(id,[round(z,3) for z in r])
N=[2021,2022,2023,2024]; x=[gop('von_nn')]
hq('28_A1','63 tỉnh: tăng GRDP thực theo phần tăng vốn khu vực Nhà nước (chia GRDP), có tỉnh và năm',bang(tang,x,N),'2021-2024')
hq('28_A2','Như A1, không có cột tỉnh',bang(tang,x,N,False),'2021-2024')
hq('28_A3','Như A1, bỏ 2021',bang(tang,x,[2022,2023,2024]),'2022-2024')
hq('28_A4','Như A1, bỏ 2021 và 2022',bang(tang,x,[2023,2024]),'2023-2024')
hq('28_A5','Như A1, thêm vốn ngoài Nhà nước và vốn nước ngoài',bang(tang,[gop('von_nn'),gop('von_tn'),lambda t,i:gop('von_fdi')(t,i) if (t,'von_fdi') in D else 0.0],N),'2021-2024')
hq('28_A6','Như A1, thêm vốn năm trước; hệ số của năm nay',bang(tang,[gop('von_nn'),gop('von_nn',-1)],[2022,2023,2024]),'2022-2024')
hq('28_A6b','Như A6, hệ số của vốn năm trước',bang(tang,[gop('von_nn',-1),gop('von_nn')],[2022,2023,2024]),'2022-2024')
hq('28_A7','Như A1, bỏ 5% giá trị ngoài cùng',bang(tang,x,N,cat=.05),'2021-2024')
hq('28_Z1','Phép thử phải ra 0: vốn năm sau với tăng trưởng năm nay',bang(tang,[gop('von_nn',1)],[2021,2022,2023]),'2021-2023')
hq('28_Z2','Phép thử phải ra 0: vốn Nhà nước với tăng trưởng nông nghiệp',bang(nong,x,N),'2021-2024')
hq('28_A9_tu_nhan','Đối chiếu: vốn ngoài Nhà nước thay cho vốn Nhà nước',bang(tang,[gop('von_tn')],N),'2021-2024')
# A8
chuan=lambda s:' '.join(s.replace('TP.','').replace('Thành phố','').split())
B9=list(csv.DictReader(open(G/'du-lieu/bieu_9t2026_tinh.csv')))
gr={chuan(r['tinh']):float(r['gia_tri_1'])-100 for r in B9 if r['bang'].startswith('3.')}
vn={chuan(r['tinh']):(float(r['gia_tri_1']),float(r['gia_tri_2'])-100) for r in B9 if r['bang'].startswith('21.') and chuan(r['tinh']) in gr}
GH={'Tuyên Quang':'Hà Giang,Tuyên Quang','Lào Cai':'Lào Cai,Yên Bái','Thái Nguyên':'Thái Nguyên,Bắc Kạn','Phú Thọ':'Phú Thọ,Vĩnh Phúc,Hòa Bình','Bắc Ninh':'Bắc Ninh,Bắc Giang','Hưng Yên':'Hưng Yên,Thái Bình','Hải Phòng':'Hải Phòng,Hải Dương','Ninh Bình':'Ninh Bình,Hà Nam,Nam Định','Quảng Trị':'Quảng Trị,Quảng Bình','Đà Nẵng':'Đà Nẵng,Quảng Nam','Quảng Ngãi':'Quảng Ngãi,Kon Tum','Gia Lai':'Gia Lai,Bình Định','Khánh Hòa':'Khánh Hòa,Ninh Thuận','Lâm Đồng':'Lâm Đồng,Đắk Nông,Bình Thuận','Đắk Lắk':'Đắk Lắk,Phú Yên','Hồ Chí Minh':'Thành phố Hồ Chí Minh,Bình Dương,Bà Rịa - Vũng Tàu','Đồng Nai':'Đồng Nai,Bình Phước','Tây Ninh':'Tây Ninh,Long An','Cần Thơ':'Cần Thơ,Sóc Trăng,Hậu Giang','Vĩnh Long':'Vĩnh Long,Bến Tre,Trà Vinh','Đồng Tháp':'Đồng Tháp,Tiền Giang','Cà Mau':'Cà Mau,Bạc Liêu','An Giang':'An Giang,Kiên Giang','Huế':'Thừa Thiên - Huế'}
def gdp24(t): return sum(D[u,'grdp_hh'][4] for u in GH.get(t,t).split(','))
def tang24(t):
    a=[(D[u,'grdp_ss'][3],D[u,'grdp_ss'][4]) for u in GH.get(t,t).split(',')]; return (sum(z[1] for z in a)/sum(z[0] for z in a)-1)*100
K=sorted(vn); w=csv.writer(open(G/'du-lieu/tinh_9t2026.csv','w',newline='')); w.writerow(['tinh','tang_grdp_9t2026_%','von_ngan_sach_9t2026_ty','tang_von_%','grdp_2024_ty','von_tang_them_%_grdp','tang_grdp_2024_%','nguon','dia_chi'])
y8,x8,p8,q8=[],[],[],[]
for t in K:
    v,g=vn[t]; dx=(v-v/(1+g/100))/gdp24(t)*100
    y8.append(gr[t]);x8.append(dx);p8.append(g);q8.append(tang24(t)); w.writerow([t,round(gr[t],2),round(v,1),round(g,2),round(gdp24(t),0),round(dx,3),round(tang24(t),2),'Cục Thống kê, biểu 9 tháng 2026 và sách 63 tỉnh','https://www.nso.gov.vn/wp-content/uploads/2026/10/02.-Bieu-thang-9-ngay-02.10.2026.xlsx'])
def don(y,cols):
    X=np.column_stack([*cols,np.ones(len(y))]); return (*ols(y,X,list(range(len(y)))),len(y))
hq('28_A8','9 tháng 2026, các tỉnh có số: tăng GRDP theo vốn ngân sách tăng thêm (chia GRDP 2024)',don(y8,[x8]),'9 tháng 2026')
hq('28_A8b','Như A8, thêm tăng trưởng năm 2024 của tỉnh',don(y8,[x8,q8]),'9 tháng 2026')
hq('28_A8c','Như A8 nhưng dùng % tăng của vốn',don(y8,[p8]),'9 tháng 2026','điểm % khi vốn tăng thêm 1%')
hq('28_A8z','Phép thử phải ra 0: tăng trưởng năm 2024 theo vốn tăng thêm năm 2026',don(q8,[x8]),'2024 và 9 tháng 2026')
# B1 cộng sổ
tt=dict(td=62.59,tl=30.80); xk,nk=None,None
WB={}
for r in csv.DictReader(open(G/'du-lieu/ngan_hang_the_gioi.csv')): WB.setdefault(r['chi_so'],{})[int(r['nam'])]=float(r['gia_tri'])
gdp=WB['NY.GDP.MKTP.CN'];sx=WB['NE.EXP.GNFS.CN'];sm=WB['NE.IMP.GNFS.CN']; nam=max(set(gdp)&set(sx)&set(sm))
SX,SM=sx[nam]/gdp[nam]*100,sm[nam]/gdp[nam]*100; print('ty trong',nam,SX,SM,WB['NE.CON.TOTL.KN'].get(2025))
ghi('28_ty_trong_xk',SX,'% GDP','Xuất khẩu hàng hóa và dịch vụ chia GDP, giá hiện hành',str(nam),1); ghi('28_ty_trong_nk',SM,'% GDP','Nhập khẩu hàng hóa và dịch vụ chia GDP',str(nam),1)
B1=dict(td=62.59*8.51/100,tl=30.80*17.88/100,xk=SX*21.29/100,nk=-SM*27.19/100)
for k,ten in dict(td='Tiêu dùng cuối cùng',tl='Tích lũy tài sản (gồm cả hàng tồn kho)',xk='Xuất khẩu',nk='Nhập khẩu (trừ đi)').items():
    ghi('28_B1_'+k,B1[k],'điểm %',f'{ten}: tỷ trọng năm 2025 × mức tăng thực 9 tháng 2026','9 tháng 2026',1,None,'Gần đúng: tỷ trọng theo giá hiện hành, mức tăng theo giá 2020')
ghi('28_B1_rong',B1['xk']+B1['nk'],'điểm %','Xuất khẩu trừ nhập khẩu','9 tháng 2026',1)
ghi('28_B1_tong',sum(B1.values()),'điểm %','Tổng bốn phần, để so với 9,01%','9 tháng 2026',1); print(B1,sum(B1.values()))
# đầu tư công cộng sổ: phần tăng thêm chia GDP
# vốn ngân sách 9T2026 661,81 nghìn tỷ, tăng 19,03%
# B2
g=WB['NY.GDP.MKTP.KN'];e=WB['NE.EXP.GNFS.KN'];im=WB['NE.IMP.GNFS.KN']
gr_=lambda s:{y:(s[y]/s[y-1]-1)*100 for y in s if y-1 in s}
gg,ge=gr_(g),gr_(e); ys=[y for y in sorted(gg) if y in ge and y-1 in gg and y-1 in ge]
def b2(ys,lech=0):
    yy=[y for y in ys if y+lech in ge and y+lech-1 in ge]
    return don([gg[y]-gg[y-1] for y in yy],[[ge[y+lech]-ge[y+lech-1] for y in yy]])
u='điểm % tăng GDP khi tăng xuất khẩu nhanh thêm 1 điểm %'
hq('28_B2','Cả nước: đổi của tăng GDP theo đổi của tăng xuất khẩu thực',b2(ys),f'{ys[0]}-{ys[-1]}',u)
hq('28_B2_bo_dich','Như B2, bỏ 2020-2022',b2([y for y in ys if y not in(2020,2021,2022)]),'bỏ 2020-2022',u)
hq('28_B2_2010','Như B2, từ 2010',b2([y for y in ys if y>=2010]),'2010-2025',u)
hq('28_B2_2010_bo_dich','Như B2, từ 2010, bỏ 2020-2022',b2([y for y in ys if y>=2010 and y not in(2020,2021,2022)]),'2010-2025 bỏ dịch',u)
hq('28_B2z','Phép thử phải ra 0: xuất khẩu năm sau với GDP năm nay',b2(ys,1),'1991-2024',u)
w=csv.writer(open(G/'du-lieu/ca_nuoc_nam.csv','w',newline='')); w.writerow(['nam','tang_gdp','tang_xk','nguon','dia_chi'])
for y in sorted(gg): w.writerow([y,round(gg[y],3),round(ge.get(y,float('nan')),3),'Ngân hàng Thế giới','https://api.worldbank.org/v2/country/VNM/indicator/NE.EXP.GNFS.KN?format=json&per_page=100'])
# C
p=WB['SP.POP.TOTL']; n1,n0=WB['NY.GNP.MKTP.CN'],WB['NY.GDP.MKTP.CN']
yr=max(set(n1)&set(n0)); ghi('28_C_gni',n1[yr]/n0[yr]*100,'% GDP','Tổng thu nhập quốc gia chia GDP',str(yr),1); print('GNI/GDP',yr,n1[yr]/n0[yr]*100,'dan so',p[2025]/p[2024])
ghi('28_C_dan_so',(p[2025]/p[2024]-1)*100,'%','Dân số tăng','2025',1)
ghi('28_C_thu_nhap_thuc',(1.091/1.0452-1)*100,'%','Thu nhập bình quân lao động +9,1%, CPI +4,52%','9 tháng 2026',1)
ghi('28_C_gdp_dau_nguoi',((1.0901)/(p[2025]/p[2024])-1)*100,'%','GDP thực +9,01% trừ mức tăng dân số năm 2025','9 tháng 2026',1)
ghi('28_C_luong_thuc',(1.079/1.0452-1)*100,'%','Thu nhập lao động làm công +7,9%, CPI +4,52%','9 tháng 2026',1)
ghi('28_C_ksms_thuc',(1.109/1.0331-1)*100,'%','Thu nhập đầu người theo khảo sát +10,9%, CPI bình quân +3,31%','2025',1)
ghi('28_ty_le_nk_xk',SM/SX*100,'%','Nhập khẩu bằng bao nhiêu phần xuất khẩu, hàng hóa và dịch vụ',str(nam),1)
ghi('28_nguong_nk_xk',21.29/27.19*100,'%','Tỷ lệ nhập/xuất từ đó trở lên thì xuất khẩu ròng trừ bớt vào tăng trưởng','9 tháng 2026',1)
for y,v,t in ((2023,625.3,21.2),(2024,661.3,3.3),(2025,850.7,26.6)):
    ghi(f'28_dtc_tran_{y}',(v-v/(1+t/100))*1e12/gdp[y-1]*100,'% GDP năm trước','Vốn ngân sách tăng thêm chia GDP năm trước, chưa trừ giá, đất và hàng nhập: mức trần của phần góp trực tiếp',str(y),1); print(SO[-1]['id'],SO[-1]['gia_tri'])
for k in ('28_C_gdp_dau_nguoi','28_C_luong_thuc','28_C_ksms_thuc','28_ty_le_nk_xk','28_nguong_nk_xk'): print(k,[z['gia_tri'] for z in SO if z['id']==k])
# D
ds=[('2022',19.8,15.6),('2023',9.6,7.1),('2024',9.0,5.9),('2025',9.2,6.7),('11T2026',13.9,8.4)]
for k,a,b in ds:
    A,B=math.log(1+a/100),math.log(1+b/100); ghi('29_D_gia_'+k,(A-B)/A*100,'% của mức tăng','Phần do giá = [ln(1+có giá) − ln(1+trừ giá)] / ln(1+có giá)',k,1); ghi('29_D_giatang_'+k,((1+a/100)/(1+b/100)-1)*100,'%','Giá ngầm: mức tăng có giá chia mức tăng trừ giá',k,1)
    print(k,SO[-2]['gia_tri'],SO[-1]['gia_tri'])
# E1
def thuc(k): return lambda t,i: ((D[t,k][i]/D[t,k][i-1])/(D[t,'cpi'][i]/100)-1)*100 if i>=1 else None
sach=lambda t,i,y,x: abs(y)<=50 and abs(x[0])<=50 and 98<=D[t,'cpi'][i]<=108
u='điểm % bán lẻ khi thu nhập tăng thêm 1%'
for k,m in (('ban_le_tong','tổng mức'),('ban_le_hang','hàng hóa'),('luu_tru_an_uong','lưu trú, ăn uống')):
    s={'ban_le_tong':'','ban_le_hang':'_hang','luu_tru_an_uong':'_an'}[k]
    hq('29_E1'+s,f'63 tỉnh: % đổi {m} theo % đổi thu nhập đầu người, trừ giá, có tỉnh và năm',bang(thuc(k),[thuc('thu_nhap')],N,loc=sach),'2021-2024',u,'Bỏ dòng số in lỗi: đổi trên 50% hoặc CPI ngoài 98-108')
hq('29_E1_du','Như E1, giữ cả dòng nghi in lỗi',bang(thuc('ban_le_tong'),[thuc('thu_nhap')],N),'2021-2024',u)
hq('29_E1_bo21','Như E1, bỏ 2021',bang(thuc('ban_le_tong'),[thuc('thu_nhap')],[2022,2023,2024],loc=sach),'2022-2024',u)
hq('29_E1_khong_tinh','Như E1, không có cột tỉnh',bang(thuc('ban_le_tong'),[thuc('thu_nhap')],N,False,loc=sach),'2021-2024',u)
hq('29_E1_danh_nghia','Như E1, không trừ giá',bang(pt('ban_le_tong'),[pt('thu_nhap')],N,loc=sach),'2021-2024',u)
def hai(k): return lambda t,i: (D[t,k][4]/D[t,k][2]-1)*100
hq('29_E1_hai_dau','63 tỉnh: đổi 2022-2024 của tổng mức theo thu nhập, không trừ giá',bang(hai('ban_le_tong'),[hai('thu_nhap')],[2024],False,loc=lambda t,i,y,x:abs(y)<=80),'2022-2024',u)
hq('29_E1z','Phép thử phải ra 0: thu nhập năm sau với bán lẻ năm nay',bang(thuc('ban_le_tong'),[lambda t,i:thuc('thu_nhap')(t,i+1) if i<4 else None],[2021,2022,2023],loc=sach),'2021-2023',u)
c=WB['NE.CON.PRVT.KN'];ni=WB['NY.GNP.MKTP.KN']; cp={y:c[y]/p[y] for y in c if y in p};nip={y:ni[y]/p[y] for y in ni if y in p}
gc,gn=gr_(cp),gr_(nip); ys2=[y for y in sorted(gc) if y in gn and y-1 in gc and y-1 in gn]
u='điểm % tiêu dùng hộ khi thu nhập quốc gia tăng nhanh thêm 1 điểm %'
f=lambda ys,l=0: don([gc[y]-gc[y-1] for y in ys if y+l in gn and y+l-1 in gn],[[gn[y+l]-gn[y+l-1] for y in ys if y+l in gn and y+l-1 in gn]])
hq('29_E2','Cả nước: đổi của tăng tiêu dùng hộ thực đầu người theo thu nhập quốc gia thực đầu người',f(ys2),f'{ys2[0]}-{ys2[-1]}',u)
hq('29_E2_bo_dich','Như E2, bỏ 2020-2022',f([y for y in ys2 if y not in(2020,2021,2022)]),'bỏ 2020-2022',u)
hq('29_E2z','Phép thử phải ra 0: thu nhập năm sau',f(ys2,1),'đến 2024',u)
# F
# thu từ khách 9T2026 13,06 tỷ USD, tăng 17,4%; tỷ giá tính 26.000-26.500; tổng mức 5.925,7 nghìn tỷ, tăng 13,4%
tang_bl=5925.7-5925.7/1.134
for nm,tg in (('thap',26000),('cao',26500)):
    ghi('29_F_tran_'+nm,(13.06-13.06/1.174)*tg/1000/tang_bl*100,'% phần tăng của tổng mức',f'Mức trần: toàn bộ phần thu thêm từ khách quốc tế quy đổi {tg} đồng, chia phần tăng tổng mức','9 tháng 2026',1,None,'Tỷ giá là giả định tròn để quy đổi'); print(SO[-1]['id'],SO[-1]['gia_tri'])
ghi('29_F_ty_trong',13.06*26.25/5925.7*100,'% tổng mức','Thu từ khách quốc tế quy 26.250 đồng chia tổng mức bán lẻ','9 tháng 2026',1); print(SO[-1]['gia_tri'])
trong=1-210.4/1164.8
ghi('29_F_giua',(13.06-13.06/1.174)*26250/1000/tang_bl*100*trong,'% phần tăng của tổng mức','Như mức trần, bỏ khoản đi lại (210,4 trên 1.164,8 USD mỗi lượt, 2024) vì vận tải không nằm trong tổng mức bán lẻ','9 tháng 2026',1); print('29_F_giua',SO[-1]['gia_tri'])
# G
M={}; TT={}; YO={}; CPI={}; CY={}
for r in csv.DictReader(open(G/'du-lieu/ban_le_thang.csv')):
    y,m=map(int,r['ky_bao_cao'].split('-')); t=y*12+m-1; k=r['muc']
    M.setdefault(k,{}).setdefault(t,float(r['thang_nay_uoc'])); TT.setdefault(k,{})[t-1]=float(r['thang_truoc_so_bo']); YO.setdefault(k,{})[t]=float(r['tang_so_cung_ky_thang_%'])
    CPI[t]=float(r['cpi_so_goc']); CY[t]=float(r['cpi_so_cung_ky'])
he=CPI[2024*12+11]*CY[2025*12+11]/100/CPI[2025*12+11]
for t in list(CPI):
    if t>=2025*12+11: CPI[t]*=he
def cpi(t):
    if t in CPI: return CPI[t]
    a=max(s for s in CPI if s<t); b=min(s for s in CPI if s>t); return CPI[a]+(CPI[b]-CPI[a])*(t-a)/(b-a)
def muc(k,t):  # ưu tiên số sơ bộ in ở kỳ sau, nhưng không lấy số tháng 12 in trong báo cáo tháng 1 (đã đổi gốc)
    if t in TT[k] and t%12!=11: return TT[k][t]
    return M[k].get(t,TT[k].get(t))
def cung_goc(k,t,goc):  # mức của tháng t theo gốc của năm 'goc'
    if t//12==goc: return muc(k,t)
    if t+12 in YO[k]: return M[k][t+12]/(1+YO[k][t+12]/100)
    return None
def cua_so(k,moc,w,cg):
    f=(lambda t:cung_goc(k,t,moc//12)) if cg else (lambda t:muc(k,t))
    a=[f(moc-1-i) for i in range(w)]; b=[f(moc+i) for i in range(w)]
    if any(v is None for v in a+b): return None
    L=lambda v,ts:np.mean([math.log(z/cpi(t)) for z,t in zip(v,ts)])
    return (L(b,[moc+i for i in range(w)])-L(a,[moc-1-i for i in range(w)]))*100
def G_(id,k,moc,ss,w,cg,mo):
    v=cua_so(k,moc,w,cg); s={m:cua_so(k,m,w,cg) for m in ss}; s={m:z for m,z in s.items() if z is not None}
    if v is None or len(s)<2: print(id,'thiếu',v,s); return
    a=list(s.values()); ghi(id,v-np.mean(a),'% lượng bán lẻ',mo,f'{moc//12}-{moc%12+1:02d}, so {len(a)} năm thuế không đổi',len(a)+1,dict(thap=round(v-max(a),3),cao=round(v-min(a),3),kieu='trừ năm so sánh cao nhất và thấp nhất'))
    ghi(id+'_z',max(a)-min(a),'điểm %','Phép thử phải nhỏ: độ lệch giữa các năm thuế không đổi',str(sorted(f'{m//12}-{m%12+1:02d}' for m in s)),len(a)); print(id,round(v,2),{f'{m//12}':round(z,2) for m,z in s.items()},SO[-2]['gia_tri'])
J=lambda y:y*12; H=lambda y:y*12+6
for k,mk in (('ban','hàng hóa'),('an','lưu trú, ăn uống')):
  for w in (3,1):
    for cg in (True,False):
        s=f"{'' if k=='ban' else '_an'}_{w}th{'' if cg else '_tho'}"
        G_('29_G_tang_0123'+s,k,J(2023),[J(2024),J(2025),J(2026)],w,cg,f'Thuế 8% lên 10% ngày 1/1/2023, {mk}, {w} tháng sau trừ {w} tháng trước, '+('đưa về cùng gốc' if cg else 'số in thô'))
        G_('29_G_giam_0723'+s,k,H(2023),[H(2024),H(2025),H(2026)],w,cg,f'Thuế 10% xuống 8% ngày 1/7/2023, {mk}, {w} tháng sau trừ {w} tháng trước, '+('đưa về cùng gốc' if cg else 'số in thô'))
json.dump(dict(phuong_phap_sha256=hashlib.sha256((G/'phuong-phap.md').read_bytes()).hexdigest(),so=SO),open(G/'ket-qua.json','w'),ensure_ascii=False,indent=1)
print(len(SO))
