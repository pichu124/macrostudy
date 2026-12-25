"""Tính lại mọi số của thẻ 36 và 37. Chạy: python3 -I tinh/tinh.py (từ thư mục gh)."""
import csv, hashlib, json, math
from itertools import product
from pathlib import Path
G = Path(__file__).resolve().parent.parent; D = G/'du-lieu'; D.mkdir(exist_ok=True); so = []
def ghi(i, v, dv, cach, ky, n=1, thap=None, cao=None, kieu=None, ghi_chu=''):
    so.append(dict(id=i, gia_tri=round(v, 2), don_vi=dv, cach=cach, ky=ky, n=n, khong_chac=dict(thap=thap, cao=cao, kieu=kieu or 'chưa có sai số, chỉ là phép đếm hoặc phép tính'), dung_ket_noi=False, ghi_chu=ghi_chu))
def bang(ten, dau, dong):
    with open(D/ten, 'w', newline='') as f: w = csv.writer(f); w.writerow(dau); w.writerows(dong)
U = 'https://www.nso.gov.vn/wp-content/uploads/'
GK, DB, NG = U+'2024/12/Dieu-tra-Dan-so-giua-ky-2024-31.12-1.pdf', U+'2025/12/VIE-Du-bao-DS_fs_final-1.pdf', U+'2026/07/NG-TOAN-QUOC-2025-1.pdf'
# --- Số chép từ văn bản; mỗi số được tìm lại trong tệp chữ trước khi dùng
def co(tep, *ds):
    t = ' '.join((G/'van-ban'/tep).read_text(errors='replace').split())
    for s in ds: assert s in t, (tep, s)
