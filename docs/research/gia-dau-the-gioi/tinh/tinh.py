# Chạy: python3 -I tinh.py <thư mục dau>. Làm lại mọi số của thẻ 1.
import csv, hashlib, json, sys
from pathlib import Path
import numpy as np
B = Path(sys.argv[1]); rng = np.random.default_rng(20261225)
R = list(csv.DictReader(open(B/'du-lieu/brent_ngay.csv')))
D = np.array([r['ngay'] for r in R]); P = np.array([float(r['usd_thung']) for r in R]); N = len(P)
L1 = '1987-10-10 1990-08-08 1991-01-18 1991-08-20 1993-01-14 1993-06-28 1996-09-04 1998-02-24 1998-12-18 2002-09-27 2003-03-21 2004-03-23 2008-08-12 2013-08-29 2014-03-04 2014-09-01 2018-04-12 2020-01-07'.split()
L0 = '1989-12-21 1991-08-09 1994-02-08 1999-03-25 1999-12-28 2001-09-12 2001-10-09 2004-08-03 2005-07-08 2006-08-11 2007-05-01 2009-12-29 2011-05-03 2015-11-17 2016-07-16 2017-08-22'.split()
L2 = '2011-02-21 2019-09-16 2022-02-24 2023-10-09 2023-12-18 2024-04-15 2024-10-01 2025-06-13 2026-03-02'.split()
MAT = ['1990-08-08', '2003-03-21', '2011-02-21', '2026-03-02']; KHO = ['1991-01-18', '2022-02-24']
H = [0, 5, 20, 60, 120]; GOC = 5
S = []
def ghi(i, v, dv, cach, ky, n, th=None, cao=None, kieu='', gc=''):
    x = dict(id=i, gia_tri=None if v is None else round(float(v), 2), don_vi=dv, cach=cach, ky=ky, n=int(n), khong_chac=dict(thap=None if th is None else round(float(th), 2), cao=None if cao is None else round(float(cao), 2), kieu=kieu), dung_ket_noi=False)
    if gc: x['ghi_chu'] = gc
    S.append(x)
ix = lambda d: int(np.searchsorted(D, d))
def doi(t, h):                       # % từ 5 phiên trước tới phiên h
    t = np.asarray(t); ok = (t-GOC >= 0) & (t+h < N); r = np.full(len(t), np.nan)
    r[ok] = 100*(P[t[ok]+h]/P[t[ok]-GOC]-1); return r
def tb(x): x = x[~np.isnan(x)]; return x.mean()
KY = 'EIA Brent ngày, 20/5/1987-22/12/2026'
def rut(n, hmax):                   # n ngày ngẫu nhiên cách nhau từ 20 phiên
    while 1:
        t = np.sort(rng.integers(GOC, N-hmax, n))
        if n == 1 or np.diff(t).min() >= 20: return t
NG = {}
def ngau(n, h, k=10000):
    if (n, h) not in NG:
        a = np.array([doi(rut(n, h), h) for _ in range(k)]); NG[n, h] = (a.mean(1), np.median(a, 1))
    return NG[n, h]
def do(ten, ds, hs=H, lech=0):
    t = np.array([ix(d) for d in ds])-lech
    for h in hs:
        x = doi(t, h); x = x[~np.isnan(x)]; tat = doi(np.arange(GOC, N-h), h)
        for k, f in (('tb', np.mean), ('tv', np.median)):
            sim = ngau(len(x), h)[k == 'tv']; nen = f(tat); v = f(x)-nen; s = sim-nen
            p = (1+(np.abs(s) >= abs(v)).sum())/(1+len(s)); q = np.percentile(s, [2.5, 97.5])
            ghi(f'{ten}_{k}_h{h}', v, '% so với lúc thường', f'{"trung bình" if k=="tb" else "trung vị"} các đợt trừ mọi cửa sổ cùng độ dài', KY, len(x), v-q[1], v-q[0], 'khoảng 95% từ 10.000 lần rút ngày ngẫu nhiên', f'p={p:.4f}; thô={f(x):.2f}; lúc thường={nen:.2f}')
