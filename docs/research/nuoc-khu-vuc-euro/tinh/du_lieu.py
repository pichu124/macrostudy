import json,csv,os
B='./'
S=[('lam-phat','hicpecb.json','HICP chung, % so cùng kỳ'),('nang-luong','nrg.json','HICP năng lượng, % so cùng kỳ'),('loi','core.json','HICP trừ năng lượng và thực phẩm, % so cùng kỳ'),
('gdp','mna_I10.json','GDP thực, % so cùng kỳ'),('gdp-muc','mnaN10.json','GDP thực, triệu euro'),('lai-suat-ecb','dfrb.json','Lãi suất tiền gửi ECB, %'),
('trai-phieu-duc','irsde.json','Lãi suất trái phiếu 10 năm Đức, %'),('trai-phieu-phap','irsfr.json','Lãi suất trái phiếu 10 năm Pháp, %'),('eurusd','exr.json','USD đổi 1 euro, tham chiếu ECB')]
for t,f,ten in S:
    d=json.load(open(B+'tai/'+f)); docs=d['series']['docs']
    s=docs[0]; code=f"{s['provider_code']}/{s['dataset_code']}/{s['series_code']}"
    url='https://api.db.nomics.world/v22/series/'+code+'?observations=1'
    rows=[(p,v) for p,v in zip(s['period'],s['value']) if isinstance(v,(int,float)) and p>='2024']
    with open(B+f'du-lieu/{t}.csv','w',newline='') as h:
        w=csv.writer(h);w.writerow(['ky','gia_tri','nguon','url'])
        for p,v in rows:w.writerow([p,v,'ECB qua DBnomics',url])
    with open(B+f'van-ban/dl-{t}.txt','w') as h:
        h.write(f"{ten}\n{code}\n{s.get('series_name','')}\n{url}\n"+''.join(f'{p} {v}\n' for p,v in rows))
    print(t,len(docs),code,s.get('indexed_at'),rows[-3:])
d=json.load(open(B+'tai/bub.json'))
for s in d['series']['docs']:
    if s['series_code'].startswith('M.I10.S'):
        open(B+'van-ban/dl-that-nghiep.txt','w').write(s['series_name']+'\n'+''.join(f'{p} {v}\n' for p,v in zip(s['period'],s['value']) if p>='2024' and v!='NA'))
        with open(B+'du-lieu/that-nghiep.csv','w',newline='') as h:
            w=csv.writer(h);w.writerow(['ky','gia_tri','nguon','url'])
            for p,v in zip(s['period'],s['value']):
                if p>='2024' and v!='NA': w.writerow([p,v,'Bundesbank qua DBnomics','https://api.db.nomics.world/v22/series/BUBA/BBXL3/'+s['series_code']+'?observations=1'])
        print(s['provider_code'],s['dataset_code'],s['series_code'])
