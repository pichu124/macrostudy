import sys,re
from pathlib import Path
for f in sys.argv[1:]:
    t=(Path(__file__).parent.parent/'van-ban'/(f+'.txt')).read_text()
    L=t.split('\n'); 
    keep=[l.strip() for l in L if len(l.split())>=18]
    ng=re.search(r'\d\d/\d\d/20\d\d',t)
    print('\n#####',f,'|',L[0][:100],'|',ng and ng[0]); print('\n'.join(keep))
