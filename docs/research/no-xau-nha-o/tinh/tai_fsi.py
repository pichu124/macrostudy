# Tai IMF FSI qua DBnomics: ty trong vay bat dong san va no xau theo nam
import json,csv,urllib.request,urllib.parse,os,re
G=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def lay(u): return json.load(urllib.request.urlopen(u,timeout=60))
q='https://api.db.nomics.world/v22/series/IMF/FSI?'
r=lay(q+urllib.parse.urlencode({'limit':1}))
lab=r['dataset']['dimensions_values_labels']['INDICATOR']; lab=dict(lab) if not isinstance(lab,dict) else lab
for k,v in lab.items():
    if re.search('real estate|Non-performing',v,re.I) and k.endswith('_PT'): print(k,v)
import sys
if len(sys.argv)>1:
    ds=[]
    for ma in sys.argv[1:]:
        off=0
        while True:
            s=lay(q+urllib.parse.urlencode({'dimensions':json.dumps({'FREQ':['A'],'INDICATOR':[ma]}),'observations':1,'limit':500,'offset':off}))['series']
            for x in s['docs']:
                for p,v in zip(x['period'],x['value']):
                    if isinstance(v,(int,float)): ds.append([x['dimensions']['REF_AREA'],p,ma,v,x['series_code'],'IMF FSI qua DBnomics','https://db.nomics.world/IMF/FSI/'+x['series_code']])
            off+=500
            if off>=s['num_found']: break
    with open(G+'/du-lieu/imf-fsi-nam.csv','w',newline='') as f:
        w=csv.writer(f); w.writerow(['nuoc','nam','chuoi','gia_tri','ma','nguon','dia_chi']); w.writerows(ds)
    print(len(ds),len({d[0] for d in ds}))
