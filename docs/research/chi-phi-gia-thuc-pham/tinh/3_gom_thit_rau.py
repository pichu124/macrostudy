"""Rút % thay đổi so tháng trước của giá thịt lợn, rau, gạo từ chữ báo cáo CPI/KT-XH của Cục Thống kê; giữ câu gốc để soát."""
import glob,re,csv
from pathlib import Path
B=Path(__file__).resolve().parent.parent; S=Path('../../the-mau')
W={'một':1,'giêng':1,'hai':2,'ba':3,'tư':4,'năm':5,'sáu':6,'bảy':7,'tám':8,'chín':9,'mười':10,'mười một':11,'mười hai':12}
def thang(t):
    m=re.search(r'tháng (\d+|mười hai|mười một|mười|một|giêng|hai|ba|tư|năm|sáu|bảy|tám|chín)\b[^\n]{0,60}?năm (20\d\d)',t.lower())
    if m: return int(m[2]),int(m[1]) if m[1].isdigit() else W[m[1]]
    m=re.search(r'quý (iv|iii|ii|i)\b[^\n]{0,30}?năm (20\d\d)',t.lower())
    if m: return int(m[2]),{'i':3,'ii':6,'iii':9,'iv':12}[m[1]]
ds=[]
for f in glob.glob(str(S/'tai-ve/nso/chu/*.txt')):
    s=open(f,errors='replace').read(); L=s.split('\n'); k=thang(L[0]); u=L[1] if len(L)>1 else ''
    if k and k[0]>=2018: ds.append((k,0 if 'giá tiêu dùng' in L[0].lower() else 1,f,u,s))
for f in glob.glob(str(S/'van-ban/nso_cpi_20*.txt')):
    m=re.search(r'cpi_(\d{4})_(\d\d)',f); y,mo=int(m[1]),int(m[2]); s=open(f,errors='replace').read()
    t=re.search(r'tháng\s+(\d+)\s*[/,]?\s*(?:năm\s+)?(20\d\d)',s[:600]); 
    ds.append(((y,mo-1) if mo>1 else (y-1,12),-1,f,re.search(r'https?://\S+',s[:900])[0] if re.search(r'https?://\S+',s[:900]) else '',s))
M={'thit_lon':r'[Gg]iá (?:thịt (?:lợn|heo)|heo)(?: hơi)?','rau':r'[Gg]iá (?:nhóm )?rau(?: tươi| xanh|,)*(?: khô)?(?: và chế biến)?(?: các loại)?','gao':r'[Gg]iá (?:nhóm )?gạo'}
ra={}
for k,uu,f,u,s in sorted(ds):
    s=re.sub(r'\s+',' ',s)
    for n,p in M.items():
        for m in re.finditer(p+r'(?: tháng \d+(?:/20\d\d)?)?(?: tiếp tục)?(?: cả nước)? (tăng|giảm)(?: cao)? (\d+,\d+)%([^.;]{0,90})',s):
            if re.search(r'cùng kỳ|năm trước|bình quân|quý trước|cùng quý|đóng góp|tháng 12/|(?:làm|tác động)[^)]{0,30}CPI chung (?:tăng|giảm) (?:0,[2-9]|[1-9])',m[3]) : continue
            tr=s[max(0,m.start()-230):m.start()]
            if re.search(r'cùng kỳ năm trước[^.]{0,120}$|[Bb]ình quân [^.]{0,150}$|so với cùng[^.]{0,120}$',tr): continue
            v=float(m[2].replace(',','.'))*(1 if m[1]=='tăng' else -1)
            ra.setdefault((k,n),[]).append((v,Path(f).name,u,m[0][:150])); break
with open(B/'du-lieu/thit_rau_gao_thang.csv','w') as o:
    w=csv.writer(o); w.writerow(['ky','mat_hang','mom_pct','so_tep_khop','so_tep_co','cau','nguon','dia_chi'])
    for ((y,mo),n),v in sorted(ra.items(),key=lambda x:(x[0][1],x[0][0])):
        if len(v)<2: continue
        c=max(set(x[0] for x in v),key=[x[0] for x in v].count); g=[x for x in v if x[0]==c][0]
        if sum(x[0]==c for x in v)<2: continue
        w.writerow(['%d-%02d'%(y,mo),n,c,sum(x[0]==c for x in v),len(v),g[3],'Cục Thống kê, '+g[1],g[2]])
