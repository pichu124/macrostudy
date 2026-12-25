import sys,re
from pathlib import Path
from html.parser import HTMLParser
class P(HTMLParser):
    def __init__(s): super().__init__(convert_charrefs=True); s.o=[]; s.k=0
    def handle_starttag(s,t,a):
        if t in('script','style','noscript'): s.k+=1
        elif t in('p','div','br','li','h1','h2','h3','td','tr','figure','section'): s.o.append('\n')
    def handle_endtag(s,t):
        if t in('script','style','noscript') and s.k: s.k-=1
        elif t in('p','div','li','h1','h2','h3','td','tr'): s.o.append('\n')
    def handle_data(s,d):
        if not s.k: s.o.append(d)
for f in sys.argv[2:]:
    p=P(); p.feed(Path(f).read_bytes().decode('utf-8','replace')); t=re.sub(r'[ \t\xa0]+',' ',''.join(p.o)); t=re.sub(r'\s*\n\s*','\n',t)
    Path(sys.argv[1],Path(f).stem+'.txt').write_text(t)
