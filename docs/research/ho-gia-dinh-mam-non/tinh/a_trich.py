"""Đọc van-ban/ và tai/ -> du-lieu/*.csv. Chạy: python3 -I a_trich.py"""
import csv,json,re,unicodedata
from pathlib import Path
G=Path(__file__).resolve().parent.parent
def doc(t): return unicodedata.normalize('NFC',(G/'van-ban'/f'{t}.txt').read_text('utf-8')).splitlines()
def so(s): return float(s.replace('.','').replace(',','.'))
def ghi(ten,cot,dong):
    with open(G/'du-lieu'/ten,'w',newline='',encoding='utf-8') as f:
        w=csv.writer(f); w.writerow(cot); w.writerows(dong)
    print(ten,len(dong))
KS='https://www.nso.gov.vn/wp-content/uploads/2026/03/Sach-Khao-sat-muc-song-dan-cu-2024.pdf'
NG='https://www.nso.gov.vn/wp-content/uploads/2026/07/NG-TOAN-QUOC-2025-1.pdf'
L=doc('ksms2024')
KH=[('Chi tiêu chung','tong'),('CẢ NƯỚC/','tong'),('Chi ăn uống, hút','an_uong_hut'),('Chi không phải ăn uống','khong_an_uong'),('Lương thực/','luong_thuc'),('Thực phẩm/','thuc_pham'),
('Chất đốt/','chat_dot'),('Ăn uống ngoài gia đình','an_ngoai'),('Uống và hút','uong_hut'),('May mặc','may_mac'),('Nhà ở, điện nước','nha_o'),('Thiết bị và đồ dùng','thiet_bi'),
('Y tế, chăm sóc','y_te'),('Đi lại và bưu điện','di_lai'),('Giáo dục/','giao_duc'),('Văn hoá, thể thao','van_hoa'),('Chi phí về đồ dùng và dịch vụ khác','khac')]
def bang(a,b,n):
    k=None;o={}
    for l in L[a:b]:
        s=l.strip()
        for d,m in KH:
            if s.startswith(d): k=m
        m=re.match(r'^(20\d\d)\s+((?:[\d.,]+\s*)+)$',s)
        if m and k:
            v=[so(x) for x in m.group(2).split()]
            if len(v)==n: o[(k,int(m.group(1)))]=v
    return o
i614=next(i for i,l in enumerate(L) if l.startswith('6.14') and i>21000)
i615=next(i for i,l in enumerate(L) if l.startswith('6.15') and i>i614)
i610=next(i for i,l in enumerate(L) if l.startswith('6.10') and i>21000)
i611=next(i for i,l in enumerate(L) if l.startswith('6.11') and i>i610)
q=bang(i614,i615,6); u=bang(i610,i611,3)
i56=next(i for i,l in enumerate(L) if l.startswith('5.6 ') and i>18000)
sec=None;tn={}
for l in L[i56:i56+75]:
    s=l.strip()
    if s.startswith('CẢ NƯỚC'): sec='ca_nuoc'
    elif s.startswith('Thành thị/'): sec='thanh_thi'
    elif s.startswith('Nông thôn/'): sec='nong_thon'
    elif sec=='nong_thon' and re.match(r'^[A-ZĐ]',s): sec=None
    m=re.match(r'^(20\d\d)\s+((?:[\d.,]+\s*)+)$',s)
    if m and sec:
        v=[so(x) for x in m.group(2).split()]
        if len(v)==7: tn.setdefault((sec,int(m.group(1))),v)
d=[]
for (k,y),v in sorted(q.items()):
    for n,x in zip(['chung','nhom1','nhom2','nhom3','nhom4','nhom5'],v): d.append([y,n,k,x,'KSMS 2024, biểu 6.14',KS])
for (k,y),v in sorted(u.items()):
    for n,x in zip(['chung_610','thanh_thi','nong_thon'],v): d.append([y,n,k,x,'KSMS 2024, biểu 6.10',KS])
