"""Cộng trừ cho bài Fed–USD. Không ước lượng mới. Đọc số đã gom của nhóm fed-va-usd và dulieu/."""
import csv, json
from pathlib import Path
F = Path('../../kho/fed/du-lieu'); K = Path('../../gop/kho')
ng = {r['ngay']: r for r in csv.DictReader(open(F/'ngay.csv'))}
pce = {r['thang']: r for r in csv.DictReader(open(F/'pce_thang.csv'))}
cpi = {r['ky']: float(r['gia_tri']) for r in csv.DictReader(open(K/'dulieu/us_cpi_loi_yoy.csv'))}
v = lambda d, k: float(ng[d][k])
S = []
def ghi(id, x, dv, cach, ky, note=None):
    S.append(dict(id=id, gia_tri=round(x, 4), don_vi=dv, cach=cach, ky=ky, n=1, khong_chac=None, dung_ket_noi=False, **({'ghi_chu': note} if note else {})))
def pt(id, a, b): ghi(id, (v(b, 'usd_rong')/v(a, 'usd_rong')-1)*100, '% chỉ số USD rộng', 'cuối kỳ chia đầu kỳ, Fed H.10', f'{a} tới {b}')
def di(id, a, b, k, ten): ghi(id, v(b, k)-v(a, k), 'điểm', ten+', cuối trừ đầu', f'{a} tới {b}')
MY, MY10, EU = ('my_2y', 'lợi suất 2 năm Mỹ, H.15'), ('my_10y', 'lợi suất 10 năm Mỹ, H.15'), ('euro_2y', 'lợi suất 2 năm khu vực euro (trái phiếu hạng AAA), ECB')
pt('F_usd_2025_truoc_khi_giam', '2024-12-31', '2025-09-16'); pt('F_usd_2025_sau_khi_giam', '2025-09-16', '2025-12-31')
pt('F_usd_thang_3_2026', '2026-02-27', '2026-03-31')
pt('F_usd_he_2026', '2026-06-30', '2026-09-15')
for a, b, t in (('2026-06-30', '2026-09-15', 'he_2026'), ('2026-09-15', '2026-12-10', 'thu_2026')):
    di('F_my2y_'+t, a, b, *MY); di('F_euro2y_'+t, a, b, *EU)
    ghi('F_chenh_'+t, (v(b, 'my_2y')-v(a, 'my_2y'))-(v(b, 'euro_2y')-v(a, 'euro_2y')), 'điểm', 'thay đổi Mỹ trừ thay đổi euro, 2 năm', f'{a} tới {b}')
di('F_my2y_tu_8_9', '2026-09-08', '2026-12-10', *MY); di('F_euro2y_tu_8_9', '2026-09-08', '2026-12-10', *EU)
pt('F_usd_ngay_16_9', '2026-09-16', '2026-09-17'); pt('F_usd_ngay_9_12', '2026-12-09', '2026-12-10')
ghi('F_usd_hai_ngay_tang', sum(s['gia_tri'] for s in S if s['id'] in ('F_usd_ngay_16_9', 'F_usd_ngay_9_12')), '%', 'cộng hai ngày Fed tăng lãi suất', '16/9 và 9/12/2026, trưa hôm đó tới trưa hôm sau')
for i, d, p in (('F_my2y_ngay_16_9', '2026-09-16', '2026-09-15'), ('F_my2y_ngay_9_12', '2026-12-09', '2026-12-08')): di(i, p, d, *MY)
pt('F_usd_can_thiep_yen', '2026-07-29', '2026-07-31')
pt('F_usd_so_dinh_2025', '2025-01-13', '2026-12-18'); pt('F_usd_so_cuoi_2024', '2024-12-31', '2026-12-18')
for t, d in (('27_2', '2026-02-27'), ('15_9', '2026-09-15'), ('22_12', '2026-12-22')): ghi('F_my10y_'+t, v(d, 'my_10y'), '%', 'lợi suất 10 năm Mỹ, H.15', d)
d = max((r for r in ng.values() if r['ngay'] >= '2026' and r['my_10y']), key=lambda r: float(r['my_10y'])); ghi('F_my10y_dinh', float(d['my_10y']), '%', 'mức cao nhất năm 2026, H.15', d['ngay'])
def yoy(m, k): y, t = m.split('-'); return (float(pce[m][k])/float(pce[f'{int(y)-1}-{t}'][k])-1)*100
for m in ('2026-02', '2026-05', '2026-10'):
    for k, t in (('pce', 'pce'), ('pce_loi', 'pce_loi')): ghi(f'F_{t}_{m}', yoy(m, k), '% so với 12 tháng trước', 'BEA qua DBnomics, số đã sửa', m)
for m in ('2025-09', '2026-05', '2026-08', '2026-11'): ghi('F_cpi_loi_'+m, cpi[m], '% so với 12 tháng trước', 'chép từ dulieu/us_cpi_loi_yoy.csv, BLS', m)
for m in ('2025-09', '2026-08'): ghi('F_pce_loi_'+m, yoy(m, 'pce_loi'), '% so với 12 tháng trước', 'BEA qua DBnomics, số đã sửa', m)
json.dump({'phuong_phap_sha256': None, 'so': S}, open(Path(__file__).parents[1]/'ket-qua.json', 'w'), ensure_ascii=False, indent=1)
for s in S: print(s['id'], s['gia_tri'], s['ky'])
