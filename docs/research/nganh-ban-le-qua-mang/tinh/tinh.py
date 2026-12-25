"""Hai ví dụ. Mọi số có chữ GIẢ ĐỊNH là tự đặt để tính cho dễ, không phải số đo."""
import json
from pathlib import Path
G = Path(__file__).resolve().parent.parent
so = []
def ghi(i, v, dv, cach, ky='ví dụ', gc='giả định tự đặt, không phải số đo'):
    so.append(dict(id=i, gia_tri=round(v, 2), don_vi=dv, cach=cach, ky=ky, n=1, khong_chac=None, dung_ket_noi=False, ghi_chu=gc)); return v
# 1. Đơn 100.000 đồng trên sàn. GIẢ ĐỊNH: giá vốn 60, gói hàng 3 (nghìn đồng)
VON, GOI, THUE = 60, 3, 1.5              # thuế 1% + 0,5% doanh thu [bl21]
ghi('BL_A_gia_dinh', VON, 'nghìn đồng', 'GIẢ ĐỊNH giá vốn 60, gói hàng 3; thuế 1,5% theo bl21')
a = ghi('BL_A_phi_co_ban', 100 - VON - GOI - 24.5 - THUE, 'nghìn đồng', '100 − 60 − 3 − 24,5 (bl07) − 1,5 (bl21)')
ghi('BL_A_da_gom_thue', 100 - VON - GOI - 24.5, 'nghìn đồng', '100 − 60 − 3 − 24,5, nếu 24,5% đã gồm thuế')
ghi('BL_A_phi_cao', 100 - VON - GOI - (35.2 - 1), 'nghìn đồng', '100 − 60 − 3 − (35,2 − 1) (bl08, đã gồm thuế; bỏ 1% phí hiển thị được hoãn, bl06)')
# 2. Cửa hàng thu 200 triệu đồng/tháng = 2,4 tỷ/năm, triệu đồng/tháng
# GIẢ ĐỊNH: tiền hàng 160 (gồm thuế 8%), thuê nhà 15, điện và khoản khác 5, một người làm lương tối thiểu vùng I
DT, HANG, THUE_NHA, KHAC = 200, 160, 15, 5
tncn = 4.9 / 12                         # bl22
def con_lai(hang, luong, tl, dt=DT): return dt - hang - THUE_NHA - KHAC - luong - dt * tl - tncn
l26, l27 = 5.31, 5.70                   # chi-phi-gia-thuc-pham/p57
hang27 = HANG * 1.10 / 1.08
ghi('BL_B_gia_dinh', HANG, 'triệu đồng/tháng', 'GIẢ ĐỊNH thu 200, tiền hàng 160 gồm thuế 8%, thuê 15, khoản khác 5, một người làm lương tối thiểu vùng I')
c26 = ghi('BL_B_2026', con_lai(HANG, l26, .008), 'triệu đồng/tháng', '200 − 160 − 15 − 5 − 5,31 − 0,8% × 200 − 4,9/12')
c27 = ghi('BL_B_2027', con_lai(hang27, l27, .01), 'triệu đồng/tháng', 'như trên; tiền hàng × 1,10/1,08; lương 5,70; thuế 1%')
ghi('BL_B_them_hang', hang27 - HANG, 'triệu đồng/tháng', '160 × (1,10/1,08 − 1)')
ghi('BL_B_them_luong', l27 - l26, 'triệu đồng/tháng', '5,70 − 5,31')
ghi('BL_B_them_thue', DT * .002, 'triệu đồng/tháng', '200 × (1% − 0,8%)')
ghi('BL_B_mat', c26 - c27, 'triệu đồng/tháng', 'còn lại 2026 − còn lại 2027')
ghi('BL_B_mat_pct', (c26 - c27) / c26 * 100, '%', 'phần mất / còn lại 2026')
ghi('BL_B_tang_gia', (c26 - c27) / (DT * .99) * 100, '%', 'mức tăng giá bán để bù đủ, lượng bán không đổi')
ghi('BL_B_ty_le_thue', .8, '% doanh thu', '1% × (1 − 20%) (bl21, bl23)', 'tới 31/12/2026', '')
# 3. Hàng nhỏ từ kho quốc tế trên Shopee so với bán lẻ hàng hóa, 11 tháng
ghi('BL_C_ty_trong', 6267.9 / 5522600 * 100, '%', '6.267,9 tỷ (trung-quoc-viet-nam/c44) / 5.522,6 nghìn tỷ (bl01)', '11 tháng 2026', 'chỉ một sàn, hai nguồn khác cách đếm')
ghi('BL_C_moi_mon', 6267.9e9 / 52.8e6 / 1000, 'nghìn đồng', '6.267,9 tỷ / 52,8 triệu lượt (trung-quoc-viet-nam/c44)', '11 tháng 2026', 'một sàn')
(G / 'ket-qua.json').write_text(json.dumps(dict(phuong_phap_sha256=None, so=so), ensure_ascii=False, indent=1), 'utf-8')
for r in so: print(r['id'], r['gia_tri'], r['don_vi'])
