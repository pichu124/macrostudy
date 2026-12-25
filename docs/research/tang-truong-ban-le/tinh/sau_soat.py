"""Thêm sau khi soát (25/12/2026), chạy sau c_tinh.py. Không dùng để nâng bậc."""
import json
from pathlib import Path
B=Path(__file__).resolve().parent.parent
ma=(B/'tinh/c_tinh.py').read_text().split('\nN=[2021')[0]; moi={'__file__':str(B/'tinh/c_tinh.py')}; exec(ma,moi)
bang,gop,tang=moi['bang'],moi['gop'],moi['tang']
k=json.loads((B/'ket-qua.json').read_text()); S=[x for x in k['so'] if '_S_' not in x['id']]; g={x['id']:x['gia_tri'] for x in S}
def t(id,v,dv,cach,ky,n=1,kc=None):
    S.append(dict(id=id,gia_tri=round(float(v),3),don_vi=dv,cach=cach+'; thêm sau khi soát',ky=ky,n=n,khong_chac=kc,dung_ket_noi=False)); print(id,round(float(v),3),n,kc)
u='điểm % tăng trưởng GRDP khi vốn tăng thêm bằng 1% GRDP'
for id,a,b,ten in (('28_S_von_nam_nay',0,1,'vốn năm nay'),('28_S_von_nam_sau',1,0,'vốn năm sau')):
    r=bang(tang,[gop('von_nn',a),gop('von_nn',b)],[2021,2022,2023]); t(id,r[0],u,f'63 tỉnh, để vốn năm nay và năm sau cùng lúc; hệ số của {ten}','2021-2023',r[3],dict(thap=round(r[1],3),cao=round(r[2],3),kieu='khoảng 95%, sai số gộp theo tỉnh'))
t('28_S_gdp_moi_lao_dong',(1.0901/1.013-1)*100,'%','GDP thực +9,01% trừ mức tăng số người có việc +1,3%','9 tháng 2026')
f=(1-1/(1.174*1.0101))/(1-1/1.174)
t('29_S_F_cao',g['29_F_tran_cao']*f,'% phần tăng của tổng mức','Như 29_F_tran_cao, tính cả giá USD bình quân tăng 1,01%','9 tháng 2026')
t('29_S_F_giua',g['29_F_giua']*f,'% phần tăng của tổng mức','Như 29_F_giua, tính cả giá USD bình quân tăng 1,01%','9 tháng 2026')
k['so']=S; (B/'ket-qua.json').write_text(json.dumps(k,ensure_ascii=False,indent=1))
