"""Gom số cho thẻ 24, 25 từ nguồn công khai đã tải. Không ước lượng gì ở đây."""
import json, re, unicodedata
from pathlib import Path
import pandas as pd
B = Path(__file__).resolve().parents[1]; K = B.parent; D = B/'du-lieu'
# 1. tỷ giá tháng
t = pd.read_csv(K/'tygia/du-lieu/thang.csv')[['ky', 'usd_rong', 'usd_nuoc_giau', 'cny', 'thb', 'myr', 'sgd', 'krw', 'twd', 'inr', 'vnd']].set_index('ky')
# 2. lãi suất OECD
for s in json.load(open(B/'tai/oecd_cn.json'))['series']['docs']:
    c = s['series_code'].split('.')
    if c[2] in ('IR3TIB', 'IRLT'): t[f"{'cn' if c[0]=='CHN' else 'my'}_{'3m' if c[2]=='IR3TIB' else '10y'}"] = pd.Series({p: float(v) for p, v in zip(s['period'], s['value']) if v not in ('NA', None)})
t['nguon'] = 'Fed H.10; USD/VND: nhóm ty-gia-usd-vnd (Ngân hàng Thế giới, Cục Thống kê); lãi suất: OECD qua DBnomics'
t['dia_chi'] = 'https://www.federalreserve.gov/releases/h10/ ; https://api.db.nomics.world/v22/series/OECD/DSD_STES@DF_FINMARK'
t.to_csv(D/'ty_gia_thang.csv')
# 3. tỷ giá ngày
xml = (K/'fed/tai/z10/H10_data.xml').read_text()
def chuoi(ten):
    b = xml[xml.index(f'SERIES_NAME="{ten}"'):]; b = b[:b.index('</kf:Series>')]
    return pd.Series({d: float(v) for s, v, d in re.findall(r'OBS_STATUS="(\w+)" OBS_VALUE="([-\d.]+)" TIME_PERIOD="([\d-]+)"', b) if s == 'A' and float(v) != -9999})
n = pd.DataFrame({k: chuoi(f'RXI_N.B.{v}') for k, v in dict(cny='CH', thb='TH', myr='MA', sgd='SI', krw='KO', twd='TA', inr='IN').items()}); n['usd_nuoc_giau'] = chuoi('JRXWTFN_N.B')
n = n[n.index >= '2015-01-01']; n.index.name = 'ngay'; n['nguon'] = 'Fed H.10'; n['dia_chi'] = 'https://www.federalreserve.gov/releases/h10/'; n.to_csv(D/'ty_gia_ngay.csv')
# 4. nhập theo nước, mặt hàng, có cả lượng
nz = lambda s: re.sub(r'\s+', ' ', unicodedata.normalize('NFC', str(s))).strip()
def bang(i, y):
    d = pd.read_excel(K/f'xuatkhau/tai/V0{i}-{y}.xls', header=None); out = []
    la = lambda v: re.match(r'^(Sơ bộ )?tháng 0?\d+$', nz(v).replace('Tháng', 'tháng'))
    h = next(r for r in range(8) if sum(bool(la(v)) for v in d.iloc[r]) >= 4)
    cot = {int(re.search(r'\d+', nz(d.iloc[h][c]))[0]): c for c in d.columns if la(d.iloc[h][c])}
    nuoc = None; gap = set()
    for r in range(h+1, len(d)):
        a = nz(d.iloc[r, 0]) if pd.notna(d.iloc[r, 0]) else ''; b = nz(d.iloc[r, 1]) if pd.notna(d.iloc[r, 1]) else ''
        if a and not re.search(r'\d{2}', a): nuoc = a; b = 'TONG'; gap = set()
        if not b or b.startswith('Trong') or b.startswith('Khối'): continue
        if b in gap: b += ' (dòng 2)'
        gap.add(b)
        for m, c in cot.items(): out.append((y, m, nuoc, b, pd.to_numeric(d.iloc[r][c], errors='coerce'), pd.to_numeric(d.iloc[r][c+1], errors='coerce')))
    return pd.DataFrame(out, columns='nam thang nuoc mat_hang luong nghin_usd'.split())
