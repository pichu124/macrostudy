"""Thêm sau khi có người soát (25/12/2026), không dùng để nâng bậc. Chạy sau 2_tinh.py: python3 tinh/3_sau_soat.py"""
import json, io, contextlib, runpy
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parent
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(str(P/'2_tinh.py'))
globals().update({k: v for k, v in g.items() if not k.startswith('__')})
n0 = len(SO); GC = 'thêm sau khi có người soát'
ghi('S_A_2025_2026', cny, L(giau, 3, 'u'), '2025-01', Z, [f'u{i}' for i in range(4)], '% USD/CNY / +1% USD thế giới', 'như A1, chỉ từ 2025'); SO[-1]['ghi_chu'] = GC
for i, a, z in (('2022_2024', '2022-01', '2024-12'), ('2025_2026', '2025-01', Z)): ghi(f'S_D_{i}', vnd, J(L(cny, 1, 'c'), U2, L(kv, 1, 'k')), a, z, ['c0', 'c1'], '% USD/VND / +1% USD/CNY', 'như D2, riêng giai đoạn'); SO[-1]['ghi_chu'] = GC
d3 = t.my_3m-t.cn_3m
for k in ('2025-08', '2026-01', '2026-04'): them('S_chenh_3m_'+k.replace('-', '_'), d3[k], 'điểm %', 'lãi suất ba tháng Mỹ trừ Trung Quốc', k, 1, None, GC)
nn = nn.cny.dropna()
for k in ('2026-12-08', '2026-12-18'): them('S_cny_'+k.replace('-', '_'), nn[:k].iloc[-1], 'nhân dân tệ / 1 USD', 'Fed H.10', nn[:k].index[-1], 1, None, GC)
c0 = nn[:'2025-12-31']; them('S_cny_tu_cuoi_2025', 100*(nn[:'2026-12-18'].iloc[-1]/c0.iloc[-1]-1), '% USD/CNY', f'{nn[:"2026-12-18"].index[-1]} so với {c0.index[-1]}, số ngày', None, 1, None, GC)
w = W[W.c < 1.5]; them('S_thang_khac_dong_yeu', 100*(w.v > 0).mean(), '% số tháng', 'tiền đồng mất giá trong các tháng tệ không yếu đi từ 1,5%', f'{A}–{Z}', len(w), None, GC)
h9 = h[h.nam.isin([2025, 2026]) & (h.thang <= 9) & (h.mat_hang == 'Chất dẻo nguyên liệu') & ~h.tq].groupby('nam')[['luong', 'nghin_usd']].sum(); gia = h9.nghin_usd/h9.luong
them('S_gia_chat_deo_noi_khac_9t2026', 100*(gia[2026]/gia[2025]-1), '%', 'giá bình quân một tấn hạt nhựa từ nơi khác, 9 tháng 2026 so với cùng kỳ', None, 9, None, GC)
them('S_luong_chat_deo_noi_khac_9t2026', 100*(h9.luong[2026]/h9.luong[2025]-1), '%', 'số tấn hạt nhựa từ nơi khác, 9 tháng 2026 so với cùng kỳ', None, 9, None, GC)
st = h[h.mat_hang == 'Sắt thép các loại']
for i, a, b in (('truoc_thue', '2024-11', '2025-02'), ('dau_2026', '2025-12', '2026-04'), ('gan_day', '2026-05', '2026-09')):
    v = st[(st.ky >= a) & (st.ky <= b)]; them(f'S_phan_thep_{i}', 100*v[v.tq].luong.sum()/v.luong.sum(), '% số tấn thép nhập từ các nước trong biểu', 'phần từ Trung Quốc', f'{a}–{b}', v.ky.nunique(), None, GC)
ky = {q['id']: q for q in SO}
them('S_khong_ten_9t2026', 100-ky['H_tieu_dung_9t2026']['gia_tri']-ky['H_lan_lon_9t2026']['gia_tri']-ky['H_dau_vao_9t2026']['gia_tri'], '% tổng nhập từ Trung Quốc', 'phần không nằm trong nhóm nào', '1–9/2026', 9, None, GC)
a_, b_ = M(2025, TD), M(2026, TD); them('S_tieu_dung_tang', 100*(b_/a_-1), '%', 'nhóm tiêu dùng nhận ra được, 9 tháng 2026 so với cùng kỳ', None, 9, None, GC)
json.dump({'phuong_phap_sha256': hashlib.sha256((B/'phuong-phap.md').read_bytes()).hexdigest(), 'so': SO}, open(B/'ket-qua.json', 'w'), ensure_ascii=False, indent=1)
for q in SO[n0:]: print(q['id'], q['gia_tri'], q['khong_chac'] and (q['khong_chac']['thap'], q['khong_chac']['cao']), q['ky'], q['n'])
