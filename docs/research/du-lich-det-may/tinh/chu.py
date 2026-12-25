"""HTML -> chữ: python3 -I chu.py vao.html ra.txt"""
import sys,re,html
s=open(sys.argv[1],encoding='utf-8',errors='replace').read()
s=re.sub(r'(?is)<(script|style|noscript)[^>]*>.*?</\1>',' ',s)
s=re.sub(r'(?i)<(br|/p|/div|/li|/tr|/h\d)[^>]*>','\n',s)
s=html.unescape(re.sub(r'<[^>]+>','',s)).replace('\xa0',' ')
s=re.sub(r'[ \t]+',' ',s); s=re.sub(r'\n\s*\n+','\n',s)
open(sys.argv[2],'w',encoding='utf-8').write(s)
