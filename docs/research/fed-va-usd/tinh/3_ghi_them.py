"""Phép tính nghĩ ra sau khi thấy kết quả; chạy sau 2_uoc_luong.py, ghi thêm vào ket-qua.json."""
import io, contextlib, json, runpy
from pathlib import Path
import numpy as np, pandas as pd
P = Path(__file__).resolve().parent
with contextlib.redirect_stdout(io.StringIO()): g = runpy.run_path(str(P/'2_uoc_luong.py'))
B, D, ols, C, ci, ghi, SO, GD, DAY, quy, N, TEN = (g[k] for k in 'B D ols C ci ghi SO GD DAY quy N TEN'.split()); n0 = len(SO); S = {x['id']: x for x in SO}
GH = 'nghĩ ra sau khi thấy kết quả'
d = D.copy(); d['pt'] = d.dpi.shift(4); d['ut'] = d.du.shift(4)
for t in GD:
    x = d[GD[t][0]:GD[t][1]].dropna(subset=['di', 'pt', 'ut'])
    if t != 'truoc': x = x[(x.i >= DAY) & (x.i4 >= DAY)]
    b, V, df = ols(x.di, C(x.pt, x.ut), 8)
    for j, c in ((1, 'pi'), (2, 'u')): ghi(f'4P_C_tre4_{TEN[c][0]}_{t}', b[j], TEN[c][1], 'thay đổi 4 quý theo thay đổi 4 quý của năm trước đó', f'{x.index[0]}–{x.index[-1]}', len(x), ci(b[j], V[j, j]**.5, df), GH)
for t in ('truoc', 'gop'):
    base = D[GD[t][0]:GD[t][1]].dropna()
    f = lambda z: ols(z.i, C(z.i1, z.pi, z.u), 4)[0]
    loc = lambda z: z if t == 'truoc' else z[(z.i >= DAY) & (z.i1 >= DAY)]
    for j, c in ((2, 'pi'), (3, 'u')):
        that = f(loc(base))[j]; v = []
        for k in range(20, len(base)-19):
            z = base.copy(); z[c] = np.roll(base[c].values, k); v.append(f(loc(z))[j])
        v = np.array(v); lo, hi = np.percentile(v, [2.5, 97.5])
        ghi(f'4P_dich_vong_ngan_han_{TEN[c][0]}_{t}', np.median(v), 'điểm lãi suất ngay trong quý', 'dịch vòng, hệ số ngắn hạn cách A; trung vị', f'{GD[t][0]}–{GD[t][1]}', len(v), (lo, hi, '95% các lần dịch'), f'{GH}; hệ số thật {that:.3f}, {"ngoài" if that < lo or that > hi else "TRONG"} khoảng; tỷ lệ mạnh bằng hoặc hơn {np.mean(np.abs(v) >= abs(that)):.3f}')
for q in ('1994Q1', '1999Q2', '2004Q2', '2015Q4', '2022Q1'):
    z = quy.loc[q]; ghi(f'4P_lan_tang_dau_{q}_loi', z.pce_loi_4q, '%', 'lạm phát PCE lõi 4 quý ở quý tăng lần đầu', q, 1, None, GH); ghi(f'4P_lan_tang_dau_{q}_that_nghiep', z.that_nghiep, '%', 'thất nghiệp', q, 1, None, GH)
for k, ten in (('5K_tu_9_2026', 'tu_9_2026'), ('5K_2025', '2025'), ('5K_4_11_4_2025', '4_11_4_2025')):
    cl, usd = S[k+'_chenh_lech']['gia_tri'], S[k+'_usd']['gia_tri']
    for h in ('5M_chinh', '5E4_chenh_lech_euro'):
        v = S[h]['gia_tri']*cl; ghi(f'5P_{ten}_{h[:3].strip("_")}', v, '% USD rộng', f'hệ số {h} nhân thay đổi chênh lệch {cl}', S[k+'_usd']['ky'], 1, None, f'{GH}; USD thật {usd:.1f}%, tỷ lệ giải thích {100*v/usd:.0f}%')
u = N.usd_rong.dropna(); a, b = u.loc['2026-09-15'], u.loc['2026-12-08']; ghi('5P_usd_15_9_toi_8_12_2026', 100*(b/a-1), '%', 'USD rộng', '15/9–8/12/2026', 1, None, GH)
for h in ('truoc', 'gop'):
    r = S[f'4A_quan_tinh_{h}']['gia_tri']
    for c in ('lam_phat', 'that_nghiep'): ghi(f'4P_A_sau_4_quy_{c}_{h}', S[f'4A_{c}_{h}']['gia_tri']*(1-r**4), 'điểm lãi suất Fed sau 4 quý / +1 điểm', 'cách A, phần đã đi được sau 4 quý', S[f'4A_{c}_{h}']['ky'], None, None, GH)
