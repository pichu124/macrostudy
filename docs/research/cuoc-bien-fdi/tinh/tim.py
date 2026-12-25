import re,sys
f,pat,w,n=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
t=re.sub(r'\s+',' ',open(f,errors='replace').read()); last=-9999;k=0; print('##',f,len(t))
for m in re.finditer(pat,t):
    if m.start()-last<w: continue
    last=m.start(); k+=1; print('  >',t[max(0,m.start()-w):m.end()+w])
    if k>=n: break
