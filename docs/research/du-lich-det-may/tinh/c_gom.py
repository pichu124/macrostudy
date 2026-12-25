"""Gom số công khai thành csv nhỏ: GDP, giá, tỷ giá (Ngân hàng Thế giới); tiêu dùng Mỹ (BEA), bán lẻ EU (Eurostat); nhập vải theo nước (Hải quan)"""
import json,csv,xlrd
from pathlib import Path
B=Path(__file__).resolve().parent.parent; T=B/'tai'
MA=dict(Belgian='BEL',Cambodian='KHM',Canadian='CAN',Chinese='CHN',Danish='DNK',German='DEU',Dutch='NLD',Korean='KOR',American='USA',Indonesian='IDN',Italian='ITA',Laotian='LAO',Russian='RUS',Malaysian='MYS',Norwegian='NOR',Japanese='JPN',Australian='AUS',French='FRA',Philippine='PHL',Spanish='ESP',Thai='THA',Swedish='SWE',Swiss='CHE',British='GBR',Singaporean='SGP')
MA['New Zealander']='NZL'
ma=set(MA.values())|{'VNM'}
with open(B/'du-lieu/wb.csv','w') as f:
    w=csv.writer(f); w.writerow('chi_so nuoc nam gia_tri nguon dia_chi'.split())
    for t,i in (('wb_gdp','NY.GDP.MKTP.KD.ZG'),('wb_cpi','FP.CPI.TOTL'),('wb_fx','PA.NUS.FCRF')):
        for x in json.load(open(T/f'{t}.json'))[1]:
            if x['countryiso3code'] in ma and x['value'] is not None: w.writerow([t[3:],x['countryiso3code'],x['date'],x['value'],'Ngân hàng Thế giới',f'https://api.worldbank.org/v2/country/all/indicator/{i}'])
with open(B/'du-lieu/suc_mua.csv','w') as f:
    w=csv.writer(f); w.writerow('chuoi ky gia_tri nguon dia_chi'.split())
    for t,s in (('us_DCLORX','BEA/NIPA-T20806/DCLORX-M'),('us_DHLCRX','BEA/NIPA-T20806/DHLCRX-M'),('us_DPCERX','BEA/NIPA-T20806/DPCERX-M'),('eu_tong21','Eurostat/STS_TRTU_M/M.VOL_SLS.G47.SCA.I21.EU27_2020'),('eu_quanao15','Eurostat/STS_TRTU_M/M.VOL_SLS.G47_NF_CLTH.SCA.I15.EU27_2020')):
        x=json.load(open(T/f'{t}.json'))['series']['docs'][0]
        for p,v in zip(x['period'],x['value']):
            if p>='2017' and v not in (None,'NA'): w.writerow([t,p,v,s.split('/')[0]+' qua DBnomics','https://api.db.nomics.world/v22/series/'+s])
with open(B/'du-lieu/nhap_nguyen_lieu.csv','w') as f:
    w=csv.writer(f); w.writerow('nam nuoc mat_hang nghin_usd nguon'.split())
    for y in (2018,2020,2021,2022,2023,2024,2025,2026):
        n=''
        s=xlrd.open_workbook(B.parent/f'xuatkhau/tai/V05-{y}.xls').sheet_by_index(0)
        for i in range(3,s.nrows):
            r=s.row_values(i)
            if str(r[0]).strip(): n=str(r[0]).strip()
            h=str(r[1]).strip().lower()
            if h=='vải các loại' or h.startswith('nguyên phụ liệu dệt') or h.startswith('xơ, sợi'): w.writerow([y,n,h,r[-1],f'Cục Thống kê, V05-{y} (năm; 2026 là 9 tháng)'])
        s=xlrd.open_workbook(B.parent/f'xuatkhau/tai/V07-{y}.xls').sheet_by_index(0) if (B.parent/f'xuatkhau/tai/V07-{y}.xls').exists() else None
        if s:
            for i in range(s.nrows):
                r=s.row_values(i); h=' '.join(str(z) for z in r[:2]).strip().lower()
                if h.startswith('vải') or h.startswith('nguyên phụ liệu dệt') or h.startswith('xơ, sợi'): w.writerow([y,'TỔNG',h,r[-1],f'V07-{y}'])
