"""Tải số công khai về du-lieu/*.csv."""
import csv, json, subprocess, sys
from pathlib import Path
B = Path(__file__).resolve().parent.parent; D = B/'du-lieu'
def tai(u):
    r = subprocess.run(['curl', '-sS', '-m', '50', u], capture_output=True, text=True); return json.loads(r.stdout)
def ghi(ten, dau, dong):
    with open(D/ten, 'w', newline='') as f: w = csv.writer(f); w.writerow(dau); w.writerows(dong)
# 1. Destatis
L = []
for ds in ('61311BM004', '61311BM001', '61311BV001'):
    u = f'https://api.db.nomics.world/v22/series/DESTATIS/{ds}?observations=1&limit=100'
    for s in tai(u)['series']['docs']:
        for k, v in zip(s['period'], s['value']):
            if v not in ('NA', None): L.append([ds, s['series_code'], s['series_name'], k, v, 'Destatis qua DBnomics', u])
ghi('cuoc_duc.csv', ['bo', 'chuoi', 'ten', 'ky', 'gia_tri', 'nguon', 'dia_chi'], L); print('cuoc', len(L))
# 2. tiêu dùng hàng hóa thật Mỹ
u = 'https://api.db.nomics.world/v22/series/BEA/NIPA-T20303/DGDSRA-Q?observations=1'
s = tai(u)['series']['docs'][0]
ghi('hang_hoa_my.csv', ['ky', 'gia_tri', 'nguon', 'dia_chi'], [[k, v, 'BEA qua DBnomics', u] for k, v in zip(s['period'], s['value']) if k >= '2005']); print('bea', s['period'][-1])
# 3. World Bank
L = []
for c in 'VNM THA MYS IDN PHL IND BGD KHM'.split():
    for ma in ('BX.KLT.DINV.CD.WD', 'BX.KLT.DINV.WD.GD.ZS', 'NY.GDP.MKTP.CD'):
        u = f'https://api.worldbank.org/v2/country/{c}/indicator/{ma}?format=json&per_page=100'
        for x in tai(u)[1]:
            if x['value'] is not None and int(x['date']) >= 2005: L.append([c, ma, x['date'], x['value'], 'World Bank', u])
ghi('fdi_wb.csv', ['nuoc', 'chi_so', 'nam', 'gia_tri', 'nguon', 'dia_chi'], L); print('wb', len(L))
# 4. OECD CIF-FOB
hs = {'0304': 'phi lê cá', '0306': 'tôm', '4011': 'lốp', '4202': 'túi, va li', '6109': 'áo thun', '6110': 'áo len, nỉ', '6203': 'quần nam', '6204': 'quần áo nữ', '6403': 'giày da', '6404': 'giày vải', '8471': 'máy tính', '8517': 'điện thoại', '9401': 'ghế', '9403': 'đồ nội thất', '0901': 'cà phê', '1006': 'gạo'}
L = []
for r in ('USA', 'DEU', 'JPN'):
    for h, t in hs.items():
        u = f'https://api.db.nomics.world/v22/series/OECD/DSD_ITIC@DF_ITIC/{r}.VNM.C_F.C.HS17_{h}.A.PT_IM_CIF?observations=1'
        d = tai(u)['series']['docs']
        for s in d:
            for k, v in zip(s['period'], s['value']):
                if v not in ('NA', None): L.append([r, h, t, k, v, 'OECD ITIC qua DBnomics', u])
ghi('cif_fob_oecd.csv', ['nuoc_mua', 'hs4', 'ten', 'nam', 'gia_tri', 'nguon', 'dia_chi'], L); print('oecd', len(L))
