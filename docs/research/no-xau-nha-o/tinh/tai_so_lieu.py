# Tai so lieu cong khai: World Bank va DBnomics (Eurostat, ECB). Chi tai, khong tinh gi.
import json,csv,urllib.request,urllib.parse,os,ssl
G=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def lay(u):
    for i in range(3):
        try: return json.load(urllib.request.urlopen(u,timeout=60))
        except Exception as e: loi=e
    raise loi
def ghi(ten,dau,dong):
    with open(f'{G}/du-lieu/{ten}','w',newline='') as f:
        w=csv.writer(f); w.writerow(dau); w.writerows(dong)
    print(ten,len(dong))
nuoc={x['id']:x['region']['value'] for x in lay('https://api.worldbank.org/v2/country?format=json&per_page=400')[1]}
nuoc={k for k,v in nuoc.items() if v!='Aggregates'}
ds=[]
for ma,ten in [('FB.AST.NPER.ZS','no_xau'),('FS.AST.PRVT.GD.ZS','tin_dung_gdp'),('NY.GDP.MKTP.KD.ZG','tang_truong')]:
    d=lay(f'https://api.worldbank.org/v2/country/all/indicator/{ma}?format=json&per_page=30000&date=1995:2025')
    for r in d[1]:
        if r['value'] is not None and r['countryiso3code'] in nuoc:
            ds.append([r['countryiso3code'],r['date'],ten,r['value'],ma,'World Bank WDI (CC BY 4.0)',f'https://data.worldbank.org/indicator/{ma}'])
ghi('wb-no-xau-tin-dung.csv',['nuoc','nam','chuoi','gia_tri','ma','nguon','dia_chi'],ds)
B='https://api.db.nomics.world/v22/series/'
def dbn(dat,dim):
    out=[];off=0
    while True:
        u=B+dat+'?'+urllib.parse.urlencode({'dimensions':json.dumps(dim),'observations':1,'limit':500,'offset':off})
        s=lay(u)['series']; out+=s['docs']; off+=500
        if off>=s['num_found']: return out
ds=[]
for dat,dim,ten in [('Eurostat/prc_hpi_hsnq',{'unit':['NR'],'purchase':['TOTAL','DW_EXST']},'ban'),('Eurostat/prc_hpi_q',{'unit':['I15_Q'],'purchase':['TOTAL']},'gia')]:
    for x in dbn(dat,dim):
        for p,v in zip(x['period'],x['value']):
            if isinstance(v,(int,float)): ds.append([x['dimensions']['geo'],p,ten if x['dimensions']['purchase']=='TOTAL' else ten+'_nha_cu',v,x['series_code'],'Eurostat qua DBnomics',f'https://db.nomics.world/{dat}/{x["series_code"]}'])
ghi('eu-nha-o-quy.csv',['nuoc','quy','chuoi','gia_tri','ma','nguon','dia_chi'],ds)
ds=[]
for x in dbn('ECB/MIR',{'FREQ':['M'],'BS_ITEM':['A2C'],'MATURITY_NOT_IRATE':['A','AM'],'DATA_TYPE_MIR':['R'],'AMOUNT_CAT':['A'],'BS_COUNT_SECTOR':['2250'],'IR_BUS_COV':['N']}):
    for p,v in zip(x['period'],x['value']):
        if isinstance(v,(int,float)): ds.append([x['dimensions']['REF_AREA'],p,'lai_vay_nha',v,x['series_code'],'ECB qua DBnomics',f'https://db.nomics.world/ECB/MIR/{x["series_code"]}'])
ghi('eu-lai-vay-nha-thang.csv',['nuoc','thang','chuoi','gia_tri','ma','nguon','dia_chi'],ds)
