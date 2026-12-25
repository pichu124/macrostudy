"""Gom số cho thẻ 30, 31 từ tệp công khai đã tải. Không ước lượng ở đây."""
import json, re, unicodedata
from pathlib import Path
import numpy as np, pandas as pd
B = Path(__file__).resolve().parents[1]; K = B.parent; D = B/'du-lieu'; N = 'https://www.nso.gov.vn/wp-content/uploads/'
nz = lambda s: re.sub(r'\s+', ' ', unicodedata.normalize('NFC', str(s))).strip()
U = {2017: '2019/12/V{}-2017', 2018: '2019/11/V{}-2018', 2020: '2020/10/V0{}-2020-4', 2021: '2021/03/V0{}-2021-10', 2022: '2022/03/V0{}-2022-10', 2023: '2023/03/V0{}-2023-8', 2024: '2024/03/V0{}-2024-7', 2025: '2025/03/V0{}-2025-12', 2026: '2026/03/V0{}-2026-7'}
TEN = {1: {'thep': 'Sắt thép các loại', 'dien_tu': 'Máy vi tính', 'dien_thoai': 'Điện thoại các', 'xi_mang': 'Clanhke', 'det_may': 'Hàng dệt', 'giay': 'Giày dép', 'tong': 'Tổng'},
       2: {'thep': 'Sắt thép các loại', 'dien_tu': 'Máy vi tính', 'dien_thoai': 'Điện thoại các', 'phe_lieu': 'Phế liệu sắt', 'tong': 'Tổng'}}
out = []
for i in (1, 2):
    for y, u in U.items():
        p = B/f'tai/V0{i}-{y}.xls'; p = p if p.exists() and y < 2024 else K/f'xuatkhau/tai/V0{i}-{y}.xls'
        d = pd.read_excel(p, header=None); h = next(r for r in range(8) if sum(bool(re.search(r'(?i)^(sơ bộ )?tháng 0?\d+', nz(v))) for v in d.iloc[r]) >= 6)
        cot = {int(re.search(r'\d+', nz(d.iloc[h][c]))[0]): c for c in d.columns if re.search(r'(?i)^(sơ bộ )?tháng 0?\d+$', nz(d.iloc[h][c]))}
        lab = d[0].map(nz) if y != 2017 else d[1].map(nz)
        for k, t in TEN[i].items():
            r = [j for j in d.index if j > h and lab[j].lower().startswith(t.lower())]
            if not r: print('THIẾU', i, y, k); continue
            for m, c in cot.items():
                q, v = (pd.to_numeric(d.iloc[r[0]][x], errors='coerce') for x in (c, c+1))
                if pd.isna(v) or v == 0: continue
                out.append((['', 'xuat', 'nhap'][i], k, y, m, q if q and q > 0 else np.nan, v*(1000 if y == 2017 and v < 1e6 and k != 'x' else 1), 'Cục Thống kê', N+u.format(i)+'.xls'))
x = pd.DataFrame(out, columns='chieu hang nam thang tan nghin_usd nguon dia_chi'.split()); x.to_csv(D/'xuat_nhap_thang.csv', index=False)
print(x.groupby(['chieu', 'hang', 'nam']).nghin_usd.agg(['sum', 'count']).unstack().round(-3)['sum'].div(1e6).round(2).to_string()); print(x.groupby(['chieu', 'hang', 'nam']).nghin_usd.count().unstack().to_string())
print(x[x.hang.isin(['thep', 'xi_mang'])].groupby(['chieu', 'hang', 'nam']).tan.sum().unstack().div(1e3).round(0).to_string())
# biểu quý của Cục Thống kê
F = {f.stem: f for f in (B/'tai/b').glob('*.xlsx')}
URL = dict(l.split() for l in open(B/'tai/b/ds.txt')); URL['2026-09'] = N+'2026/10/02.-Bieu-thang-9.2026.xlsx'
SP = {'thep_thanh': 'Thép thanh', 'thep_tho': 'Sắt, thép thô', 'xi_mang': 'Xi măng', 'thep_can': 'Thép cán', 'dien_thoai': 'Điện thoại di động', 'giay_da': 'Giày, dép da'}
o = []
def quy(d, r0=9):
    """trả về {cột: (năm, quý, loại)} cho biểu theo quý"""
    c = {}
    dau = next(r for r in range(r0) if any(re.search(r'(?i)so với', nz(v)) for v in d.iloc[r])); yoy = min(j for j in d.columns if re.search(r'(?i)so với', nz(d.iloc[dau][j])))
    for j in d.columns[1:]:
        t = ' '.join(nz(d.iloc[r][j]) for r in range(r0) if pd.notna(d.iloc[r][j])); m = re.search(r'(?i)quý (IV|III|II|I)\b', t)
        if m: c[j] = ({'I': 1, 'II': 2, 'III': 3, 'IV': 4}[m[1].upper()], 'yoy' if j >= yoy else 'muc')
    return c
for k, f in sorted(F.items()):
    X = pd.ExcelFile(f); y = int(k[:4])
    for s in X.sheet_names:
        t = s.lower()
        if 'spcnq' in t: ten = SP
        elif 'nsnnq' in t or 'nsnn q' in t or t in ('24.vdt thực hiện quý', '22.vđt nsnn') and (k, t[:2]) in (('2023-12', '24'), ('2026-09', '22')): ten = {'von_ngan_sach': 'TỔNG SỐ'}
        elif 'gdp' in t and 'ss' in t: ten = {'xay_dung': 'Xây dựng'}
        else: continue
        d = X.parse(s, header=None); c = quy(d); lab = d.apply(lambda r: next((nz(v) for v in r[:4] if pd.notna(v) and nz(v)), ''), axis=1)
        for n, p in ten.items():
            r = [j for j in d.index if lab[j].startswith(p)]
            if not r: print('thiếu', k, s, n); continue
            for j, (q, l) in c.items(): o.append((n, f'{y}Q{q}', l, pd.to_numeric(d.iloc[r[0]][j], errors='coerce'), k, URL[k]))
