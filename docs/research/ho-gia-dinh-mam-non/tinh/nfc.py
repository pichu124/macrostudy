import sys,unicodedata,re,glob
p=re.compile(sys.argv[1],re.I)
for f in sys.argv[2:]:
  for n,l in enumerate(open(f,errors='replace'),1):
    l=unicodedata.normalize('NFC',l)
    if p.search(l): print(f.split('/')[-1],n,re.sub(r'\s{2,}','  ',l.strip())[:260])
