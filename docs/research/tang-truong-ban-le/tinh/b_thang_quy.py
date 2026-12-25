"""Bán lẻ theo tháng và CPI theo tháng từ biểu Excel hằng tháng của Cục Thống kê -> du-lieu/ban_le_thang.csv"""
import openpyxl,json,csv
from pathlib import Path
G=Path(__file__).resolve().parent.parent
U=json.load(open(G/'tai/tep_thang.json'))
P='https://www.nso.gov.vn/wp-content/uploads/'
U.update({'2025-08':P+'2025/09/02-So-lieu-T8.2025.xlsx','2025-10':P+'2025/11/02.-So-lieu-T10.2025.xlsx','2025-11':P+'2025/12/2.-So-lieu-T11.2025.xlsx','2022-11':P+'2022/11/02-So-lieu-11.2022-29.11.xlsx','2023-01':P+'2023/01/02-So-lieu-01.2023.xlsx','2023-02':P+'2023/03/02-So-lieu-02-2023.xlsx'})
R={}
for f in sorted((G/'tai/thang').glob('*.xlsx')):
    k=f.stem
    if k<'2020-06': continue
    wb=openpyxl.load_workbook(f,read_only=True,data_only=True); d={}
    for n in wb.sheetnames:
        if 'mu' in n.lower() and 'ton' in n.lower() and 'ban' not in d:
            for r in wb[n].iter_rows(values_only=True):
                c=[x for x in r if x is not None]
                if len(c)>3 and isinstance(c[0],str):
                    t=c[0].upper(); key='tong' if 'TỔNG SỐ' in t else 'ban' if 'BÁN LẺ' in t else 'an' if 'ĂN UỐNG' in t else None
                    if key and key not in d: d[key]=[float(x) for x in c[1:]]
        if 'CPI' in n.upper() and 'cpi' not in d:
            for r in wb[n].iter_rows(values_only=True):
                c=[x for x in r if x is not None]
                if len(c)>2 and isinstance(c[0],str) and 'CHỈ SỐ GIÁ TIÊU DÙNG' in c[0].upper(): d['cpi']=[float(x) for x in c[1:]]; break
    R[k]=d
w=csv.writer(open(G/'du-lieu/ban_le_thang.csv','w',newline=''))
w.writerow(['ky_bao_cao','muc','thang_truoc_so_bo','thang_nay_uoc','tang_so_cung_ky_thang_%','cpi_so_goc','cpi_so_cung_ky','nguon','dia_chi'])
for k,d in sorted(R.items()):
    for m in ('tong','ban','an'):
        if m not in d: continue
        v=d[m]; jan=k.endswith('-01')
        yo=v[-1] if jan else v[-2]
        if k=='2026-01' : continue
        if yo<100 and k in('2024-10','2026-03'): yo+=100
        c=d.get('cpi',[None]*2)
        w.writerow([k,m,v[0],v[1],round(yo-100,2),c[0],c[1],'Cục Thống kê, biểu số liệu tháng',U.get(k,'')])
print(len(R),{k:list(d) for k,d in R.items() if len(d)<4})
