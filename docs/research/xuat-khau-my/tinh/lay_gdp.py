"""World Bank GDP -> du-lieu/gdp_wb.csv (đọc tai/wb_gdp.json đã tải)."""
import json,csv
from pathlib import Path
G=Path(__file__).resolve().parents[1]; U='https://api.worldbank.org/v2/country/VNM/indicator/NY.GDP.MKTP.CD?format=json&date=2022:2025'
w=csv.writer(open(G/'du-lieu/gdp_wb.csv','w')); w.writerow(['nam','gdp_usd','nguon','dia_chi'])
for r in sorted(json.load(open(G/'tai/wb_gdp.json'))[1],key=lambda r:r['date']): w.writerow([r['date'],r['value'],'World Bank',U])
