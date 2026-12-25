"""Gom số thô trong tai/ thành du-lieu/*.csv. Không ước lượng gì ở đây."""
import csv, json, re
from pathlib import Path
import pandas as pd
B = Path(__file__).resolve().parent.parent; T = B/'tai'; V = B/'van-ban'; O = B/'du-lieu'
H10 = 'https://www.federalreserve.gov/datadownload/Output.aspx?rel=H10&filetype=zip'
H15 = 'https://www.federalreserve.gov/datadownload/Output.aspx?rel=H15&filetype=zip'
def chuoi(xml, ten):
    b = xml[xml.index(f'SERIES_NAME="{ten}"'):]; b = b[:b.index('</kf:Series>')]
    return {d: float(v) for s, v, d in re.findall(r'OBS_STATUS="(\w+)" OBS_VALUE="([-\d.]+)" TIME_PERIOD="([\d-]+)"', b) if s == 'A' and float(v) != -9999}
h10 = (T/'z10/H10_data.xml').read_text(); h15 = (T/'z15/H15_data.xml').read_text()
def db(f): return json.load(open(T/f))['series']['docs']
e = db('db_ecb.json')[0]; ecb = {p: v for p, v in zip(e['period'], e['value']) if isinstance(v, (int, float))}
N = 'https://api.db.nomics.world/v22/series/'
ngay = pd.DataFrame({'usd_rong': chuoi(h10, 'JRXWTFB_N.B'), 'usd_nuoc_giau': chuoi(h10, 'JRXWTFN_N.B'), 'my_2y': chuoi(h15, 'RIFLGFCY02_N.B'), 'my_10y': chuoi(h15, 'RIFLGFCY10_N.B'), 'my_10y_thuc': chuoi(h15, 'RIFLGFCY10_XII_N.B'), 'euro_2y': ecb}).sort_index()
ngay = ngay[ngay.index >= '2005-12-01']; ngay.index.name = 'ngay'
ngay['nguon'] = 'Fed H.10; Fed H.15; ECB qua DBnomics'; ngay['dia_chi'] = f'{H10} ; {H15} ; {N}ECB/YC/B.U2.EUR.4F.G_N_A.SV_C_YM.SR_2Y'
ngay.to_csv(O/'ngay.csv')
h = pd.read_csv(T/'zf/data_only_package/HISTDATA.TXT'); h.columns = [c.upper() for c in h.columns]
q = h[['OBS', 'RFF', 'PICX4', 'PIC4', 'LUR', 'LURNAT']].rename(columns={'OBS': 'quy', 'RFF': 'ls_fed', 'PICX4': 'pce_loi_4q', 'PIC4': 'pce_4q', 'LUR': 'that_nghiep', 'LURNAT': 'that_nghiep_binh_thuong'})
q = q[(q.quy.str.upper() >= '1986Q1')].dropna(); q['nguon'] = 'Fed, FRB/US HISTDATA 10/2026'; q['dia_chi'] = 'https://www.federalreserve.gov/econres/files/data_only_package.zip'
q.to_csv(O/'quy_my.csv', index=False)
# lãi suất 3 tháng
ro = {'EA20': '*Euro Area', 'CAN': '*Canada', 'MEX': 'Mexico', 'CHN': 'China', 'JPN': '*Japan', 'KOR': 'Korea', 'GBR': '*United Kingdom', 'CHE': '*Switzerland', 'AUS': '*Australia', 'SWE': '*Sweden'}
d = {s['series_code'][:s['series_code'].index('.')]: {p: v for p, v in zip(s['period'], s['value']) if isinstance(v, (int, float))} for s in db('fin.json')}
m = pd.DataFrame({k: d[k] for k in ['USA', *ro]}).sort_index(); m = m[m.index >= '2005-12']; m.index.name = 'thang'
m['nguon'] = 'OECD qua DBnomics, IR3TIB'; m['dia_chi'] = N+'OECD/DSD_STES@DF_FINMARK'; m.to_csv(O/'ls_3_thang.csv')
w = (V/'wt.txt').read_text().split('\n'); i0 = w.index('Country or Region'); nam = w[i0+1:i0+22]; k = nam.index('2016')
with open(O/'ty_trong_usd_2016.csv', 'w') as f:
    c = csv.writer(f); c.writerow(['ma', 'nuoc', 'ty_trong_2016', 'ty_trong_2026', 'nguon', 'dia_chi'])
    for a, t in [*ro.items(), ('VNM', 'Vietnam')]:
        i = w.index(t, i0); c.writerow([a, t.strip('*'), w[i+1+k], w[i+1], 'Fed H.10', 'https://www.federalreserve.gov/releases/h10/weights/default.htm'])
# PCE lõi theo tháng
s = [x for x in db('db_pce.json') if x['series_code'] == 'DPCCRG-M'][0]
s2 = [x for x in db('db_pce.json') if x['series_code'].startswith('DPCERG')][0]
p = pd.DataFrame({'pce_loi': dict(zip(s['period'], s['value'])), 'pce': dict(zip(s2['period'], s2['value']))}); p = p[p.index >= '1985-01']; p.index.name = 'thang'
p['nguon'] = 'BEA bảng 2.8.4 qua DBnomics'; p['dia_chi'] = N+'BEA/NIPA-T20804'; p.to_csv(O/'pce_thang.csv')
# ngày họp
TH = {x: i+1 for i, x in enumerate('jan feb mar apr may jun jul aug sep oct nov dec'.split())}; hop = []
def them(y, th, ng):
    a = re.split(r'[-/]', th.lower()); n = ng.strip('*').split('-'); mm = TH[a[-1].strip()[:3]]
    if '-' in ng and 'August' in th: pass
    hop.append(f'{y}-{mm:02d}-{int(n[-1]):02d}')
for f in sorted(V.glob('hist20*.txt')):
    y = f.stem[4:]
    for x in f.read_text().split('\n'):
        g = re.fullmatch(r'([A-Za-z/]+) (\d+(?:-\d+)?)(?:-([A-Z][a-z]+) (\d+))? Meeting - \d{4}', x.strip())
        g2 = re.fullmatch(r'([A-Z][a-z]+) (\d+)-([A-Z][a-z]+) (\d+) Meeting - \d{4}', x.strip())
        if g2: them(y, g2[3], g2[4])
        elif g: them(y, g[1], g[2])
c = (V/'cal.txt').read_text().split('\n'); y = None
for i, x in enumerate(c):
    g = re.fullmatch(r'(\d{4}) FOMC Meetings', x.strip())
    if g: y = int(g[1]); continue
    if y and 2021 <= y <= 2026 and re.fullmatch(r'\d+(-\d+)?\*?', x.strip()): them(y, c[i-1], x.strip())
hop = sorted(set(hop))
with open(O/'ngay_hop_fed.csv', 'w') as f:
    r = csv.writer(f); r.writerow(['ngay', 'nguon', 'dia_chi'])
    for x in hop: r.writerow([x, 'Fed', 'https://www.federalreserve.gov/monetarypolicy/' + ('fomccalendars.htm' if x >= '2021' else f'fomchistorical{x[:4]}.htm')])
import collections
print(len(hop), collections.Counter(x[:4] for x in hop)); print([x for x in hop if x[:4] in ('2008','2012','2020','2026','2013')])
for f in sorted(O.glob('*.csv')): t = pd.read_csv(f); print(f.name, t.shape, t.iloc[0, 0], t.iloc[-1, 0])
print(pd.read_csv(O/'ls_3_thang.csv').tail(6).iloc[:, :12].to_string()); print(pd.read_csv(O/'ty_trong_usd_2016.csv').iloc[:, :4])
