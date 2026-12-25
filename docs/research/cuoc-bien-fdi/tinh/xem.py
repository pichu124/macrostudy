import re,sys
f,kw,n=sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 9
t=open(f,errors='replace').read(); k=0
for l in t.split('\n'):
    l=re.sub(r'\[https?[^\]]*\]','',l.strip())
    if len(l)>90 and re.search(kw,l):
        print(' -',l[:520]); k+=1
        if k>=n: break