for (s,y),v in sorted(tn.items()):
    if s=='ca_nuoc':
        for n,x in zip(['chung','nhom1','nhom2','nhom3','nhom4','nhom5'],v): d.append([y,n,'thu_nhap',x,'KSMS 2024, biểu 5.6',KS])
    else: d.append([y,s,'thu_nhap',v[0],'KSMS 2024, biểu 5.6',KS])
ghi('ksms_chi_tieu.csv',['nam','nhom','khoan','nghin_dong_nguoi_thang','nguon','dia_chi'],d)
# tỷ suất sinh thô, bán lẻ
Y=doc('ngtk2025'); d=[];sec=None
i=next(i for i,l in enumerate(Y) if i>4000 and l.strip().startswith('Crude birth rate, crude death rate'))
for l in Y[i:i+60]:
    s=l.strip()
    if s.startswith('CHUNG'): sec='chung'
    elif s.startswith('Thành thị'): sec='thanh_thi'
    elif s.startswith('Nông thôn'): sec='nong_thon'
    m=re.match(r'^(?:Sơ bộ - Prel\. )?(20\d\d)\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)$',s)
    if m and sec: d.append([int(m[1]),sec,so(m[2]),'Niên giám thống kê 2025, biểu 25',NG])
ghi('ty_suat_sinh_tho.csv',['nam','khu_vuc','phan_nghin','nguon','dia_chi'],d)
d=[]
i=next(i for i,l in enumerate(Y) if l.startswith('253 ') and i>29000)
for l in Y[i:i+32]:
    m=re.match(r'^\s*(?:Sơ bộ - Prel\. )?(20\d\d)\s+([\d,]{8,})\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)$',l)
    if m: d.append([int(m[1])]+[so(m[k]) for k in (2,3,4,5)]+['Niên giám thống kê 2025, biểu 253',NG])
ghi('ban_le.csv',['nam','tong_ty_dong','hang_hoa','luu_tru_an_uong','dich_vu_du_lich','nguon','dia_chi'],d)
# Ngân hàng Thế giới
d=[]
for p in sorted((G/'tai').glob('wb_*.json')):
    t=p.stem.split('_'); c,ma=('VNM',t[1]) if len(t)==2 else (t[1],t[2])
    j=json.load(open(p))
    if len(j)<2 or not j[1]: continue
    for x in j[1]:
        if x['value'] is not None and int(x['date'])>=2008: d.append([c,ma,x['date'],x['value'],'Ngân hàng Thế giới',f'https://api.worldbank.org/v2/country/{c}/indicator/{ma}'])
ghi('nhtg_chi_so.csv',['nuoc','ma','nam','gia_tri','nguon','dia_chi'],sorted(d))
d=[]
for y in range(2024,2032):
    a={}
    for x in json.load(open(G/'tai'/f'wb40_VNM_{y}.json'))['source']['data']:
        m=re.match(r'SP\.POP\.AG(\d\d)\.(MA|FE)\.IN',x['variable'][1]['id'])
        if m and int(m[1])<=5: a[int(m[1])]=a.get(int(m[1]),0)+x['value']
    for t,v in sorted(a.items()): d.append([y,t,int(v),'Ngân hàng Thế giới, dự phóng dân số',f'https://api.worldbank.org/v2/sources/40/country/VNM/series/all/time/YR{y}'])
ghi('nhtg_dan_so_tung_tuoi.csv',['nam','tuoi','nguoi','nguon','dia_chi'],d)
# số chép từ lời văn, kèm câu để kiểm lại
T9='https://www.nso.gov.vn/wp-content/uploads/2026/10/01.Loi-van-9.2026.docx';T11='https://www.nso.gov.vn/wp-content/uploads/2026/12/01-Loi-van-T11.2026-02.12-final.docx';X11='https://www.nso.gov.vn/wp-content/uploads/2026/12/2.-Bieu-T11.2026-02.12-final.xlsx'
import openpyxl
wb=openpyxl.load_workbook(G/'tai'/'t11.xlsx',data_only=True); d=[]
for r in wb['16.CPI'].iter_rows(values_only=True):
    v=[x for x in r if x is not None]
    if v and v[0]=='Trong đó:': v=v[1:]
    if len(v)==6 and isinstance(v[5],float): d.append(['cpi_bq_11t_2026',v[0].strip(),v[5]-100,'%, so cùng kỳ','Cục Thống kê, biểu 16',X11])