ds = {'20-24': (3255831, 3183201), '25-29': (3366315, 3252261), '30-34': (4249330, 4172599), '35-39': (4248363, 4166902), '40-44': (3888250, 3849977), '45-49': (3366925, 3350985), '50-54': (3109270, 3130674), '55-59': (2726325, 2865757), '60-64': (2249858, 2589147), '65-69': (1620410, 2017800), '70-74': (1002727, 1353462), '75-79': (566883, 835980), '80 tuổi trở lên': (689742, 1281843)}
for k, (a, b) in ds.items(): co('gk2024a.txt', f' {a} {b} ')
bang('dan_so_theo_tuoi_2024.csv', ['nhom_tuoi', 'nam', 'nu', 'nguon', 'dia_chi'], [[k, *v, 'Cục Thống kê, Điều tra dân số giữa kỳ 1/4/2024', GK] for k, v in ds.items()])
ex = {'nam': {60: 18.7, 65: 15.4}, 'nu': {55: 25.2, 60: 21.0}}
co('gk2024a.txt', '1508808 18,7', '1100534 15,4', '2337081 25,2', '1871588 21,0')
bang('so_nam_song_them.csv', ['gioi', 'tuoi', 'so_nam_song_them', 'nguon', 'dia_chi'], [[g, t, v, 'Cục Thống kê, bảng sống 2024', GK] for g in ex for t, v in ex[g].items()])
nam = [2020, 2022, 2023, 2024, 2025]
dong, huong = [16163.9, 17500.2, 18418.1, 20144.8, 21530.7], [3285.6, 3343.6, 3374.5, 3405.2, 3537.3]
thu, chi = [299188, 383831, 367451, 415548], [193626, 229619, 257828, 288145]
co('ngtk2025.txt', '16163,9 17500,2 18418,1 20144,8 21530,7', '3285,6 3343,6 3374,5 3405,2 3537,3', '299188 383831 367451 415548', '193626 229619 257828 288145')
bang('bao_hiem_xa_hoi.csv', ['nam', 'nguoi_tham_gia_nghin', 'nguoi_huong_thang_nghin', 'quy_thu_ty', 'quy_chi_ty', 'nguon', 'dia_chi'], [[y, dong[i], huong[i], thu[i] if i < 4 else '', chi[i] if i < 4 else '', 'Cục Thống kê, Niên giám 2025, biểu 96 (2025 sơ bộ)', NG] for i, y in enumerate(nam)])
ld = {2015: (54266.0, 14067.1), 2016: (54482.8, 14517.9), 2017: (54819.6, 14649.7), 2018: (55388.0, 14955.7), 2019: (55767.4, 14299.6), 2020: (54842.9, 14159.2), 2021: (50560.5, 13563.4), 2022: (51704.9, 13815.1), 2023: (52376.0, 14416.7), 2024: (52942.3, 15495.1), 2025: (53559.6, 16030.7)}
co('ngtk2025.txt', '2015 54266,0 8031,5 32167,4 14067,1', '2019 55767,4 7159,5 34308,3 14299,6', '2021 50560,5 5094,3 31902,8 13563,4', '2025 53559,6 5093,5 32435,4 16030,7')
bang('luc_luong_lao_dong.csv', ['nam', 'tong_nghin', 'tu_50_tuoi_nghin', 'nguon', 'dia_chi'], [[y, *v, 'Cục Thống kê, Niên giám 2025, biểu 45 (2025 sơ bộ)', NG] for y, v in ld.items()])
db = {'thap': 103.9, 'trung_binh': 114.2, 'cao': 118.5}; gia = {2024: 14.2, 2034: 20.9, 2044: 27.5, 2074: 38.5}
co('dubao.txt', '114,2 triệu người', '103,9 triệu người', '118,5 triệu người', '20,9 triệu người', '38,5 triệu người')
bang('du_bao_dan_so.csv', ['chi_tieu', 'gia_tri_trieu', 'nguon', 'dia_chi'], [[f'dân số 2074, phương án {k}', v, 'Cục Thống kê, Dự báo 2024–2074', DB] for k, v in db.items()] + [[f'người từ 60 tuổi {k}, phương án trung bình', v, 'Cục Thống kê, Dự báo 2024–2074', DB] for k, v in gia.items()])
# --- Thẻ 36
ks = list(ds); t50 = sum(sum(ds[k]) for k in ks[ks.index('50-54'):])/1e6
ghi('36_da_50', t50, 'triệu người', 'cộng dân số từ 50 tuổi trở lên ngày 1/4/2024', '2024')
ghi('36_ty_le_con_lai', gia[2034]/t50*100, '%', 'người từ 60 tuổi dự báo 2034 chia người từ 50 tuổi năm 2024', '2024–2034', ghi_chu='dưới 100 nghĩa là mọi người từ 60 tuổi năm 2034 đều đã sinh; phần thiếu là số mất đi trong 10 năm')
for k, v in db.items(): ghi(f'36_ty_trong_2074_{k}', gia[2074]/v*100, '% dân số', f'38,5 triệu người từ 60 tuổi chia dân số 2074 phương án {k}', '2074', ghi_chu='dùng chung tử số của phương án trung bình')
for i, y in enumerate(nam): ghi(f'36_dong_huong_{y}', dong[i]/huong[i], 'người đóng / 1 người hưởng', 'người tham gia bảo hiểm xã hội chia người hưởng hằng tháng, cả quỹ, cả bắt buộc và tự nguyện', str(y), ghi_chu='người hưởng gồm cả người do ngân sách trả')
for i, y in enumerate(nam[:4]): ghi(f'36_chi_thu_{y}', chi[i]/thu[i]*100, '%', 'chi chia thu của cả quỹ bảo hiểm xã hội', str(y), ghi_chu='không phải riêng quỹ hưu trí và tử tuất')
for y in ld: ghi(f'36_ld50_{y}', ld[y][1]/ld[y][0]*100, '% lực lượng lao động', 'người từ 50 tuổi chia lực lượng lao động', str(y))
ghi('36_ld50_tang_2015_2019', (ld[2019][1]-ld[2015][1])/1e3, 'triệu người', 'phép thử: trước khi tăng tuổi nghỉ', '2015–2019')
ghi('36_ld50_tang_2021_2025', (ld[2025][1]-ld[2021][1])/1e3, 'triệu người', 'sau khi bắt đầu tăng tuổi nghỉ; 2021 là năm dịch', '2021–2025')
ghi('36_ld50_tang_2019_2025', (ld[2025][1]-ld[2019][1])/1e3, 'triệu người', 'so với trước dịch', '2019–2025', ghi_chu='thêm sau phương pháp, để tránh lấy năm dịch làm gốc')
def qua(mn, mf):
    q = lam = 0
    for g, m in ((0, mn), (1, mf)):
        for k in ks:
            a = int(k[:2]); v = ds[k][g]
            if a == 80: q += v; continue
            tre = min(max(m-a, 0), 5)/5; lam += v*tre; q += v*(1-tre)
    return q/lam*100
