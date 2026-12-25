import openpyxl,sys
w=openpyxl.load_workbook(sys.argv[1],data_only=True,read_only=True)
for n in w.sheetnames:
    if len(sys.argv)>2 and not any(x.lower() in n.lower() for x in sys.argv[2].split('|')): 
        continue
    print('##',n)
    for r in w[n].iter_rows(values_only=True):
        v=[ (round(x,2) if isinstance(x,float) else x) for x in r if x is not None]
        if v: print(v)
