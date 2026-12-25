"""Thêm sau khi soát (25/12/2026), chạy sau tinh.py. Không nâng bậc nào."""
import json
from pathlib import Path
B = Path(__file__).resolve().parent.parent
k = json.loads((B/'ket-qua.json').read_text()); S = [x for x in k['so'] if not x['id'].startswith(('36S_', '37S_'))]; g = {x['id']: x['gia_tri'] for x in S}
def t(id, v, dv, cach, ky):
    S.append(dict(id=id, gia_tri=round(v, 2), don_vi=dv, cach=cach+'; thêm sau khi soát', ky=ky, n=1, khong_chac=None, dung_ket_noi=False)); print(id, round(v, 2))
for r in (3, 4):
    q = 1+r/100; nam = round(g['36_nam_huong_nu_60'])
    t(f'36S_dong_nu_30_lai_{r}', sum(.22*q**(30-i-.5) for i in range(30)), 'năm lương, tính tới lúc nghỉ', f'nữ đóng 30 năm, lãi hơn mức tăng lương {r} điểm một năm', 'ví dụ')
    t(f'36S_nhan_nu_30_lai_{r}', sum(.75/q**(i+.5) for i in range(nam)), 'năm lương, tính tới lúc nghỉ', f'hưởng 75% trong {nam} năm, cùng lãi suất đó', 'ví dụ')
cl = g['37_con_lai_1_tre']
t('37S_hv_thue_kim_dong', (g['37_co_dinh']-50+23.69)/cl, 'trẻ', 'tiền thuê 23,69 triệu như trường Kim Đồng', 'ví dụ')
t('37S_hv_an_20_ngay', g['37_co_dinh']/(cl+.056*2), 'trẻ', 'tiền ăn tính 20 ngày một tháng thay cho 22', 'ví dụ')
k['so'] = S; (B/'ket-qua.json').write_text(json.dumps(k, ensure_ascii=False, indent=1))
