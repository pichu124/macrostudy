"""Thẻ 10. python3 -I tinh/tinh.py . Đọc du-lieu/, ghi ket-qua.json."""
import csv,hashlib,json,math
from pathlib import Path
import numpy as np
G=Path(__file__).resolve().parent.parent; D=G/'du-lieu'; S=[]
rd=lambda f:list(csv.DictReader(open(D/f)))
def ghi(i,v,dv,cach,ky,n,kc=None,kn=False,gc=None):
    r=dict(id=i,gia_tri=round(float(v),3),don_vi=dv,cach=cach,ky=ky,n=int(n),khong_chac=kc,dung_ket_noi=kn)
    if gc: r['ghi_chu']=gc
    S.append(r); print(i,r['gia_tri'],kc and (kc['thap'],kc['cao']),n)
def ols(X,y): 
    b=np.linalg.lstsq(X,y,rcond=None)[0]; return b,y-X@b
def nw(X,y,L):
    b,e=ols(X,y); u=X*e[:,None]; Q=u.T@u
    for l in range(1,L+1):
        g=u[l:].T@u[:-l]; Q+=(1-l/(L+1))*(g+g.T)
    A=np.linalg.inv(X.T@X); n,k=X.shape; V=A@Q@A*n/(n-k); return b,np.sqrt(np.diag(V))
CI=lambda b,s,t=1.96,k='95%':dict(thap=round(float(b-t*s),2),cao=round(float(b+t*s),2),kieu=k)
def th(k,h):
    a=int(k[:4])*12+int(k[5:])-1+h; return f'{a//12:04d}-{a%12+1:02d}'
r=rd('ifs-lai-suat-gui-cpi.csv'); gui={x['thang']:float(x['gia_tri']) for x in r if x['chuoi']=='gui'}; cpi={x['thang']:float(x['gia_tri']) for x in r if x['chuoi']=='cpi'}
ix={x['thang']:float(x['chi_so_2010_100']) for x in rd('vnindex-thang-ifs.csv')}
DV='% giá cổ phiếu / +1 điểm % lãi suất gửi'
def thang(P,h=12,bo=(),lp=False,lead=0,tu='0',den='9'):
    Y=[];X=[]
    for k in sorted(P):
        z=th(k,-h); a,b=th(k,lead),th(z,lead)
        if z not in P or a not in gui or b not in gui or int(k[:4]) in bo or not tu<=k<=den: continue
        row=[1,gui[a]-gui[b]]
        if lp:
            if not all(q in cpi for q in (k,th(k,-12),z,th(z,-12))): continue
            row.append(100*(cpi[k]/cpi[th(k,-12)]-cpi[z]/cpi[th(z,-12)]))
        Y.append(100*math.log(P[k]/P[z]));X.append(row)
    return np.array(X,float),np.array(Y)
def A(i,P,ky,kn=False,gc=None,**k):
    X,y=thang(P,**k); L=k.get('h',12); b,s=nw(X,y,L)
    ghi(i,b[1],DV,f"hồi quy Δ{k.get('h',12)} tháng ln(chỉ số) theo Δ lãi suất gửi, Newey-West {L}",ky,len(y),CI(b[1],s[1]),kn,gc)