q = pd.DataFrame(o, columns='chuoi ky loai gia_tri tep dia_chi'.split()); q.to_csv(D/'bieu_quy_tho.csv', index=False)
print(q.pivot_table(index='ky', columns=['chuoi', 'loai'], values='gia_tri', aggfunc='last').round(1).to_string())

# số lẻ chép từ lời văn báo cáo (biểu không có)
L = [('xay_dung', '2026Q1', 'yoy', 108.36, 'báo cáo quý I/2026', N+'2026/04/1.Loi-van-3.2026-3.docx'), ('xay_dung', '2025Q1', 'yoy', 107.99, 'báo cáo quý I/2025', N+'2025/04/01-Loi-van-quy-I-2025-final-2.docx'), ('von_ngan_sach', '2025Q1', 'yoy', 119.8, 'báo cáo quý I/2025', N+'2025/04/01-Loi-van-quy-I-2025-final-2.docx')]
q = pd.concat([q[~((q.ky == '2026Q1') & (q.chuoi == 'xay_dung'))], pd.DataFrame(L, columns=q.columns)]); q = q.dropna(subset='gia_tri').drop_duplicates(['chuoi', 'ky', 'loai'], keep='last'); q['nguon'] = 'Cục Thống kê'; q.to_csv(D/'bieu_quy.csv', index=False); (D/'bieu_quy_tho.csv').unlink()
# chỉ số giá so cùng quý năm trước
o = []
for k, f in sorted(F.items()):
    X = pd.ExcelFile(f)
    for s in X.sheet_names:
        t = s.lower(); w = {'gia nvl': ('gia_vat_lieu_xay_dung', 'xây dựng chuyên'), 'gia xk': ('gia_xuat_thep', 'Sắt thép'), 'gia nk': ('gia_nhap_thep', 'Sắt thép')}
        for a, (n, p) in w.items():
            if a not in t: continue
            d = X.parse(s, header=None); r = [j for j in d.index if any(p in nz(v) for v in d.iloc[j] if isinstance(v, str)) and pd.to_numeric(d.iloc[j], errors='coerce').notna().sum() >= 2]
            if r: v = pd.to_numeric(d.iloc[r[0]], errors='coerce').dropna(); o.append((n, f"{k[:4]}Q{int(k[5:])//3}", v.iloc[0], v.iloc[1], URL[k]))
g = pd.DataFrame(o, columns='chuoi ky so_cung_quy so_quy_truoc dia_chi'.split()); g['nguon'] = 'Cục Thống kê'; g.to_csv(D/'chi_so_gia_quy.csv', index=False); print(g.drop(columns='dia_chi').to_string())
# xuất khẩu quý 3, 4/2019 theo biểu 2019 để tính nhịp tăng
d = pd.ExcelFile(F['2019-12']).parse('XK Quy', header=None); lab = d.apply(lambda r: next((nz(v) for v in r if isinstance(v, str) and nz(v)), ''), axis=1); o = []
for n, p in {'thep': 'Sắt thép', 'dien_tu': 'Điện tử, máy tính', 'dien_thoai': 'Điện thoại', 'det_may': 'Dệt', 'giay': 'Giày dép'}.items():
    r = [j for j in d.index if lab[j].startswith(p)] or [j for j in d.index if 'may' in lab[j].lower() and 'ệt' in lab[j]]; v = pd.to_numeric(d.iloc[r[0]], errors='coerce').dropna().tolist(); print(n, lab[r[0]], v)
    o += ([(n, '2019Q3', v[0], v[1], v[5]), (n, '2019Q4', v[2], v[3], v[7])] if len(v) == 8 else [(n, '2019Q3', None, v[0], v[2]), (n, '2019Q4', None, v[1], v[3])])
z = pd.DataFrame(o, columns='hang ky nghin_tan trieu_usd yoy'.split()); z['dia_chi'] = URL['2019-12']; z['nguon'] = 'Cục Thống kê'; z.to_csv(D/'xuat_quy_2019.csv', index=False)
# thế giới
o = []
for f in ('ITS_MTV_MX', 'ITS_MTV_QX', 'wto'):
    for s in json.load(open(B/f'tai/{f}.json'))['series']['docs']: o += [(s['series_code'], p, v, 'triệu USD', 'WTO qua DBnomics', 'https://api.db.nomics.world/v22/series/WTO/'+('ITS_MTV_AX' if f == 'wto' else f)) for p, v in zip(s['period'], s['value']) if v not in ('NA', None)]
for f, c in (('imf_ore', 'PIORECR'), ('imf_coal', 'PCOALAU')):
    s = json.load(open(B/f'tai/{f}.json'))['series']['docs'][0]; o += [(c, p, v, 'USD/tấn', 'IMF giá hàng hóa qua DBnomics', 'https://api.db.nomics.world/v22/series/IMF/PCPS') for p, v in zip(s['period'], s['value']) if v not in ('NA', None) and p >= '2005']
pd.DataFrame(o, columns='chuoi ky gia_tri don_vi nguon dia_chi'.split()).to_csv(D/'the_gioi.csv', index=False)
