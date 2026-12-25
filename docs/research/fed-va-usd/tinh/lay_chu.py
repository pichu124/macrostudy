"""HTML -> chữ thường."""
import sys,re,html
s=open(sys.argv[1],encoding='utf-8',errors='replace').read()
s=re.sub(r'(?is)<(script|style|noscript)\b.*?</\1>',' ',s)
s=re.sub(r'(?i)</(p|div|tr|li|h\d|table|td|th)>|<br[^>]*>','\n',s)
s=html.unescape(re.sub(r'(?s)<[^>]+>','',s))
s=re.sub(r'[ \t\xa0\u200b]+',' ',s); s=re.sub(r'\s*\n\s*','\n',s)
open(sys.argv[2],'w').write(s.strip())
