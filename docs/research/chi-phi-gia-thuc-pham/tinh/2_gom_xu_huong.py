"""Tỷ lệ doanh nghiệp chế biến, chế tạo báo chi phí và giá bán tăng/giữ/giảm so quý trước (Cục Thống kê)."""
import glob,re,csv,json
from pathlib import Path
B=Path(__file__).resolve().parent.parent
LM={'I':1,'II':2,'III':3,'IV':4}
url={}
for l in open('kho-tam'):
    m=re.search(r'/(20\d\d)/(\d\d)/bao-cao-xu-huong',l)
    if m: url['xhp_%s_%s'%m.groups()]=l.strip()
url['xh_q3']='https://www.nso.gov.vn/wp-content/uploads/2026/10/3.1.-BC-phan-tich-xu-huong-SXKD-nganh-CNXD_QuyIII.2026-02.10.pdf'
P=r'\((?:trong đó )?(\d+,\d+)%?(?: doanh nghiệp| DN)?[^()\d]*tăng[^()\d]{0,8}(\d+,\d+)%?[^()]*\)'
ra={}
def them(q,k,t,g,ng,loai):
    t,g=[float(x.replace(',','.')) for x in(t,g)]
    ra.setdefault((q,k),[]).append((t,g,round(100-t-g,1),loai,ng))
for f in sorted(glob.glob(str(B/'van-ban/xhp_20*.txt')))+[str(B/'van-ban/xh_q3.txt')]:
    n=Path(f).stem; s=re.sub(r'\s+',' ',open(f).read())
    if n in('xhp_2019_12','xhp_2020_03'): continue
    y,mo=(2026,10) if n=='xh_q3' else map(int,n[4:].split('_'))
    # tháng đăng -> quý báo cáo
    q=(y,mo//3) if mo%3==0 else (y,(mo-1)//3) if mo>1 else (y-1,4)
    qt=(q[0],q[1]-1) if q[1]>1 else (q[0]-1,4)
    for k,mau in(('chi_phi',r'[Cc]hi phí (?:sản xuất|SX)[^()]{0,230}?'),('gia_ban',r'[Gg]iá (?:bán )?bình quân[^()]{0,230}?')):
        ds=[m for m in re.finditer(mau+P,s) if 'xây dựng' not in m[0]]
        ht=[m for m in ds if not re.search(r'dự báo|dự kiến',m[0]) or n=='xhp_2020_09' and 'quý III/2020 so với' in m[0]]
        tr=[m for m in ds if 'tương ứng' in s[max(0,m.start()-130):m.start()]]
        ht=[m for m in ht if m not in tr]
        if ht: them(q,k,ht[0][1],ht[0][2],n,'bao_cao')
        if tr: them(qt,k,tr[0][1],tr[0][2],n,'nhac_lai')
with open(B/'du-lieu/chi_phi_gia_ban_theo_quy.csv','w') as o:
    w=csv.writer(o); w.writerow(['quy','chi_tieu','tang_pct','giu_pct','giam_pct','can_bang','khop_voi_ky_sau','nguon','dia_chi'])
    for (q,k),v in sorted(ra.items()):
        bc=[x for x in v if x[3]=='bao_cao'] or v; x=bc[0]; nl=[a for a in v if a[3]=='nhac_lai']
        w.writerow(['%dQ%d'%q,k,*x[:3],round(x[0]-x[2],1),'' if not nl or x is nl[0] else ('khớp' if nl[0][:2]==x[:2] else 'lệch %s/%s'%nl[0][:2]),'Cục Thống kê, '+x[4],url.get(x[4],'')])