b10 = u.loc['2026-12-10']; ghi('5P_usd_15_9_toi_10_12_2026', 100*(b10/a-1), '%', 'USD rộng, đúng khung ngày của chênh lệch lãi suất', '15/9–10/12/2026', 1, None, f"{GH}; hệ số M giải thích {100*S['5M_chinh']['gia_tri']*S['5K_tu_9_2026_chenh_lech']['gia_tri']/(100*(b10/a-1)):.0f}%")
v26 = u.loc['2026-01-01':]; ghi('5P_usd_thap_nhat_2026', v26.min(), 'điểm chỉ số', 'H.10', str(v26.idxmin())[:10], None, None, f'so với đỉnh 13/1/2025: {100*(v26.min()/u.loc["2025-01-13"]-1):.1f}%')
ghi('5P_lech_2025', S['5K_2025_usd']['gia_tri']-S['5M_chinh']['gia_tri']*S['5K_2025_chenh_lech']['gia_tri'], '% USD rộng', 'phần chênh lệch lãi suất không giải thích được, hệ số M', '2025', 1, None, GH)
y = N.my_10y.dropna(); ghi('5P_10y_moi_nhat', y.iloc[-1], '%', 'H.15', str(y.index[-1])[:10]); y = N.my_2y.dropna(); ghi('5P_2y_moi_nhat', y.iloc[-1], '%', 'H.15', str(y.index[-1])[:10])
for q in ('2009Q3', '2021Q4', '2026Q2'): ghi(f'4P_ls_that_{q}', quy.loc[q].ls_fed, '%', 'lãi suất Fed bình quân quý', q, 1)
for q in ('2025Q1', '2025Q4', '2026Q2'): ghi(f'4P_that_nghiep_{q}', quy.loc[q].that_nghiep, '%', 'thất nghiệp bình quân quý', q, 1)
E = g['E']; ghi('5P_ngay_9_12_2026_usd', E.y['2026-12-09'], '% USD rộng', 'từ trưa 9/12 tới trưa 10/12', '9/12/2026', 1, None, GH); ghi('5P_ngay_9_12_2026_2y', E.x['2026-12-09'], 'điểm', 'lợi suất 2 năm Mỹ', '9/12/2026', 1, None, GH)
for i, t in (('5E_chinh', 'E'), ('5M_chinh', 'M')): ghi(f'5P_R2_{t}', 100*float(S[i]['ghi_chu'].split('R2=')[1]), '% biến động USD giải thích được', f'R2 của {i}', S[i]['ky'], S[i]['n'])
# --- thêm sau lượt soát độc lập 25/12/2026 ---
SO2 = 'thêm sau khi người soát độc lập chỉ ra; người soát nghĩ ra sau khi thấy kết quả'
for i, m in (('4A_that_nghiep_gop', '4P_A_that_nghiep_gop_95'), ('5E_chinh', '5P_E_95'), ('4A_nua_duong_gop', '4P_nua_duong_gop_95')):
    for k in ('thap', 'cao'): ghi(f'{m}_{k}', S[i]['khong_chac'][k], S[i]['don_vi'], f'đầu {"dưới" if k == "thap" else "trên"} khoảng sai số 95% của {i}', S[i]['ky'], S[i]['n'], None, 'chép từ khoảng đã tính; dùng làm khoảng mức độ thay cho khoảng giữa các cách tính')
lui, ap, y2, e2, nt, hop = (g[k] for k in 'lui ap y2 e2 nt hop'.split())
def rong(ds):
    r = pd.DataFrame([dict(ngay=t, x=lui(y2, t, 0)-lui(y2, t, -1), xe=lui(e2, t, 0)-lui(e2, t, -1), y=lui(ap, t, 1)-lui(ap, t, -1)) for t in ds]).set_index('ngay'); r['xd'] = r.x-r.xe; return r
for ten, r in (('ngay_thuong', rong(nt)), ('ngay_hop', rong(hop))):
    for c, tc in (('x', 'my_2y'), ('xd', 'chenh_euro')):
        for ky, a in (('1/2006–12/2026', '2006'), ('2025–12/2026', '2025')):
            z = r[r.index >= a][['y', c]].dropna(); b, V, df = ols(z.y, C(z[c]), 2); r2 = np.corrcoef(z.y, z[c])[0, 1]**2
            ghi(f'5P_khung_khop_{ten}_{tc}' + ('_2025_2026' if a == '2025' else ''), b[1], '% USD rộng / +1 điểm lãi suất', f'{"thứ Ba, thứ Tư không họp" if ten == "ngay_thuong" else "ngày họp Fed"}; USD từ trưa hôm trước tới trưa hôm sau, lãi suất cuối hôm trước tới cuối hôm đó; Newey–West 2 trễ', ky, len(z), ci(b[1], V[1, 1]**.5, df), f'{SO2}; R2={r2:.2f}')
K = json.load(open(B/'ket-qua.json')); K['so'] = SO; json.dump(K, open(B/'ket-qua.json', 'w'), ensure_ascii=False, indent=1)
for s in SO[n0:]:
    k = s['khong_chac']; print(f"{s['id']:48s}{s['gia_tri']:8.3f} " + (f"[{k['thap']:.2f}; {k['cao']:.2f}]" if k else '') + f" n={s['n']} {s.get('ghi_chu','')}")