ghi('36_qua_tuoi_cu', qua(60, 55), 'người quá tuổi nghỉ / 100 người từ 20 tuổi tới tuổi nghỉ', 'dân số 2024, mốc nam 60, nữ 55', '2024')
ghi('36_qua_tuoi_moi', qua(62, 60), 'người quá tuổi nghỉ / 100 người từ 20 tuổi tới tuổi nghỉ', 'dân số 2024, mốc nam 62, nữ 60; chia đều trong nhóm 60–64', '2024', ghi_chu='mức tối đa, giả sử ai cũng làm tới tuổi mới')
nam62 = ex['nam'][60]+(ex['nam'][65]-ex['nam'][60])*2/5
ghi('36_nam_huong_nu_55', 25.2, 'năm', 'số năm sống thêm của nữ ở tuổi 55', '2024'); ghi('36_nam_huong_nu_60', 21.0, 'năm', 'số năm sống thêm của nữ ở tuổi 60', '2024')
ghi('36_nam_huong_nam_60', 18.7, 'năm', 'số năm sống thêm của nam ở tuổi 60', '2024'); ghi('36_nam_huong_nam_62', nam62, 'năm', 'nội suy thẳng giữa 60 và 65 tuổi', '2024')
for ten, n, tl, h in (('nu_15', 15, .45, 21.0), ('nu_30', 30, .75, 21.0), ('nam_20', 20, .45, nam62), ('nam_35', 35, .75, nam62)):
    ghi(f'36_dong_{ten}', n*.22, 'năm lương', f'{n} năm nhân 22%', 'luật hiện hành'); ghi(f'36_nhan_{ten}', tl*h, 'năm lương', f'tỷ lệ hưởng {tl:.0%} nhân số năm sống thêm', 'luật hiện hành', ghi_chu='không tính lãi đầu tư, tăng lương, trượt giá, tử tuất')
    ghi(f'36_nhan_tren_dong_{ten}', tl*h/(n*.22), 'lần', 'nhận chia đóng', 'luật hiện hành', ghi_chu='minh họa, không phải dự báo quỹ')
# --- Thẻ 37 (trường giả định, triệu đồng/tháng)
AN, DO, KHAC, CHO = .056*22, .2, 15, 100
def cd(gv=8, thue=50, bh=.215, he=1.0): return (8*gv+12+3*6.5)*he*(1+bh)+thue+KHAC
def con(phi=4.5, an=AN): return phi-an-DO
def hv(phi=4.5, an=AN, **k): return cd(**k)/con(phi, an)
def ghi37(i, v, dv, cach, gc=''): ghi(i, v, dv, cach, 'giả định', kieu='sinh ra từ giả định, không có sai số thống kê', ghi_chu='trường giả định; '+gc)
g = 'chi phí cố định chia phần còn lại một trẻ'
ghi37('37_co_dinh', cd(), 'triệu đồng/tháng', 'lương, bảo hiểm, thuê, điện nước')
ghi37('37_luong_bh', (8*8+12+19.5)*1.215, 'triệu đồng/tháng', 'lương mọi người cộng 21,5%'); ghi37('37_con_lai_1_tre', con(), 'triệu đồng/trẻ/tháng', 'tiền thu trừ tiền ăn, đồ dùng')
ghi37('37_ty_trong_luong', (8*8+12+19.5)*1.215/cd()*100, '% chi phí cố định', 'lương và bảo hiểm chia chi phí cố định'); ghi37('37_ty_trong_thue', 50/cd()*100, '% chi phí cố định', 'tiền thuê chia chi phí cố định')
for i, k in (('goc', {}), ('luong_tang_7_3', dict(he=1.0734)), ('thue_tang_20', dict(thue=60)), ('bh_21_3', dict(bh=.213)), ('phi_giam_10', dict(phi=4.05)), ('phi_tang_10', dict(phi=4.95)), ('khong_thue', dict(thue=0)), ('thu_an_cung_tang', dict(phi=4.8, an=AN+.3))):
    ghi37(f'37_hv_{i}', hv(**k), 'trẻ', g, f'đổi: {k or "không"}; làm tròn lên {math.ceil(hv(**k)-1e-9)} trẻ')
