"""Gom số thô trong tai/ thành du-lieu/*.csv. Không ước lượng gì ở đây."""
import json, re, shutil
from pathlib import Path
import pandas as pd
B = Path(__file__).resolve().parent.parent; T = B/'tai'; O = B/'du-lieu'; F = B.parent/'fed/tai'
U = 'https://www.federalreserve.gov/datadownload/Output.aspx?rel=%s&filetype=zip'; G = 'https://raw.githubusercontent.com/datasets/'
def chuoi(p, ten):
    s = p.read_text(); b = s[s.index(f'SERIES_NAME="{ten}"'):]; b = b[:b.index('</kf:Series>')]
    s = pd.Series({d: float(v) for a, v, d in re.findall(r'OBS_STATUS="(\w+)" OBS_VALUE="([-\d.]+)" TIME_PERIOD="([\d-]+)"', b) if a == 'A' and float(v) != -9999})
    s.index = pd.to_datetime(s.index); return s
r = chuoi(F/'z15/H15_data.xml', 'RIFLGFCY10_XII_N.B'); d = chuoi(F/'z10/H10_data.xml', 'JRXWTFB_N.B')
g = pd.read_csv(T/'monthly.csv'); g.columns = ['thang', 'vang']; g = g.set_index('thang').vang
M = pd.DataFrame({'vang': g, 'r10_thuc': r.groupby(r.index.strftime('%Y-%m')).mean(), 'usd_rong': d.groupby(d.index.strftime('%Y-%m')).mean()}).loc['1990-01':'2026-11']
sp = pd.read_csv(T/'sp.csv'); sp['thang'] = sp.Date.str[:7]; M['sp500'] = sp.set_index('thang').SP500
M.index.name = 'thang'; M = M.round(5)
M['nguon'] = 'World Bank Pink Sheet qua datasets/gold-prices; Fed H.15 RIFLGFCY10_XII_N.B; Fed H.10 JRXWTFB_N.B; Shiller qua datasets/s-and-p-500'
M['dia_chi'] = ' ; '.join([G+'gold-prices/main/data/monthly.csv', U % 'H15', U % 'H10', G+'s-and-p-500/main/data/data.csv']); M.to_csv(O/'thang.csv')
v = pd.read_csv(T/'vix.csv')[['DATE', 'CLOSE']]; v.columns = ['ngay', 'vix']; v['nguon'] = 'CBOE qua datasets/finance-vix'; v['dia_chi'] = G+'finance-vix/main/data/vix-daily.csv'; v.to_csv(O/'vix_ngay.csv', index=False)
s = {x['series_code']: pd.Series(x['value'], x['period']) for x in json.load(open(T/'ifs_w.json'))['series']['docs']}
Q = pd.DataFrame({'phat_trien': s['Q.XR29.RAFAGOLDV_OZT'], 'dang_phat_trien': s['Q.XR43.RAFAGOLDV_OZT'], 'trung_quoc': s['Q.CN.RAFAGOLDV_OZT'], 'ba_lan': s['Q.PL.RAFAGOLDV_OZT']}).apply(pd.to_numeric, errors='coerce').loc['1999-Q4':]
Q.index.name = 'quy'; Q['don_vi'] = 'triệu ounce'; Q['nguon'] = 'IMF IFS qua DBnomics'; Q['dia_chi'] = 'https://api.db.nomics.world/v22/series/IMF/IFS (RAFAGOLDV_OZT)'; Q.to_csv(O/'kho_vang_quy.csv')
print(M.iloc[:, :4].tail(24).to_string()); print(M.iloc[:, :4].isna().sum()); q = Q.iloc[:, :4]; t = (q.phat_trien+q.dang_phat_trien).diff()*31.1035; print(t.loc['2009-Q1':].round(0).to_string())