A('10A_chinh',ix,'12/2001–4/2017'); A('10A_3thang',ix,'2001–2017',h=3); A('10A_6thang',ix,'2001–2017',h=6)
A('10A_bo_2006_2009',ix,'bỏ 2006–2009',bo=range(2006,2010)); A('10A_them_lam_phat',ix,'2001–2017',lp=True)
A('10A_tu_2010',ix,'2010–2017',tu='2010-01',gc='thêm sau khi thấy kết quả'); A('Z3_lai_suat_12_thang_sau',ix,'2001–2017',lead=12)
# World Bank
W={}
for x in rd('wb-nhieu-nuoc.csv'): W.setdefault(x['ma'],{})[x['nuoc'],int(x['nam'])]=float(x['gia_tri'])
R,M,L,GD,LP=[W[i] for i in('CM.MKT.INDX.ZG','CM.MKT.LCAP.GD.ZS','FR.INR.DPST','NY.GDP.MKTP.KD.ZG','FP.CPI.TOTL.ZG')]
dL=lambda c,t:L[c,t]-L[c,t-1] if (c,t) in L and (c,t-1) in L else None
lr=lambda c,t:100*math.log(1+R[c,t]/100) if (c,t) in R and R[c,t]>-99 else None
dm=lambda c,t:100*math.log(M[c,t]/M[c,t-1]) if M.get((c,t),0)>0 and M.get((c,t-1),0)>0 else None
v=[(t,dL('VNM',t),lr('VNM',t)) for t in range(2007,2026) if dL('VNM',t) is not None and lr('VNM',t) is not None]
print('VN năm',v)
X=np.array([[1,a] for _,a,_ in v]);y=np.array([b for *_,b in v]);b,s=nw(X,y,1)
ghi('10B_viet_nam_nam',b[1],DV,'hồi quy năm, chỉ số S&P theo USD, Newey-West 1',f'{v[0][0]}–{v[-1][0]}',len(v),CI(b[1],s[1],2.1))
def bang(ve,tre=0,gdp=False,bo=()):
    r=[]
    for (c,t) in L:
        a=dL(c,t-tre);y=ve(c,t)
        if a is None or y is None or abs(a)>10 or LP.get((c,t),99)>=40 or c in bo: continue
        g=[GD[c,t]-GD[c,t-1]] if gdp and (c,t) in GD and (c,t-1) in GD else []
        if gdp and not g: continue
        r.append((c,t,y,a,*g))
    from collections import Counter
    n=Counter(x[0] for x in r); r=[x for x in r if n[x[0]]>=8]
    return r
def fe(Z,c,t):
    Z=Z.copy()
    for _ in range(200):
        o=Z.copy()
        for g in (c,t):
            q=np.zeros((g.max()+1,Z.shape[1]));np.add.at(q,g,Z);q/=np.bincount(g,minlength=g.max()+1)[:,None].clip(1);Z-=q[g]
        if abs(Z-o).max()<1e-9: break
    return Z
def pan(r):
    c=np.unique([x[0] for x in r],return_inverse=True)[1];t=np.unique([x[1] for x in r],return_inverse=True)[1]
    Z=fe(np.array([x[2:] for x in r],float),c,t);y=Z[:,0];X=Z[:,1:];b,e=ols(X,y);U=np.zeros((c.max()+1,X.shape[1]));np.add.at(U,c,X*e[:,None])
    Ai=np.linalg.inv(X.T@X);k=c.max()+1;s=np.sqrt(np.diag(Ai@(U.T@U)@Ai)*k/(k-1));return b,s,k,c,t
def C(i,r,gc=None,dv=DV):
    b,s,k,_,_=pan(r);ghi(i,b[0],dv,'bảng nhiều nước, cố định nước và năm, sai số gộp theo nước',f'{min(x[1] for x in r)}–{max(x[1] for x in r)}, {k} nước',len(r),CI(b[0],s[0],2.0),False,gc)
    return b,s
r0=bang(lr);b0,s0=C('10C_chinh',r0);C('10C_von_hoa_gdp',bang(dm),dv='% vốn hóa/GDP / +1 điểm % lãi suất gửi');C('10C_lai_suat_nam_truoc',bang(lr,1))
g=bang(lr,0,True);b,s=C('10C_them_gdp',g);ghi('10C_gdp_he_so',b[1],'% giá cổ phiếu / tăng trưởng GDP cao hơn 1 điểm so với năm trước','cùng phép 10C_them_gdp','như trên',len(g),CI(b[1],s[1],2.0))
C('10C_bo_VN',bang(lr,bo=('VNM',)),'thêm: bỏ Việt Nam')
for a,z,i in((1990,2007,'10C_truoc_2008'),(2008,2025,'10C_tu_2008')): C(i,[x for x in r0 if a<=x[1]<=z],'chia đôi thời kỳ, thêm sau')
# Z1
oth={}
for (c,t) in R:
    if c!='VNM' and lr(c,t) is not None: oth.setdefault(t,[]).append(lr(c,t))