do('L1', L1); do('L0', L0); do('L1gia_lui60', L1, [0, 5, 20], 60); do('L2', L2); do('L1L2', L1+L2)
mat = MAT; khong = [d for d in L1+L2 if d not in MAT+KHO]
do('mat', mat, [20, 60, 120]); do('khong_mat', khong, [20, 60, 120])
do('mat_ca_kho', MAT+KHO, [20, 60, 120]); do('mat_bo2026', MAT[:3], [20, 60, 120]); do('mat_chi_L1', MAT[:2], [20, 60])
for h in H:                          # C: vùng dầu trừ nơi khác
    a = doi([ix(d) for d in L1], h); b = doi([ix(d) for d in L0], h)
    k = [rng.choice(a, len(a)).mean()-rng.choice(b, len(b)).mean() for _ in range(10000)]; q = np.percentile(k, [2.5, 97.5])
    ghi(f'C_h{h}', a.mean()-b.mean(), '% L1 trừ L0', 'trung bình căng thẳng vùng dầu trừ trung bình căng thẳng nơi khác', KY, len(a)+len(b), *q, 'rút lại 95%')
for h in (20, 60):                   # mất thật trừ không mất: hoán vị
    a = doi([ix(d) for d in mat], h); b = doi([ix(d) for d in khong], h); v = a.mean()-b.mean(); g = np.concatenate([a, b])
    s = []
    for _ in range(10000): g = rng.permutation(g); s.append(g[:len(a)].mean()-g[len(a):].mean())
    k = [rng.choice(a, len(a)).mean()-rng.choice(b, len(b)).mean() for _ in range(10000)]
    ghi(f'mat_tru_khong_h{h}', v, '%', 'nhóm mất nguồn cung thật trừ nhóm không mất', KY, len(g), *np.percentile(k, [2.5, 97.5]), 'rút lại 95%', f'p hoán vị={(1+(np.abs(s)>=abs(v)).sum())/10001:.4f}')
x = doi([ix(d) for d in L1], 20); nen = tb(doi(np.arange(GOC, N-20), 20)); bo = [np.delete(x, i).mean()-nen for i in range(len(x))]
ghi('L1_bo_mot_thap', min(bo), '% so với lúc thường', 'cách A, h=20, bỏ một đợt', KY, 17, gc='bỏ '+L1[int(np.argmin(bo))]); ghi('L1_bo_mot_cao', max(bo), '% so với lúc thường', 'cách A, h=20, bỏ một đợt', KY, 17, gc='bỏ '+L1[int(np.argmax(bo))])
for h in (5, 20, 60): x = doi([ix(d) for d in L1], h); ghi(f'L1_so_dot_tang_h{h}', (x > 0).sum(), 'đợt', 'đếm L1 có giá cao hơn giá gốc', KY, len(x), gc=f'lúc thường {100*(doi(np.arange(GOC,N-h),h)>0).mean():.0f}% cửa sổ tăng')
def nua(t):                          # đỉnh trong 20 phiên, số phiên tới khi mất nửa phần tăng
    g = P[t-GOC]; w = P[t:min(t+21, N)]; j = int(w.argmax()); dinh = 100*(w[j]/g-1)
    sau = P[t+j:min(t+j+251, N)]; m = np.nonzero(sau <= g+(w[j]-g)/2)[0]
    return dinh, (int(m[0]) if len(m) else None), len(sau)-1
bang = []
for ds, ten in ((L1, 'L1'), (L0, 'L0'), (L2, 'L2')):
    for d in ds:
        t = ix(d); dn, nn, con = nua(t); r = dict(danh_sach=ten, ngay=d, phien0=D[t], gia_goc=P[t-GOC], dinh20_pct=round(dn, 1), phien_mat_nua=nn, phien_con_lai=con, **{f'h{h}': (None if t+h >= N else round(float(doi([t], h)[0]), 1)) for h in H})
        r['nhom'] = 'mat' if d in MAT else 'kho_xep' if d in KHO else 'khong_mat'; bang.append(r)
        m = d.replace('-', '')
        ghi(f'dot_{ten}_{m}_dinh', dn, '% trên giá gốc', 'đỉnh trong 20 phiên', d, 1)
        for h in (0, 5, 20, 60, 120):
            if t+h < N: ghi(f'dot_{ten}_{m}_h{h}', doi([t], h)[0], '% so với giá gốc', f'thay đổi tới phiên {h}', d, 1)
        ghi(f'dot_{ten}_{m}_nua', nn, 'phiên', 'từ đỉnh tới khi mất nửa phần tăng', d, 1, gc='' if nn is not None else f'chưa mất nửa sau {con} phiên')
