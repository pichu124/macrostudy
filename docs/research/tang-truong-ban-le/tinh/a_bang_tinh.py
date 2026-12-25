"""Đọc sách Kinh tế - xã hội 63 tỉnh, thành phố 2020-2024 của Cục Thống kê, ra bảng dài."""
import re,csv
from pathlib import Path
G=Path(__file__).resolve().parent.parent
L=(G/'van-ban/sach2024.txt').read_text().split('\n')
URL='https://www.nso.gov.vn/wp-content/uploads/2025/11/Sach-KT-XH-63-tinh-TP-2024.-PDF.pdf'
num=lambda s:[float(x.replace('.','').replace(',','.')) for x in s]
def so(line):
    # bỏ chữ, lấy các số tách bằng ít nhất một khoảng trắng ở cuối dòng
    m=re.search(r'((?:\s+-?[\d.]+(?:,\d+)?){5})\s*$',line)
    return num(m[1].split()) if m else None
tinh=None; out=[]; seen={}
KHOA=[('grdp_hh',r'^\s*At current prices \(Bill'),('grdp_ss',r'At constant 2010 prices \(Bill'),('tang_grdp',r'INDEX OF GRDP AT CONSTANT'),
 ('von_tong',r'Investment at current prices \(Bill'),('von_nn',r'Khu v.c (kinh t. )?Nhà n..c - State|Kinh tế Nhà nước - State'),('von_tn',r'Khu v.c ngoài Nhà n..c - Non'),('von_fdi',r'^\s*Foreign direct investment'),
 ('ban_le_tong',r'^\s*at current prices \(Bill'),('ban_le_hang',r'Bán lẻ hàng hóa - Retail'),('luu_tru_an_uong',r'Accommodation, food'),('xuat_khau',r'Export of goods \(Mill'),('cpi',r'^\s*\(Previous year = 100\)')]
khoi=None
for i,l in enumerate(L):
    m=re.search(r'chỉ tiêu kinh tế - xã hội chủ yếu của (?:tỉnh |thành phố |TP\. ?)?(.+?)\s*$',l)
    if m: tinh=m[1].strip()
    if not tinh: continue
    if 'TỔNG SẢN PHẨM TRÊN ĐỊA BÀN' in l: khoi='grdp'
    if 'CHỈ SỐ PHÁT TRIỂN GRDP' in l: khoi='tang'
    if 'Vốn đầu t' in l and 'thực hiện' in l: khoi='von'
    if re.search(r'Cơ cấu vốn đầu t',l): khoi='cocau'
    if 'Tổng mức bán lẻ' in l: khoi='banle'
    if 'Chỉ số giá tiêu dùng bình quân' in l: khoi='gia'
    if re.search('Thu nhập bình quân đầu người m',l): khoi='tnbq'
    v=so(l)
    if v is None: continue
    def ghi(k):
        if (tinh,k) not in seen: seen[tinh,k]=v
    if khoi=='grdp':
        if re.search(r'At current prices \(Bill',l): ghi('grdp_hh')
        elif re.search(r'At constant 2010',l): ghi('grdp_ss')
    elif khoi=='tang':
        if 'INDEX OF GRDP' in l: ghi('tang_grdp')
        elif re.search('Agriculture, for',l): ghi('tang_nong')
        elif re.search('Industry and cons',l): ghi('tang_cnxd')
    elif khoi=='von':
        if 'Investment at current' in l: ghi('von_tong')
        elif re.search(r'State\s',l) and 'Non' not in l: ghi('von_nn')
        elif re.search('Non-?State',l): ghi('von_tn')
        elif 'Foreign direct' in l: ghi('von_fdi')
    elif khoi=='banle':
        if (tinh,'ban_le_tong') not in seen and not re.search('Retail sale +\\d',l): ghi('ban_le_tong')
        elif 'Retail sale' in l: ghi('ban_le_hang')
        elif 'Accommodation' in l: ghi('luu_tru_an_uong')
        elif re.search('Exports? of goods|Exports? \\(Mill|Value of export',l): ghi('xuat_khau')
    elif khoi=='gia': ghi('cpi'); khoi=None
    elif khoi=='tnbq': ghi('thu_nhap'); khoi=None
T=sorted({t for t,_ in seen}); K=sorted({k for _,k in seen})
print(len(T),T)
for k in K:
    c=[t for t in T if (t,k) in seen]; print(k,len(c),[t for t in T if (t,k) not in seen][:12])
with open(G/'du-lieu/tinh_63_2020_2024.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['tinh','muc','2020','2021','2022','2023','2024','nguon','dia_chi'])
    for (t,k),v in sorted(seen.items()): w.writerow([t,k,*v,'Cục Thống kê, sách KT-XH 63 tỉnh 2020-2024',URL])