y=np.array([np.mean(oth[t]) for t,*_ in v]);X=np.array([[1,a] for _,a,_ in v]);b,s=nw(X,y,1)
ghi('Z1_nuoc_khac',b[1],'% chỉ số bình quân nước khác / +1 điểm lãi suất gửi Việt Nam','phép thử phải ra 0',f'{v[0][0]}–{v[-1][0]}',len(v),CI(b[1],s[1],2.1))
yv=np.array([q for *_,q in v])-y;b,s=nw(X,yv,1);ghi('10B_tru_nuoc_khac',b[1],DV,'như 10B, trừ bình quân nước khác cùng năm','như trên',len(v),CI(b[1],s[1],2.1),False,'thêm sau khi thấy Z1')
# Z2
rng=np.random.default_rng(1);t=np.array([x[1] for x in r0]);a=np.array([x[3] for x in r0]);q=[]
for _ in range(500):
    z=a.copy()
    for u in np.unique(t): m=np.where(t==u)[0];z[m]=z[rng.permutation(m)]
    q.append(pan([(x[0],x[1],x[2],w) for x,w in zip(r0,z)])[0][0])
ghi('Z2_xao_ngau_nhien',np.mean(q),DV,'500 lần xáo lãi suất giữa các nước trong cùng năm','như 10C',500,dict(thap=round(float(np.quantile(q,.025)),2),cao=round(float(np.quantile(q,.975)),2),kieu='95% các lần xáo'))
# kết nối: nối chỉ số
fh={x['thang']:float(x['dong_cua']) for x in rd('CHI_TREN_MAY_TAM_finhay_vnindex_cuoi_thang.csv')}
k0='2017-04';sc=fh[k0]/ix[k0];ghi('K_he_so_noi',ix['2017-03']*sc/fh['2017-03'],'lần','IFS nối Finhay, kiểm tháng 3/2017','2017-03',1,None,True)
P={k:q*sc for k,q in ix.items()};P.update({k:q for k,q in fh.items() if k>k0})
A('10K_toi_2023',P,'2001–2023',True);A('10K_tu_2012',P,'2012–2023',True,tu='2012-01')
DOT=[('2002-01','2008-08'),('2008-08','2009-02'),('2009-02','2011-02'),('2011-02','2021-03'),('2021-03','2023-02'),('2023-02','2023-12')]
for a,z in DOT:
    kn=z>k0;ghi(f'10D_{a}_{z}',100*(P[z]/P[a]-1),'% đổi của chỉ số',f'từng đợt; lãi suất gửi {gui[a]:.2f} → {gui[z]:.2f}',f'{a} tới {z}',1,None,kn)
