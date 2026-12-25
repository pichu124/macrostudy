import json,sys
for f in sys.argv[1:]:
    d=json.load(open(f)); docs=d.get('series',{}).get('docs',[])
    print(f,len(docs),d.get('message') or d.get('errors'))
    for s in docs[:3]:
        print('  ',s['series_code'],s['series_name'][:110],s.get('indexed_at'),[(p,v) for p,v in zip(s['period'],s['value'])][-14:])