for r in wb['13. Tongmuc'].iter_rows(values_only=True):
    v=[x for x in r if x is not None]
    if len(v)==7 and isinstance(v[1],float): d+= [['doanh_thu_11t_2026',v[0],v[3],'tỷ đồng','Cục Thống kê, biểu 13',X11],['tang_doanh_thu_11t_2026',v[0],v[6]-100,'%, so cùng kỳ','Cục Thống kê, biểu 13',X11],['tang_doanh_thu_t11_2026',v[0],v[5]-100,'%, so cùng kỳ','Cục Thống kê, biểu 13',X11]]
for r in wb['19. KQT'].iter_rows(values_only=True):
    v=[x for x in r if x is not None]
    if v and v[0]=='TỔNG SỐ': d.append(['khach_quoc_te_11t_2026','tổng',v[3],'lượt','Cục Thống kê, biểu 19',X11]); d.append(['tang_khach_quoc_te_11t_2026','tổng',v[5]-100,'%, so cùng kỳ','Cục Thống kê, biểu 19',X11])
t9='\n'.join(doc('t9_26')); mk='\n'.join(doc('gk2024a')); hb='\n'.join(doc('t6_25')); dm='\n'.join(doc('xddtmien')); tn='\n'.join(doc('tn45000')); tp='\n'.join(doc('tnphatam')); ip='\n'.join(doc('tnmonglai')); nh='\n'.join(doc('tnhcm')); ht='\n'.join(doc('hotich'))
def lay(ma,muc,txt,mau,dv,ng,dc,he=1):
    m=re.search(mau,txt)
    assert m,(ma,mau); d.append([ma,muc,round(so(m[1])*he,6),dv,ng,dc])
CK='Cục Thống kê'
lay('thu_nhap_ld_9t_2026','tăng',t9,r'chín tháng năm 2026 đạt 9,1 triệu đồng/tháng, cao hơn 752,8 nghìn đồng \(tương ứng tăng ([\d,]+)%\)','%, so cùng kỳ',CK,T9)
lay('cpi_bq_9t_2026','chung',t9,r'CPI bình quân chín tháng năm 2026 tăng ([\d,]+)%' if re.search(r'CPI bình quân chín tháng năm 2026 tăng ([\d,]+)%',t9) else r'[Bb]ình quân chín tháng năm 2026[^%]{0,80}?tăng ([\d,]+)%','%, so cùng kỳ',CK,T9)
lay('xk_du_lich_9t_2026','tỷ USD',t9,r'trong đó dịch vụ du lịch đạt ([\d,]+) tỷ USD \(chiếm 50,0%','tỷ USD',CK,T9)
lay('xk_du_lich_9t_2026','tăng',t9,r'dịch vụ du lịch đạt 13,06 tỷ USD \(chiếm 50,0% tổng kim ngạch\), tăng ([\d,]+)%','%, so cùng kỳ',CK,T9)
lay('ty_gia_ban_30_9_2026','Vietcombank',t9,r'bán ra ở mức ([\d.]+) VND/USD','đồng/USD',CK,T9)
i=t9.find('Biểu 4. Tổng mức bán lẻ'); b=[x.strip() for x in t9[i:i+1500].splitlines() if x.strip()]
for k in ('Tổng số','Dịch vụ lưu trú, ăn uống','Du lịch lữ hành','Dịch vụ khác'):
    j=b.index(k); d.append(['doanh_thu_9t_2026_dong',k,'|'.join(b[j+1:j+8]),'như in',CK,T9])