ghi('10D_so_dot_nguoc_chieu',sum((P[z]-P[a])*(gui[z]-gui[a])<0 for a,z in DOT),'đợt trên 6','đếm số đợt giá đi ngược lãi suất','2002–2023',6,None,True)
# phép tính số học
for pe in (17.2,13,10.3): ghi(f'10G_pe_{pe}',100*(1/(1/pe+.01)*(1/pe)-1),'% P/E khi mức lời đòi hỏi tăng 1 điểm',f'số học: E/P = 1/{pe}, cộng 1 điểm','ví dụ',1)
ghi('10G_ep_13',100/13,'% một năm','1/13','ví dụ',1)
PE={x['ma']:float(x['pe']) for x in rd('moc-pe-bao-chi.csv')}
gia=100*math.log(1.349);pep=100*math.log(PE['pe_2022_01']/PE['pe_2020_12'])
ghi('10E_2021_gia',34.9,'%','Cục Thống kê, tới 27/12/2021','2021',1);ghi('10E_2021_phan_pe',100*pep/gia,'% của mức tăng giá do P/E','ln(17,2/16,03)/ln(1,349); hai mốc P/E của hai công ty','2021',2,None,False,'phần còn lại là lợi nhuận mỗi cổ phần')
eps=[940/10,1080/11];ghi('10E_eps_2022',np.mean(eps),'điểm chỉ số','lợi nhuận suy từ câu P/E 10–11 ứng với 940–1.080 điểm','6/2022',2,dict(thap=round(eps[0],1),cao=round(eps[1],1),kieu='hai đầu'))
ghi('10E_pe_15_11_2022',911.9/np.mean(eps),'lần','911,90 điểm chia lợi nhuận suy ra ở trên, coi lợi nhuận chưa đổi','15/11/2022',1,dict(thap=round(911.9/eps[1],1),cao=round(911.9/eps[0],1),kieu='hai đầu'))
ghi('10E_2022_pe_doi',100*(911.9/np.mean(eps)/17.2-1),'%','P/E từ 17,2 đầu 2022 tới mức suy ra 15/11/2022','2022',1)
ghi('10E_vingroup_chenh',12.2-9.5,'lần','12,2 trừ 9,5, SSI 8/2026','8/2026',1)
ghi('10K_2026_gia',100*(1571.11/1784.49-1),'%','đóng cửa 24/12/2026 (Finhay) so với cuối 2025','2026',1,None,True)
ghi('10K_tu_dinh_2026',100*(1571.11/1927.94-1),'%','so với đóng cửa cao nhất 18/5/2026, 1.927,94 (Finhay)','2026',1,None,True)
ghi('10K_dong_cua_24_12',1571.11,'điểm','Finhay','24/12/2026',1,None,True)
ghi('10K_day_2022',911.9,'điểm','Finhay, đóng cửa thấp nhất 2022','15/11/2022',1,None,True)
ghi('10E_2026_toi_19_11',100*(1689.62/1784.49-1),'%','1.689,62 (19/11/2026) so với 1.784,49 (cuối 2025), báo Thanh Niên','2026',1)
ghi('10E_von_hoa_2025_wb',W['CM.MKT.LCAP.GD.ZS']['VNM',2025],'% GDP','World Bank','2025',1);ghi('10E_von_hoa_2021_wb',W['CM.MKT.LCAP.GD.ZS']['VNM',2021],'% GDP','World Bank','2021',1);ghi('10E_von_hoa_2022_wb',W['CM.MKT.LCAP.GD.ZS']['VNM',2022],'% GDP','World Bank','2022',1)
ghi('10E_2021_pe_hai_moc',100*(PE['pe_2022_01']/PE['pe_2020_12']-1),'% P/E','17,2 (FiinGroup, đầu 2022) so với 16,03 (SSI, cuối 2020)','2021',2)
ghi('10E_2021_pe_tu_loi_nhuan',100*(1.349/1.43-1),'% P/E','giá +34,9% chia lợi nhuận toàn thị trường +43%; bỏ qua cổ phần phát hành thêm','2021',1)
f0=fh['2020-12'];ghi('10K_2020_tu_day',100*(f0/659.21-1),'%','từ đóng cửa thấp nhất 24/3/2020 tới cuối 2020, Finhay','2020',1,None,True)
ghi('10K_2020_ca_nam',100*(f0/fh['2019-12']-1),'%','cả năm 2020, Finhay','2020',1,None,True)
for nm,g in (('29',.292),('60',.60)): ghi(f'10K_2026_pe_tho_{nm}',100*(1571.11/1784.49/(1+g)-1),'% P/E',f'giá Finhay tới 24/12/2026 chia lợi nhuận tăng {nm}%; coi mức tăng ấy đúng cho cả năm, bỏ qua cổ phần mới','2026',1,None,True)
ghi('10K_sau_30_9',100*(1571.11/1768.62-1),'%','24/12/2026 (Finhay) so với 30/9/2026 (Cục Thống kê)','quý 4/2026',1,None,True)
ghi('10K_tu_30_6',100*(1571.11/1860.01-1),'%','24/12/2026 (Finhay) so với 30/6/2026 (Cục Thống kê)','nửa sau 2026',1,None,True)
ghi('10K_tu_giua_2025',100*(1571.11/1376.07-1),'%','24/12/2026 (Finhay) so với 30/6/2025 (Cục Thống kê)','giữa 2025–12/2026',1,None,True)
ghi('10E_gui_doi',8.1-5.5,'điểm %','đầu cao lãi suất gửi 6–12 tháng bình quân, giữa 2025 tới 9/2026 (cùng nguồn nhóm lãi suất)','2025–2026',1)
for k in ('2022-12','2023-12'): ghi('LS_gui_'+k.replace('-','_'),gui[k],'%/năm','IMF IFS, lãi suất tiền gửi; cùng nguồn nhóm lãi suất, có vẻ là kỳ hạn ngắn',k,1)
wp=1
for t in range(2011,2021): wp*=1+R['VNM',t]/100
ghi('10D_kiem_wb_2011_2020',100*(wp-1),'%','World Bank, chỉ số S&P Việt Nam bằng USD cộng dồn, kiểm bằng nguồn công khai','2011–2020',10)
ghi('10D_kiem_nso_2022',-33.68,'%','Cục Thống kê, tới 27/12/2022','2022',1);ghi('10D_kiem_wb_2023',R['VNM',2023],'%','World Bank, USD','2023',1)
sg=[(P[z]-P[a])*(gui[z]-gui[a])<0 for a,z in DOT]
ghi('10D_truoc_2011',sum(sg[:3]),'đợt trên 3','số đợt ngược chiều, ba đợt đầu; chia hai sau khi thấy kết quả','2002–2011',3);ghi('10D_sau_2011',sum(sg[3:]),'đợt trên 3','số đợt ngược chiều, ba đợt sau','2011–2023',3,None,True)
# ---- THÊM SAU LƯỢT SOÁT ĐỘC LẬP ----
SAU='thêm sau lượt soát độc lập'
FX={(x['nuoc'],int(x['nam'])):float(x['gia_tri']) for x in rd('wb-ty-gia.csv')}
def dfx(c,t):
    if FX.get((c,t),0)<=0 or FX.get((c,t-1),0)<=0: return None
    d=100*math.log(FX[c,t]/FX[c,t-1])
    return None if d<-40 else d   # bỏ năm đổi đơn vị tiền (vào euro, cắt số không)