csv.DictWriter(f := open(B/'du-lieu/bang_su_kien.csv', 'w'), list(bang[0])).writeheader(); csv.DictWriter(f, list(bang[0])).writerows(bang); f.close()
vot = [r for r in bang if r['danh_sach'] != 'L0' and r['dinh20_pct'] >= 10]
for ten, ds in (('L1', [r for r in vot if r['danh_sach'] == 'L1']), ('L1L2', vot), ('khong_mat', [r for r in vot if r['nhom'] == 'khong_mat']), ('mat', [r for r in vot if r['nhom'] == 'mat'])):
    y = [251 if r['phien_mat_nua'] is None else r['phien_mat_nua'] for r in ds]
    ghi(f'nua_{ten}', np.median(y) if y else None, 'phiên', 'trung vị số phiên từ đỉnh tới khi mất nửa phần tăng, đợt có đỉnh từ 10%; 251 là chưa mất', KY, len(y), min(y) if y else None, max(y) if y else None, 'nhỏ nhất và lớn nhất')
sk = np.array([ix(d) for d in L1+L2+L0]); nn = []; t = GOC
while t < N-271:
    if np.abs(sk-t).min() > 40 and nua(t)[0] >= 10: u = nua(t)[1]; nn.append(251 if u is None else u); t += 25
    else: t += 1
q = np.percentile(nn, [25, 75]); ghi('nua_khong_su_kien', np.median(nn), 'phiên', 'như trên, các lần vọt từ 10% không gần sự kiện nào', KY, len(nn), *q, 'nửa giữa')
for ten, ds in (('L1', L1), ('L2', L2), ('mat', MAT), ('L0', L0)):   # làm thêm, xem phuong-phap-ghi-them.md
    f = lambda t: 100*(P[t-5]/P[t-60]-1); x = np.array([f(ix(d)) for d in ds if ix(d) >= 60]); tat = f(np.arange(60, N))
    sim = np.array([rng.choice(tat, len(x)).mean() for _ in range(10000)])-tat.mean(); v = x.mean()-tat.mean(); q = np.percentile(sim, [2.5, 97.5])
    ghi(f'truoc_{ten}', v, '% so với lúc thường', 'trung bình thay đổi từ 60 tới 5 phiên TRƯỚC đợt', KY, len(x), v-q[1], v-q[0], 'khoảng 95%, rút ngày ngẫu nhiên', f'làm thêm; thô={x.mean():.2f}; p={(1+(np.abs(sim)>=abs(v)).sum())/10001:.4f}')
do('L1_bo_cau', [d for d in L1 if d not in ('2008-08-12', '2014-09-01', '2020-01-07')], [20, 60])
f = lambda t: 100*(P[t-5]/P[t-60]-1); ghi('truoc_2003', f(ix('2003-03-21')), '% ', 'từ 60 tới 5 phiên trước 21/3/2003', '2003', 1, gc='làm thêm'); ghi('truoc_1991', f(ix('1991-01-18')), '%', 'từ 60 tới 5 phiên trước 18/1/1991', '1990-1991', 1, gc='làm thêm')
ghi('dem_dot', len(L1+L2), 'đợt', 'tổng L1 và L2', KY, 27); ghi('dem_vot10', len(vot), 'đợt', 'có đỉnh trong 20 phiên từ 10% trở lên', KY, 27)
ghi('dem_nua60', sum(r['phien_mat_nua'] is not None and r['phien_mat_nua'] <= 60 for r in vot), 'đợt', 'trong số vọt từ 10%, mất nửa phần tăng trong 60 phiên', KY, len(vot))
t2 = np.array([ix(d) for d in L2 if d != '2026-03-02']); x = doi(t2, 20); ghi('L2_bo2026_h20', x.mean()-nen, '% so với lúc thường', 'trung bình L2 bỏ 2026, h=20', KY, len(x))
# --- thêm sau lượt soát thứ nhất, xem phuong-phap-ghi-them.md mục 7 ---
for ten, ds, h, tk in (('L1', L1, 20, 2.110), ('mat', MAT, 20, 3.182), ('khong_mat', khong, 20, 2.086)):   # sai số tính theo chính các đợt (t của Student)
    x = doi([ix(d) for d in ds], h); v = x.mean()-tb(doi(np.arange(GOC, N-h), h)); e = tk*x.std(ddof=1)/len(x)**.5
    ghi(f'{ten}_t95_h{h}', v, '% so với lúc thường', 'trung bình các đợt, sai số tính theo độ rải của chính các đợt', KY, len(x), v-e, v+e, 'khoảng 95% t')