t3 = (cd()-2*8*1.215)/con(); ghi37('37_hv_3_lop', t3, 'trẻ', g, 'dồn còn 3 lớp, bớt 2 giáo viên, còn 75 chỗ; thêm sau phương pháp')
for n in (50, 63, 70, 85): ghi37(f'37_lai_{n}', n*con()-cd(), 'triệu đồng/tháng', f'{n} trẻ nhân phần còn lại, trừ chi phí cố định', 'trước thuế')
for t in (0, .1, .2): ghi37(f'37_lai_70_thue_{int(t*100)}', max(70*con()-cd(), 0)*(1-t), 'triệu đồng/tháng', 'phép thử: thuế suất khác nhau, điểm hòa vốn không đổi')
ghi37('37_luong_tang_them', (cd(he=1.0734)-cd()), 'triệu đồng/tháng', 'mọi mức lương tăng 7,34%'); ghi37('37_luong_tang_moi_tre', (cd(he=1.0734)-cd())/70*1000, 'nghìn đồng/trẻ/tháng', 'chia cho 70 trẻ')
luoi = []; nang = {'phi': 0, 'si_so': 0}
for p, t, l in product((3, 4.5, 6), (0, 50, 100), (6.5, 8, 10)):
    b = hv(phi=p, thue=t, gv=l); luoi.append([p, t, l, round(b, 1), 'vượt 100 chỗ' if b > CHO else ''])
    ghi37(f'37_luoi_{p}_{t}_{l}'.replace('.', '-'), b, 'trẻ', g, f'thu {p}, thuê {t}, lương giáo viên {l} triệu')
    d_thue = .1*t; d_phi = .1*p*b; d_ss = .1*b*con(p); nang['phi'] += d_phi > d_thue; nang['si_so'] += d_ss > d_thue
bang('luoi_hoa_von.csv', ['thu_mot_tre_trieu', 'thue_trieu', 'luong_giao_vien_trieu', 'hoa_von_tre', 'ghi_chu', 'nguon', 'dia_chi'], [r+['giả định, xem phuong-phap.md', 'phuong-phap.md'] for r in luoi])
ghi37('37_luoi_vuot_cho', sum(r[3] > CHO for r in luoi), 'ô trên 27', 'số ô cần hơn 100 trẻ mới hòa vốn'); ghi37('37_luoi_phi_nang_hon_thue', nang['phi'], 'ô trên 27', 'số ô mà học phí giảm 10% hại hơn tiền thuê tăng 10%, tại điểm hòa vốn'); ghi37('37_luoi_si_so_nang_hon_thue', nang['si_so'], 'ô trên 27', 'số ô mà mất 10% trẻ hại hơn tiền thuê tăng 10%, tại điểm hòa vốn')
ghi('37_tre_moi_gv_tu', 1240000/102443, 'trẻ/giáo viên', '1,24 triệu trẻ chia 102.443 giáo viên', 'năm học 2025–2026'); ghi('37_tre_moi_gv_cong', 3670000/273938, 'trẻ/giáo viên', '3,67 triệu trẻ chia 273.938 giáo viên', 'năm học 2025–2026')
co('t9_26.txt', '3.127 cơ sở giáo dục (chiếm 20,9%), 1,24 triệu trẻ em (chiếm 25,3%) và 102.443 giáo viên', '3,67 triệu trẻ em (chiếm 74,7%) và 273.938 giáo viên')
bang('gia_dinh_truong.csv', ['muc', 'gia_tri', 'don_vi', 'nguon', 'dia_chi'], [['tiền thu một trẻ', 4.5, 'triệu/tháng', 'điểm giữa 3 triệu (Thanh Niên 2023) và 6 triệu (Thanh Niên 2024)', 'xem bang-chung.json'], ['tiền ăn', round(AN, 3), 'triệu/tháng', 'Thanh Niên 10/2024, 56.000 đồng/ngày x 22', 'xem bang-chung.json'], ['đồ dùng', DO, 'triệu/tháng', 'tự đặt', ''], ['thuê', 50, 'triệu/tháng', 'Thanh Niên 2/2020, đầu trên', 'xem bang-chung.json'], ['lương giáo viên', 8, 'triệu/tháng', 'tự đặt', ''], ['lương quản lý', 12, 'triệu/tháng', 'tự đặt', ''], ['lương người khác', 6.5, 'triệu/tháng', 'tự đặt', ''], ['điện nước, sửa chữa', KHAC, 'triệu/tháng', 'tự đặt', ''], ['bảo hiểm phần chủ', 21.5, '%', 'LuatVietnam 2026', 'xem bang-chung.json']])
json.dump(dict(phuong_phap_sha256=hashlib.sha256((G/'phuong-phap.md').read_bytes()).hexdigest(), so=so), open(G/'ket-qua.json', 'w'), ensure_ascii=False, indent=1)
for s in so:
    if '_luoi_' not in s['id'] or 'nang' in s['id'] or 'vuot' in s['id']: print(s['id'], s['gia_tri'], s['don_vi'])
for r in luoi: print(r)
