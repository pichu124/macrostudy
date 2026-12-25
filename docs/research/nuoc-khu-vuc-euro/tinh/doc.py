import sys,re
for f in sys.argv[1:]:
    L=open(f).read().split('\n'); out=[]
    d=next((l for l in L if re.search(r'\d\d/\d\d/\d{4}( \d\d:\d\d)?',l)),'')
    for l in L:
        if len(l)>110: out.append(l)
        if 'Tin liên quan' in l and len(out)>6: pass
    print('=====',f,d); print('\n'.join(out)[:5200])