do('L1_them_afghanistan', L1+['2001-10-09'], [20]); do('L1_them_afghanistan_pakistan', L1+['2001-10-09', '2011-05-03'], [20])
w = P[ix('2026-01-01'):]; ghi('nam_2026', w.mean(), 'USD/thùng', 'bình quân giá giao ngay 1/1-22/12/2026', '2026', len(w))
fh = B/'du-lieu/CHI_TREN_MAY_TAM_finhay_bz.json'
if fh.exists():                      # giao ngay trừ giao sau (Finhay BZ), chỉ ngày có cả hai
    f = {r['date']: r['c'] for r in json.load(open(fh))['series']}
    for th in ('2026-10', '2026-11', '2026-12'):
        x = np.array([p-f[d] for d, p in zip(D, P) if d[:7] == th and d in f])
        ghi(f'chenh_{th}', x.mean(), 'USD/thùng', 'bình quân giá giao ngay EIA trừ giá Finhay BZ cùng ngày', th, len(x), x.min(), x.max(), 'nhỏ nhất, lớn nhất'); S[-1]['dung_ket_noi'] = True
M = {}                               # Q4: 2026
for d, p in zip(D, P):
    if d >= '2025-12': M.setdefault(d[:7], []).append(p)
for k, v in M.items(): ghi(f'thang_{k}', np.mean(v), 'USD/thùng', 'bình quân tháng', k, len(v), min(v), max(v), 'thấp nhất, cao nhất trong tháng')
i0 = ix('2026-02-28'); g = P[i0-20:i0].mean(); w = P[i0:]; ghi('g26', g, 'USD/thùng', 'bình quân 20 phiên trước 28/2/2026', '2026', 20)
ghi('g26_dinh', w.max(), 'USD/thùng', 'giá đóng cao nhất', D[i0+w.argmax()], len(w)); j = int(w.argmax())
ghi('g26_day_sau', w[j:].min(), 'USD/thùng', 'giá đóng thấp nhất sau đỉnh', D[i0+j+w[j:].argmin()], len(w)-j)
ghi('g26_dinh_pct', 100*(w.max()/g-1), '% trên giá gốc', 'đỉnh', '2026', 1); ghi('g26_day_pct', 100*(w[j:].min()/g-1), '% trên giá gốc', 'đáy sau đỉnh', '2026', 1)
ghi('g26_cuoi', P[-1], 'USD/thùng', 'giá đóng mới nhất', D[-1], 1); ghi('g26_cuoi_pct', 100*(P[-1]/g-1), '% trên giá gốc', 'giá mới nhất', D[-1], 1)
ghi('g26_phien_cao20', 100*(w >= 1.2*g).mean(), '% số phiên', 'phiên cao hơn giá gốc từ 20%', '2/3-22/12/2026', len(w))
for a, b, n in (('2026-06-10', '2026-09-01', 'he'), ('2026-09-01', '2026-12-23', 'thu')):
    s = slice(ix(a), ix(b)); ghi(f'g26_{n}_thap', P[s].min(), 'USD/thùng', 'giá đóng thấp nhất', D[s][P[s].argmin()], len(P[s])); ghi(f'g26_{n}_cao', P[s].max(), 'USD/thùng', 'giá đóng cao nhất', D[s][P[s].argmax()], len(P[s]))
json.dump(dict(phuong_phap_sha256=hashlib.sha256((B/'phuong-phap.md').read_bytes()).hexdigest(), so=S), open(B/'ket-qua.json', 'w'), ensure_ascii=False, indent=1)
for s in S:
    if not s['id'].startswith('dot_'): print(s['id'], s['gia_tri'], s['khong_chac']['thap'], s['khong_chac']['cao'], 'n', s['n'], s['ky'] if s['ky'] != KY else '', s.get('ghi_chu', ''))
