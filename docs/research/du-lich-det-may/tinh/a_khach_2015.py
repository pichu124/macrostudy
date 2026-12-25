"""Lấy số khách theo nước (lũy kế từ đầu năm) từ lời văn báo cáo tháng 2014–2016 của Cục Thống kê -> du-lieu/khach_2015_2016_luy_ke.csv"""
import json,re,html,csv,unicodedata
from pathlib import Path
B=Path(__file__).resolve().parent.parent
P=json.load(open(B/'tai/bai_2014_2017.json'))
ID={'2015-01':4871,'2015-02':4874,'2015-04':7058,'2015-05':7073,'2015-06':7077,'2015-08':7087,'2015-09':7093,'2015-10':7131,'2015-11':7136,'2015-12':7139,
'2016-01':4446,'2016-02':4450,'2016-03':4454,'2016-04':4459,'2016-05':4469,'2016-06':4804,'2016-07':4813,'2016-08':4816,'2016-09':4832,'2016-10':4849,'2016-11':4859,'2016-12':4865,'2014-12':7193}
N='Anh|Pháp|Đức|I-ta-li-a|Ý|Tây Ban Nha|Hà Lan|Bỉ|Thụy Sỹ|Thụy Sĩ|Thụy Điển|Đan Mạch|Na Uy|Phần Lan|Liên bang Nga|Nga|Hoa Kỳ|Mỹ|Ca-na-đa|Canada|Ôx-trây-li-a|Ô-xtrây-li-a|Niu-di-lân|Hàn Quốc|Nhật Bản|Trung Quốc|Đài Loan|Thái Lan|Ma-lai-xi-a|Xin-ga-po'
rows=[]
for k,i in sorted(ID.items()):
    x=P[str(i)]; c=html.unescape(re.sub('<[^>]+>',' ',x['content']['rendered'])); c=unicodedata.normalize('NFC',re.sub(r'\s+',' ',c))
    (B/f'van-ban/nso{k}.txt').write_text(c)
    for m in re.finditer(rf'(?<![\w-])({N}) (?:ước tính )?(?:đạt )?([\d.,]+) (nghìn|triệu) lượt (?:người|khách),? (tăng|giảm) ([\d,]+)%',c):
        v=float(m[2].replace('.','').replace(',','.'))*(1000 if m[3]=='triệu' else 1); g=float(m[5].replace(',','.'))*(1 if m[4]=='tăng' else -1)
        rows.append([k,m[1],v,g,'Cục Thống kê, lời văn báo cáo tháng',x['link']])
w=csv.writer(open(B/'du-lieu/khach_2015_2016_luy_ke.csv','w')); w.writerow('ky nuoc nghin_luot_luy_ke so_cung_ky_pct nguon dia_chi'.split()); w.writerows(rows)
if __name__=='__main__':
    T={}
    for r in rows: T.setdefault(r[1],{})[r[0]]=(r[2],r[3])
    for n in T: print(n,{k:v for k,v in T[n].items()})