lay('tre_mam_non_2025_2026','tổng',t9,r'cơ sở giáo dục mầm non, ([\d,]+) triệu trẻ em','triệu',CK+' dẫn Bộ GD-ĐT',T9)
lay('tre_mam_non_2025_2026','công lập',t9,r'79,1%\), ([\d,]+) triệu trẻ em','triệu',CK+' dẫn Bộ GD-ĐT',T9)
lay('tre_mam_non_2025_2026','ngoài công lập',t9,r'20,9%\), ([\d,]+) triệu trẻ em','triệu',CK+' dẫn Bộ GD-ĐT',T9)
lay('tre_mam_non_2024_2025','tổng',hb,r'cả nước có ([\d,]+) triệu trẻ em đi học mầm non','triệu',CK+' dẫn Bộ GD-ĐT','https://www.nso.gov.vn/wp-content/uploads/2025/07/01-Loi-van-6-thang-nam-2025.docx')
XD='https://xaydungchinhsach.chinhphu.vn/du-thao-nghi-quyet-mien-hoc-phi-doi-tre-em-mam-non-hoc-sinh-thcs-hoc-sinh-thpt-trong-co-so-giao-duc-cong-lap-119250409125828026.htm'
for m,p in (('tổng',r'cấp học: ([\d,]+) triệu trẻ em mầm non'),('công lập',r'mầm non \(([\d,]+) triệu'),('ngoài công lập',r'; ([\d,]+) triệu trẻ em ngoài công lập')): lay('tre_mam_non_du_thao_2025',m,dm,p,'triệu','Bộ GD-ĐT',XD)
A='https://thanhnien.vn/doi-ngu-45000-can-bo-quan-ly-giao-vien-va-nua-trieu-tre-mam-non-tphcm-185260805202949412.htm';B='https://thanhnien.vn/phat-am-tieng-anh-cho-tre-thi-phai-chuan-phat-am-sai-sua-con-lau-hon-185261115192806194.htm'
lay('tphcm_7_2026','tổng',tn,r'Hiện có ([\d.]+) trẻ em','trẻ','Sở GD-ĐT TP.HCM',A); lay('tphcm_7_2026','công lập',tn,r'trong đó ([\d.]+) trẻ đang học tại các cơ sở công lập','trẻ','Sở GD-ĐT TP.HCM',A)
lay('tphcm_11_2026','tổng',tp,r'tổng số ([\d.]+) trẻ đang học','trẻ','Sở GD-ĐT TP.HCM',B); lay('tphcm_11_2026','công lập',tp,r'có ([\d.]+) trẻ các trường công lập','trẻ','Sở GD-ĐT TP.HCM',B)
lay('ipos_6t_2026','doanh thu tăng',ip,r'432\.700 tỉ đồng, tăng ([\d,]+)%','%, so cùng kỳ','iPOS.vn','https://thanhnien.vn/gia-tang-hang-quan-van-mong-lai-185260909234017189.htm')
lay('khai_sinh_2025','trong 365 ngày',ht,r'có ([\d.]+) trường hợp khai sinh','trẻ',CK,'https://www.nso.gov.vn/wp-content/uploads/2026/11/Thong-tin-tom-tat_ho-tich.pdf')
lay('khai_sinh_2025','tỷ lệ đăng ký',ht,r'tương đương\s+([\d,]+)%','%',CK,'https://www.nso.gov.vn/wp-content/uploads/2026/11/Thong-tin-tom-tat_ho-tich.pdf')
m=re.search(r'0\s*-\s*4\D{0,80}?(7[.\s]593[.\s]629)',mk); assert '7593629' in re.sub(r'[.\s]','',mk)
d.append(['dieu_tra_1_4_2024','0-4 tuổi',7593629,'người',CK,'https://www.nso.gov.vn/wp-content/uploads/2024/12/Dieu-tra-Dan-so-giua-ky-2024-31.12-1.pdf'])
ghi('so_trich_loi_van.csv',['ma','muc','gia_tri','don_vi','nguon','dia_chi'],d)
