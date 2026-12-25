"""Thêm sau khi soát (25/12/2026), chạy sau các tệp khác. Không dùng để nâng bậc."""
import csv,json
from pathlib import Path
B=Path(__file__).resolve().parent.parent; k=json.loads((B/'ket-qua.json').read_text()); S=[x for x in k['so'] if not x['id'].startswith('S_')]; g={x['id']:x['gia_tri'] for x in S}
R=[r for r in csv.DictReader(open(B/'du-lieu/von_moi_theo_nuoc.csv'))]; V={r['ky']:float(r['trung_quoc'])+float(r['hong_kong']) for r in R if r['trung_quoc'] and r['hong_kong']}
O=[l.split(',') for l in open(B/'du-lieu/cif_fob_oecd.csv')]; nt=[float(l[4]) for l in O if l[0]=='USA' and l[1]=='9403' and l[3]=='2019'][0]
def t(id,v,dv,cach,ky): S.append(dict(id=id,gia_tri=round(v,3),don_vi=dv,cach=cach+'; thêm sau khi soát',ky=ky,n=1,khong_chac=dict(thap=None,cao=None,kieu=None),dung_ket_noi=False)); print(id,round(v,3))
my=((1+g['C1_rieng_my_vao']/100)*(1+g['C1_rieng_my_ra']/100))**.5*100; a=my*(1+g['C1_bien_do']/100)
t('S_my_gop',my,'mùa thu 2023 = 100','trung bình nhân hai chiều tuyến châu Mỹ','1–3/2024'); t('S_a_gop',a,'mùa thu 2023 = 100','như trên, tuyến châu Á','1–3/2024'); t('S_gap',a/my,'lần','tuyến châu Á chia tuyến châu Mỹ','1–3/2024')
t('S_noi_that_2019',nt,'% giá tới cảng Mỹ','biên cước, bảo hiểm của OECD','2019'); t('S_noi_that_2019_tang_50',nt/2,'%','cước tăng 50%, người mua chịu hết','2019')
t('S_tq_hk_2025',V['2025'],'tỷ USD vốn cấp mới','Trung Quốc cộng Hồng Công','2025'); t('S_tq_hk_2026',V['2026_11thang'],'tỷ USD vốn cấp mới','như trên','11 tháng 2026')
k['so']=S; (B/'ket-qua.json').write_text(json.dumps(k,ensure_ascii=False,indent=1))
