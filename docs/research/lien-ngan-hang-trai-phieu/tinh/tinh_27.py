import csv, json
from pathlib import Path
B=Path(__file__).resolve().parent.parent
D={r['ma']:float(r['gia_tri']) for r in csv.DictReader(open(B/'du-lieu/trai-phieu.csv'))}
S=[x for x in json.load(open(B/'tinh/so.json')) if not x['id'].startswith('27')]
def t(i,v,dv,cach,ky,n=1,lo=None,hi=None,kieu='không tính',gc=None):
    x=dict(id=i,gia_tri=round(v,2),don_vi=dv,cach=cach,ky=ky,n=n,khong_chac=dict(thap=lo and round(lo,2),cao=hi and round(hi,2),kieu=kieu),dung_ket_noi=False)
    if gc:x['ghi_chu']=gc
    S.append(x);print(i,x['gia_tri'],dv,lo,hi)
a=D['rl_9t2022']/9
t('27A_thang_truoc',a,'tỉ đồng mỗi tháng','VBMA 9 tháng 2022 chia 9','1–9/2022'); t('27A_giam_t11',100*(D['rl_t11_2022']/a-1),'%','Riêng lẻ tháng 11/2022 so bình quân tháng 1–9/2022','2022',gc='Mẫu số gồm cả 20 đợt ra công chúng')
t('27A_rieng_tru_cong',D['rl_yoy_11t2022']-D['cc_yoy_11t2022'],'điểm %','Mức đổi so cùng kỳ của riêng lẻ trừ ra công chúng, 11 tháng 2022; quy định riêng lẻ kéo thì phải âm','1–11/2022',gc='Phép so với nhóm không chịu Nghị định 65')
gop=(D['rl_11t2022']+D['cc_11t2022'])
t('27A_2024_so_2023',100*(D['tong_2024']/D['tong_2023']-1),'%','Tổng 2024 (VBMA) so 2023 tới 22/12 (MBS)','2023–2024',gc='Hai nguồn đếm khác nhau')
t('27A_2t2024_tren_nam',100*D['rl_2t2024']/D['tong_2024'],'%','Phần của hai tháng đầu trong cả năm 2024','2024')
nh=D['tong_2024']*D['nh_pct_2024']/100; bd=D['tong_2024']*D['bds_pct_2024']/100
t('27B_nh_2024',nh/1000,'nghìn tỉ đồng','Tỷ trọng ngân hàng nhân tổng','2024'); t('27B_bds_2024',bd/1000,'nghìn tỉ đồng','Tỷ trọng nhà đất nhân tổng','2024')
t('27B_nh_tang',100*(nh/D['nh_2023']-1),'%','Ngân hàng 2024 so 2023','2023–2024'); t('27B_bds_tang',100*(bd/D['bds_2023']-1),'%','Nhà đất 2024 so 2023','2023–2024')
t('27B_phan_nh',100*(nh-D['nh_2023'])/(D['tong_2024']-D['tong_2023']),'%','Phần của ngân hàng trong mức tăng tổng 2023–2024','2023–2024')
tong=D['ct_tong']/(D['ct_pct']/100); tong2=D['lh_bds']/(D['lh_bds_pct']/100)
b=100*D['ct_bds']/D['lh_bds']; k=[100*(D['ct_tong']-D['ct_bds'])/(x-D['lh_bds']) for x in (tong,tong2)]
t('27C_bds',b,'%','Nhà đất: chậm trả chia đang lưu hành','17/3/2023'); t('27C_khac',k[0],'%','Các ngành khác: chậm trả chia đang lưu hành (tổng suy từ 8,15%)','17/3/2023',1,min(k),max(k),'hai cách suy tổng lưu hành')
t('27C_ty_so',b/k[0],'lần','Tỷ lệ chậm trả nhà đất chia các ngành khác','17/3/2023',1,b/max(k),b/min(k),'hai cách suy tổng lưu hành'); t('27C_hieu',b-k[0],'điểm %','Hiệu hai tỷ lệ','17/3/2023')
t('27C_phan_bds',100*D['ct_bds']/D['ct_tong'],'%','Nhà đất trong tổng chậm trả','17/3/2023')
t('27D_2024_2023',D['ls_7t2024']-D['ls_2023'],'điểm %','Lãi phát hành bình quân 7 tháng 2024 trừ 2023','2023–2024')
t('27E_scb',100*D['scb_tra']/D['scb_no'],'%','Đã trả chia phải bồi hoàn','tới 30/10/2026'); t('27E_2026_8t',D['tong_8t2026']/1000,'nghìn tỉ đồng','VBMA','1/1–28/8/2026')
t('27A_cong_chung_8t2026',100*(D['tong_8t2026']-D['rl_8t2026'])/D['tong_8t2026'],'%','Tỷ trọng ra công chúng','1/1–28/8/2026')
for x in S: x['id']=x['id']
json.dump(S,open(B/'tinh/so.json','w'),ensure_ascii=False,indent=1)
json.dump({'phuong_phap_sha256':open(B/'tinh/ma_phuong_phap.txt').read().split()[0],'so':S},open(B/'ket-qua.json','w'),ensure_ascii=False,indent=1)
