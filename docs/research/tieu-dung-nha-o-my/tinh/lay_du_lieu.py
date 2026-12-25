"""Tải chuỗi công khai (DBnomics: BEA, Fed, BIS) ra du-lieu/my.csv. Chạy: python3 -I lay_du_lieu.py"""
import json, csv, urllib.request, concurrent.futures as cf
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'du-lieu'
B='BEA/NIPA-'
S={B+'T20600/W875RX-M':'thu nhập thật trừ trợ cấp',B+'T20600/A067RX-M':'thu nhập khả dụng thật',B+'T20600/A229RX-M':'thu nhập khả dụng thật mỗi người',B+'T20600/A072RC-M':'tỷ lệ tiết kiệm %',B+'T20600/A132RC-M':'lương khu vực tư',B+'T20600/A034RC-M':'tiền lương danh nghĩa',
 B+'T20806/DPCERX-M':'tiêu dùng thật'}
for c,t in dict(DGDSR='hàng hóa',DDURR='hàng lâu bền',DSERR='dịch vụ',DFDHR='đồ nội thất, đồ gia dụng bền',DCLOR='quần áo giày dép',DREQR='đồ giải trí',DMOTR='xe và phụ tùng',DODGR='hàng bền khác',DONGR='hàng mau hỏng khác',DFXAR='thực phẩm mang về',DFSAR='ăn uống, lưu trú',DHLCR='y tế',DHSGR='nhà ở (dịch vụ)',DTRSR='dịch vụ đi lại',DRCAR='dịch vụ giải trí',DOTSR='dịch vụ khác',DIFSR='tài chính, bảo hiểm',DGOER='xăng dầu').items():
    S[B+f'T20806/{c}X-M']='lượng: '+t; S[B+f'T20804/{c}G-M']='giá: '+t
S[B+'T20804/DPCERG-M']='giá: tiêu dùng chung (PCE)'
for c,t in dict(A011RX='đầu tư nhà ở thật',A944RX='nhà riêng lẻ thật',C292RX='chung cư thật',A863RX='công trình khác (sửa nhà, môi giới)').items(): S[B+f'T50306/{c}-Q']=t
# chuỗi chỉ số lượng, dài hơn (từ 1959 hoặc 1947)
for c,t in dict(DPCERA='tiêu dùng chung',DGDSRA='hàng hóa',DSERRA='dịch vụ',DFDHRA='đồ nội thất, đồ gia dụng bền',DCLORA='quần áo giày dép',DREQRA='đồ giải trí',DMOTRA='xe và phụ tùng',DHLCRA='y tế',DFXARA='thực phẩm mang về',DODGRA='hàng bền khác').items(): S[B+f'T20303/{c}-Q']='chỉ số lượng quý: '+t
for c,t in dict(A011RA='đầu tư nhà ở',B944RA='nhà riêng lẻ',B292RA='chung cư',A008RA='đầu tư nhà xưởng, máy móc').items(): S[B+f'T50303/{c}-Q']='chỉ số lượng quý: '+t
S[B+'T71100/W498RC-A']='tiền lãi vay mua nhà của chủ nhà đang ở'
S['FED/Z1/FL153165105.Q']='dư nợ vay mua nhà'
S['FED/H15/RIFLGFCY10_N.M']='lợi suất trái phiếu Mỹ 10 năm'
S['FED/H15/RIFSPFF_N.M']='lãi suất Fed'
S['FED/H15_discontinued/RMMPCCFC_N.M']='lãi vay mua nhà 30 năm tới 2016'
def lay(s):
    u=f'https://api.db.nomics.world/v22/series/{s}?observations=1'
    try:
        d=json.load(urllib.request.urlopen(u,timeout=50))['series']['docs'][0]
        return [(s,S[s],p,v,('BEA' if s[0]=='B' else 'Fed')+' qua DBnomics',u) for p,v in zip(d['period'],d['value']) if v not in (None,'NA')]
    except Exception as e: print('LỖI',s,e); return []
with cf.ThreadPoolExecutor(5) as ex: o=list(ex.map(lay,S))
with open(D/'my.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow('chuoi ten ky gia_tri nguon dia_chi'.split())
    for r in o: w.writerows(r); print(r[0][0],r[0][1],r[0][2],r[-1][2],r[-1][3]) if r else None
