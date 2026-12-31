import json
from pathlib import Path
D=Path(__file__).resolve().parent.parent
so=[]
def r(id,v,dv,cach,ky,ghi=''): so.append(dict(id=id,gia_tri=v,don_vi=dv,cach=cach,ky=ky,n=1,khong_chac=None,dung_ket_noi=False,ghi_chu=ghi))
cu=[5310,4730,4140,3700]; moi=[5700,5080,4450,4040]
for i,(a,b) in enumerate(zip(cu,moi),1): r(f'gd_luong_vung_{i}',round((b/a-1)*100,1),'% tăng',f'{b}/{a} nghìn đồng (gd12)','từ 1/1/2027')
r('gd_lop_30_tre',round(2.2*390),'nghìn đồng/lớp/tháng','2,2 giáo viên (gd32) × 390 nghìn đồng (gd12)','từ 1/1/2027','ví dụ: vùng I, mọi giáo viên hưởng đúng mức sàn; chưa kể bảo hiểm')
r('gd_moi_tre',round(2.2*390/30,1),'nghìn đồng/trẻ/tháng','như trên, chia 30 trẻ','từ 1/1/2027','ví dụ')
r('gd_tnld_10tr',round(10000*(0.005-0.003),1),'nghìn đồng/tháng','10 triệu đồng × (0,5% − 0,3%) (gd33, gd34)','1/2–31/12/2027','ví dụ')
r('gd_gtgt_5tr',round(5000*(1.10/1.08-1),1),'nghìn đồng/tháng','5 triệu đồng đã gồm thuế 8%, đổi sang 10%, chuyển hết sang khách','từ 1/1/2027','ví dụ')
for k,v in (('phuong_an_1',1863),('phuong_an_2',2853),('het_han',5823),('het_han_nk_toi_da',7422.49792)): r('gd_xang_30l_'+k,round(30*v/1000),'nghìn đồng/tháng',f'30 lít E10 × {v} đồng (gia-xang-cpi, 3A_2027_e10_*)','từ 1/1/2027','ví dụ; giá thế giới đứng yên')
r('gd_xang_30l_da_ky',round(30*1891/1000),'nghìn đồng/tháng','30 lít E10 × 1891 đồng (gia-xang-cpi/x75)','từ 1/1/2027','ví dụ')
r('gd_xang_30l_tu_1_4',round(30*5287.9/1000),'nghìn đồng/tháng','30 lít E10 × 5287.9 đồng (gia-xang-cpi, 3A_2027_04_e10)','từ 1/4/2027, thêm so với quý 1','ví dụ; giá thế giới đứng yên, chưa kể thuế nhập khẩu')
r('gd_thue_24tr',round(24*0.05,1),'triệu đồng/năm','24 triệu đồng (gd04) × 5% (gd06)','kỳ tính thuế 2026','bậc thuế thấp nhất, trừ đủ 24 triệu')
r('gd_giam_tru_1_con',round(15.5+6.2,1),'triệu đồng/tháng','15,5 + 6,2 triệu đồng (gd05)','từ kỳ tính thuế 2026','một người nộp thuế, một người phụ thuộc')
r('gd_ho_tro_160_nam',160*9,'nghìn đồng/năm học','160 nghìn đồng × 9 tháng (h44)','từ 1/2/2027')
r('gd_hcm_7_tre',285*7,'trẻ, nhiều nhất','285 nhóm × 7 trẻ (gd09)','8/2026','mức trần nếu nhóm nào cũng đủ và không quá 7 trẻ')
r('gd_hcm_7_tre_pct',round(285*7/469393*100,1),'% trẻ đang học ở TP.HCM','1.995 / 469.393 (h40)','2026','hai mốc cách nhau ba tháng')
r('gd_an_trua_them',360-160,'nghìn đồng/tháng','360 − 160 (gd26)','từ tháng 1/2027')
json.dump(dict(phuong_phap_sha256=None,so=so),open(D/'ket-qua.json','w'),ensure_ascii=False,indent=1)
for x in so: print(x['id'],x['gia_tri'],x['don_vi'])