def nt(c,t):
    a,b=lr(c,t),dfx(c,t); return None if a is None or b is None else a+b
def cung(c,t): return None if nt(c,t) is None else lr(c,t)
print('bỏ vì đổi đơn vị tiền',[(c,t) for (c,t) in L if lr(c,t) is not None and FX.get((c,t),0)>0 and FX.get((c,t-1),0)>0 and dfx(c,t) is None])
C('10C_noi_te',bang(nt),SAU+'; đổi USD về nội tệ bằng tỷ giá bình quân năm, nên chỉ gần đúng')
C('10C_usd_cung_mau',bang(cung),SAU+'; bằng USD, cùng mẫu với 10C_noi_te')
C('10C_noi_te_lai_suat_nam_truoc',bang(nt,1),SAU)
C('Z3_10C_lai_suat_nam_sau',bang(lr,-1),SAU+'; phép thử phải ra 0')
C('Z3_10C_noi_te_lai_suat_nam_sau',bang(nt,-1),SAU+'; phép thử phải ra 0')
def hai(ve):
    r=[]
    for (c,t) in L:
        a,z,y=dL(c,t),dL(c,t+1),ve(c,t)
        if None in (a,z,y) or max(abs(a),abs(z))>10 or LP.get((c,t),99)>=40: continue
        r.append((c,t,y,a,z))
    from collections import Counter
    n=Counter(x[0] for x in r); return [x for x in r if n[x[0]]>=8]
for i,ve in (('usd',lr),('noi_te',nt)):
    r=hai(ve);b,s=C(f'10C_{i}_cung_nam_sau',r,SAU+'; có cả lãi suất năm sau trong phép tính')
    ghi(f'10C_{i}_cung_nam_sau_he_so_sau',b[1],DV,'hệ số của lãi suất năm sau trong cùng phép tính','như trên',len(r),CI(b[1],s[1],2.0),False,SAU)
def nam(i,w,gc):
    X=np.array([[1,a] for _,a,_ in w]);y=np.array([q for *_,q in w]);b,s=nw(X,y,1);ghi(i,b[1],DV,'như 10B',f'{w[0][0]}–{w[-1][0]}',len(w),CI(b[1],s[1],2.1),False,gc)
nam('10B_bo_2008',[x for x in v if x[0]!=2008],SAU);nam('10B_noi_te',[(t,a,nt('VNM',t)) for t,a,_ in v],SAU);nam('10B_noi_te_bo_2008',[(t,a,nt('VNM',t)) for t,a,_ in v if t!=2008],SAU)
for k in ('2020-12','2021-03'): ghi('LS_gui_'+k.replace('-','_'),gui[k],'%/năm','IMF IFS, lãi suất tiền gửi',k,1,None,False,SAU)
json.dump(dict(phuong_phap_sha256=hashlib.sha256((G/'phuong-phap.md').read_bytes()).hexdigest(),so=S),open(G/'ket-qua.json','w'),ensure_ascii=False,indent=1)
