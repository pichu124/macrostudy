"""Tải số công khai: IMF BOP (DBnomics), World Bank, S&P 500 (kho datasets, dựa trên Shiller)."""
import json,csv,subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
G=Path(__file__).resolve().parent.parent
def g(u):
    for _ in range(3):
        r=subprocess.run(['curl','-sSL','-m','50',u],capture_output=True,text=True)
        try: return json.loads(r.stdout)
        except Exception: pass
    return None
NUOC='VN TH ID PH MY IN KR TW CN PK BD LK KW SA QA AE RO BR MX ZA TR PL CO CL PE HU CZ EG GR KE NG'.split()
def bop(a):
    n,c=a; d=g(f'https://api.db.nomics.world/v22/series/IMF/BOP/Q.{n}.{c}?observations=1')
    try: s=d['series']['docs'][0]
    except Exception: return []
    return [(n,c,p,v) for p,v in zip(s['period'],s['value']) if v not in ('NA',None) and p>='1998']
if __name__=='__main__':
    viec=[(n,c) for n in NUOC for c in ('BFPLE_BP6_USD','BFPL_BP6_USD')]
    with ThreadPoolExecutor(6) as e: R=[x for r in e.map(bop,viec) for x in r]
    with open(G/'du-lieu/bop_quy.csv','w') as f:
        w=csv.writer(f); w.writerow(['nuoc','chuoi','quy','trieu_usd','nguon','dia_chi'])
        for x in R: w.writerow([*x,'IMF BOP qua DBnomics',f'https://api.db.nomics.world/v22/series/IMF/BOP/Q.{x[0]}.{x[1]}'])
    import collections
    c=collections.defaultdict(list)
    for x in R: c[x[0],x[1]].append(x[2])
    for k,v in sorted(c.items()): print(k,len(v),v[0],v[-1])
    m='VNM;THA;IDN;PHL;MYS;IND;KOR;CHN;PAK;BGD;LKA;KWT;SAU;QAT;ROU;BRA;MEX;ZAF;TUR;POL;COL;CHL;PER;HUN;CZE;EGY;GRC;NGA'
    for ten,ct,cc in (('gdp_nam','NY.GDP.MKTP.CD',m),('von_gian_tiep_rong_nam','BN.KLT.PTXL.CD','VNM')):
        u=f'https://api.worldbank.org/v2/country/{cc}/indicator/{ct}?format=json&per_page=5000&date=1997:2025'
        d=g(u)
        with open(G/f'du-lieu/{ten}.csv','w') as f:
            w=csv.writer(f); w.writerow(['nuoc','nam','usd','nguon','dia_chi'])
            for x in d[1]:
                if x['value'] is not None: w.writerow([x['country']['id'],x['date'],x['value'],'World Bank',u])
    import shutil; s=(G/'tai/sp500.csv').read_text().splitlines()
    U='https://raw.githubusercontent.com/datasets/s-and-p-500/main/data/data.csv'
    with open(G/'du-lieu/sp500_thang.csv','w') as f:
        f.write(s[0]+',nguon,dia_chi\n'); [f.write(l+f',datasets/s-and-p-500 (theo Shiller),{U}\n') for l in s[1:]]
