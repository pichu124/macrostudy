"""Đọc tai/*.json (IMF/IFS qua DBnomics, Ngân hàng Thế giới) ra du-lieu/*.csv."""
import json,csv
from pathlib import Path
G=Path(__file__).resolve().parent.parent; T=G/'tai'; D=G/'du-lieu'
C={'M.VN.FIDR_PA':'gui','M.VN.FILR_PA':'vay','M.VN.32D___XDC':'tin_dung_tu_nhan','M.VN.24____XDC':'tien_gui_khong_ky_han','M.VN.35____XDC':'chuan_tien','M.VN.PCPI_IX':'cpi','M.US.FPOLM_PA':'my_chinh_sach','M.US.FILR_PA':'my_vay','M.VN.FPOLM_PA':'vn_tai_cap_von'}
with open(D/'ifs-thang.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['thang','chuoi','gia_tri','ma_ifs','nguon','dia_chi'])
    for c,n in C.items():
        s=json.load(open(T/('ifs_'+c.replace('.','_')+'.json')))['series']['docs'][0]
        for p,v in zip(s['period'],s['value']):
            if v not in ('NA',None) and p>='1995-01': w.writerow([p,n,v,c,'IMF IFS qua DBnomics','https://db.nomics.world/IMF/IFS/'+c])
W={'wball.json':('gui','FR.INR.DPST'),'wblall.json':('vay','FR.INR.LEND'),'wbp_FS.AST.PRVT.GD.ZS.json':('tin_dung_gdp','FS.AST.PRVT.GD.ZS'),'wbp_FM.LBL.BMNY.GD.ZS.json':('tien_rong_gdp','FM.LBL.BMNY.GD.ZS')}
nuoc={x['iso2Code']:x for x in json.load(open(T/'wbc.json'))[1] if x['region']['value']!='Aggregates'}
with open(D/'wb-nam.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['nuoc','nam','chuoi','gia_tri','ma','nguon','dia_chi'])
    for k,(n,m) in W.items():
        for x in json.load(open(T/k))[1]:
            if x['value'] is not None and x['country']['id'] in nuoc: w.writerow([nuoc[x['country']['id']]['id'],x['date'],n,x['value'],m,'World Bank WDI (CC BY 4.0)','https://data.worldbank.org/indicator/'+m])
