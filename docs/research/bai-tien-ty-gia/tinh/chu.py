import re,html,sys
from pathlib import Path
s=Path(sys.argv[1]).read_text(errors='replace')
s=re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>',' ',s); s=re.sub(r'(?i)</(p|div|h\d|li)>|<br[^>]*>','\n',s)
s=html.unescape(re.sub(r'<[^>]+>',' ',s)); s='\n'.join(re.sub(r'[ \t\xa0]+',' ',l).strip() for l in s.split('\n') if l.strip())
Path(sys.argv[2]).write_text(s)