x = pd.concat([bang(5, y) for y in (2018, 2020, 2021, 2022, 2023, 2024, 2025, 2026)])
print(x[x.mat_hang.str.contains('dòng 2')].groupby(['nam', 'nuoc', 'mat_hang']).nghin_usd.sum())
# Lỗi nhãn của biểu V05 năm 2026: dòng ghi "Điện thoại" thật ra là bánh kẹo, dòng "Bánh kẹo" thứ hai là điện thoại (khớp mức tháng 1/2025: 13,3 và 756 triệu USD)
m26 = x.nam == 2026; g = x.mat_hang.copy()
co = x[m26 & x.mat_hang.eq('Bánh kẹo và các sản phẩm từ ngũ cốc (dòng 2)')].nuoc.unique()
s = m26 & x.nuoc.isin(co)
x.loc[s & g.eq('Bánh kẹo và các sản phẩm từ ngũ cốc'), 'mat_hang'] = 'Bông các loại'
x.loc[s & g.eq('Điện thoại các loại và linh kiện'), 'mat_hang'] = 'Bánh kẹo và các sản phẩm từ ngũ cốc'
x.loc[s & g.eq('Bánh kẹo và các sản phẩm từ ngũ cốc (dòng 2)'), 'mat_hang'] = 'Điện thoại các loại và linh kiện'
U = {2018: 'https://www.nso.gov.vn/wp-content/uploads/2019/11/V5-2018.xls', 2020: 'https://www.nso.gov.vn/wp-content/uploads/2020/10/V05-2020-3.xls', 2021: 'https://www.nso.gov.vn/wp-content/uploads/2021/03/V05-2021-10.xls', 2022: 'https://www.nso.gov.vn/wp-content/uploads/2022/03/V05-2022-10.xls', 2023: 'https://www.nso.gov.vn/wp-content/uploads/2023/03/V05-2023-8.xls', 2024: 'https://www.nso.gov.vn/wp-content/uploads/2024/03/V05-2024-6.xls', 2025: 'https://www.nso.gov.vn/wp-content/uploads/2025/03/V05-2025-12.xls', 2026: 'https://www.nso.gov.vn/wp-content/uploads/2026/03/V05-2026-7.xls'}
x['nguon'] = 'Cục Thống kê, biểu V05'; x['dia_chi'] = x.nam.map(U); x.to_csv(D/'nhap_nuoc_mat_hang.csv', index=False)
print(co); print(x[(x.nam >= 2025) & (x.nuoc == 'CHND Trung Hoa') & (x.thang <= 9) & x.mat_hang.str.contains('thoại|kẹo|Bông')].pivot_table(index='mat_hang', columns='nam', values='nghin_usd', aggfunc='sum'))
# 5. chuỗi dài IMF
o = {}
for s in json.load(open(B/'tai/dot_vn.json'))['series']['docs']: o[s['series_code'][2:]] = pd.Series({p: float(v) for p, v in zip(s['period'], s['value']) if v not in ('NA', None)})
for s in json.load(open(B/'tai/ifs_cn.json'))['series']['docs']:
    if s['series_code'] in ('M.CN.PXP_IX', 'M.CN.PPPI_IX'): o[s['series_code'][2:]] = pd.Series({p: float(v) for p, v in zip(s['period'], s['value']) if v not in ('NA', None)})
l = pd.DataFrame(o); l = l[l.index >= '2008-01']; l.index.name = 'ky'; l['nguon'] = 'IMF DOT và IFS qua DBnomics, triệu USD'; l['dia_chi'] = 'https://api.db.nomics.world/v22/series/IMF/DOT ; https://api.db.nomics.world/v22/series/IMF/IFS'; l.to_csv(D/'imf_dai.csv')
print(l[['VN.TMG_CIF_USD.CN', 'VN.TXG_FOB_USD.W00', 'CN.PXP_IX']].dropna(how='all').iloc[[0, -12, -1]])
T = x[x.mat_hang == 'TONG'].pivot_table(index=['nam', 'thang'], columns='nuoc', values='nghin_usd')/1e6
print(T.groupby('nam').sum().round(1)); print('so IMF với Cục Thống kê 2024-05:', l.loc['2024-05', 'VN.TMG_CIF_USD.CN'], T.loc[(2024, 5), 'CHND Trung Hoa'])
