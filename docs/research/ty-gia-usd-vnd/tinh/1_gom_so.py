"""Gom số thành du-lieu/thang.csv. Không ước lượng gì ở đây."""
import json, re
from pathlib import Path
import pandas as pd, numpy as np
B = Path(__file__).resolve().parent.parent; K = B.parent; O = B/'du-lieu'; M = K.parent/'the-mau/du-lieu'
xml = (K/'fed/tai/z10/H10_data.xml').read_text()
def chuoi(ten):
    b = xml[xml.index(f'SERIES_NAME="{ten}"'):]; b = b[:b.index('</kf:Series>')]
    return pd.Series({d: float(v) for s, v, d in re.findall(r'OBS_STATUS="(\w+)" OBS_VALUE="([-\d.]+)" TIME_PERIOD="([\d-]+)"', b) if s == 'A' and float(v) != -9999})
def thang(s): return s.groupby(s.index.str[:7]).mean()
d = {'usd_rong': thang(chuoi('JRXWTFB_N.B')), 'usd_nuoc_giau': thang(chuoi('JRXWTFN_N.B'))}
for a, t in {'thb': 'TH', 'myr': 'MA', 'sgd': 'SI', 'krw': 'KO', 'twd': 'TA', 'inr': 'IN', 'cny': 'CH', 'hkd': 'HK'}.items(): d[a] = thang(chuoi(f'RXI_N.B.{t}'))
v = pd.read_csv(M/'usd_vnd_thang.csv', index_col='ky')
d['vnd'] = v.wb_binh_quan.combine_first(v.uoc_noi_bang_nso); d['vnd_nso_mom'] = v.nso_chi_so_usd_mom_pct
i = json.load(open(B/'tai/ifs.json'))['series']['docs']
for s in i:
    k = {'M.VN.RAFA_USD': 'du_tru_trieu_usd', 'M.VN.TMG_CIF_USD': 'nhap_khau_trieu_usd', 'M.VN.ENDA_XDC_USD_RATE': 'vnd_imf'}.get(s['series_code'])
    if k: d[k] = pd.Series({p: float(x) for p, x in zip(s['period'], s['value']) if x not in ('NA', None)})
l = pd.read_csv(K/'fed/du-lieu/ls_3_thang.csv', index_col='thang'); d['ls_my_3m'] = l.USA
f = pd.read_csv(K/'laisuat/du-lieu/ifs-thang.csv'); f = f[f.chuoi == 'gui']; d['ls_gui_vn'] = pd.Series(f.gia_tri.values, f.thang)
t = pd.DataFrame(d).sort_index(); t = t[(t.index >= '2005-01') & (t.index <= '2026-12')]; t.index.name = 'ky'
t['nguon'] = 'Fed H.10 (usd_*, các đồng tiền; bình quân ngày); Ngân hàng Thế giới GEM DPANUSLCU, 9-11/2026 nối bằng chỉ số giá USD của Cục Thống kê (vnd); Cục Thống kê (vnd_nso_mom); IMF IFS qua DBnomics (du_tru, nhap_khau, vnd_imf, ls_gui_vn); OECD qua DBnomics (ls_my_3m)'
t['dia_chi'] = 'https://www.federalreserve.gov/datadownload/Output.aspx?rel=H10&filetype=zip ; https://api.worldbank.org/v2/country/VNM/indicator/DPANUSLCU?source=15 ; https://www.nso.gov.vn ; https://api.db.nomics.world/v22/series/IMF/IFS ; https://api.db.nomics.world/v22/series/OECD/DSD_STES@DF_FINMARK'
t.to_csv(O/'thang.csv'); x = t.drop(columns=['nguon', 'dia_chi'])
for c in x: s = x[c].dropna(); print(c, s.index[0], s.index[-1], len(s), 'thiếu giữa', len([1 for q in x.index if s.index[0] <= q <= s.index[-1]])-len(s))
print(x.tail(14).round(2).to_string()); print(x[['vnd']].loc[[f'{y}-12' for y in range(2005, 2026)]].T.to_string())
