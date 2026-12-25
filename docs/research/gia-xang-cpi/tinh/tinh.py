"""Chạy một lệnh: dựng lại mọi con số từ các tệp dữ liệu vào ket-qua.json.
    PYTHONDONTWRITEBYTECODE=1 python3 -W ignore tinh.py"""
import sys, os, hashlib; sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from the3 import *
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
GOC_SHA = open(GOC + 'tinh/phuong-phap.sha256').read().split()[0]; assert sha(GOC + 'phuong-phap.md') == GOC_SHA, 'phuong-phap.md đã bị sửa'

bn = chay_1b(); chay_1a(); chay_1c(); chay_1d(); chay_1e(); bo_sung_brent(); chay_2(bn); chay_3(bn); kiem_F(); M = chay_4(); chay_5(M)

v = lambda i: gia(i)['gia_tri']; kc = lambda i: (gia(i)['khong_chac']['thap'], gia(i)['khong_chac']['cao'])
# ---------- Brent thẳng ra CPI cho người đọc ----------
for ten, w in (('2025', 3.59), ('12/2026', 4.53)):
    e, r = v(f'1B_e5_pct_{ten}'), v(f'1B_ron95_pct_{ten}'); x = (e + r) / 2; lo = min(kc(f'1B_e5_pct_{ten}')[0], kc(f'1B_ron95_pct_{ten}')[0]); hi = max(kc(f'1B_e5_pct_{ten}')[1], kc(f'1B_ron95_pct_{ten}')[1])
    ghi(f'6_brent10_cpi_{ten}', x * w / 100, 'điểm % CPI / +10% Brent', 'nhân: % giá xăng (1B) × quyền số; chỉ phần trực tiếp', 'điều kiện ' + ten, 1, lo * w / 100, hi * w / 100, 'khoảng 95% của 1B, quyền số coi như chắc', 3, 'kiem_cheo', gia_xang_pct=x, quyen_so=w)

# ---------- khoảng giữa các cách ----------
TT = []
def tom(id, cau, chinh, cach, don_vi, vi_sao='', the=2):
    g_ = {k: v(i) for k, i in cach.items()}; lo, hi = min(g_.values()), max(g_.values()); a, b = kc(chinh)
    TT.append(dict(id=id, the=the, cau=cau, don_vi=don_vi, so_chinh=v(chinh), id_chinh=chinh, tin_cay_95=[a, b], khoang_giua_cac_cach=[lo, hi], tung_cach={k: dict(id=cach[k], gia_tri=g_[k]) for k in cach}, lech_lan=round(hi / lo, 2) if lo > 0 else None, lech_qua_1_5_lan=bool(lo <= 0 or hi / lo > 1.5), vi_sao_lech=vi_sao))
for sp, t, nso in (('e5', 'xăng E5', 'xang'), ('ron95', 'xăng RON95', 'xang'), ('diesel', 'dầu diesel', 'diesel')):
    tom(f'Q1_{sp}', f'Brent +10% thì {t} tăng bao nhiêu %, ở giá và thuế bình quân 2025', f'1B_{sp}_pct_2025', {'1A công thức': f'1A_{sp}_pct_2025', '1B từng kỳ': f'1B_{sp}_pct_2025', '1C từng đợt': f'1C_{sp}_pct_2025', '1D theo tuần': f'1D_{sp}_pct_2025_tuan12', '1E theo tháng (Cục Thống kê)': f'1E_{nso}_pct'}, '% / +10% Brent',
        '1E dùng ít tháng hơn (47–49), chủ yếu từ 2021, và không quy được về điều kiện 2025.' + (' Với diesel, chênh lọc dầu tự nó lên xuống mạnh nên từng đợt và theo tuần cho số thấp hơn, còn 2026 cho số cao hơn hẳn.' if sp == 'diesel' else ''))
for sp, t in (('e5', 'xăng E5'), ('ron95', 'xăng RON95'), ('diesel', 'dầu diesel')):
    tom(f'Q2_{sp}', f'USD/VND +1% thì {t} tăng bao nhiêu %', f'2A_{sp}_pct_2025', {'2A công thức': f'2A_{sp}_pct_2025', '2B hồi quy tháng': f'2B_{sp}_chinh', '2C từng khoảng': f'2C_{sp}_trung_vi'}, '% / +1% USD/VND', 'Tỷ giá mỗi tháng chỉ đổi dưới 1%, Brent đổi khoảng 13%. Số liệu không đủ sức tách; chỉ công thức luật đỡ con số chính. 2B và 2C tính trên giá trước thuế.')
for sp, t in (('e5', 'xăng E5'), ('ron95', 'xăng RON95')):
    c = {f'3B {x}': f'3B_{x}_{sp}' for x in ('2023-01-01', '2025-07-01')}; c.update({f'3B {x}': f'3B_{x}_' + ('e5' if sp == 'e5' else 'e10') for x in ('2026-07-01', '2026-11-01')}); c['3D hồi quy chung'] = f'3D_hoiquy_{sp}_chinh'
    tom(f'Q3_{sp}', f'Thuế đổi thì giá {t} đổi được mấy phần so với phép tính luật (2026 dùng E10 thay RON95)', f'3D_hoiquy_{sp}_chinh', c, 'lần (1 = trọn)', 'Hai lần đổi thuế tiêu thụ đặc biệt 2026 cho 0,92–0,94, có vẻ vì một phần giá không nằm trong giá tính thuế (tự suy).')
tom('Q4_ngay', 'Xăng dầu +10% thì CPI cao thêm bao nhiêu điểm % ngay trong tháng', '4C_chinh_den_thang0', {'4A/4B quyền số rổ 2020–2025': '4A_2020_2025', '4A quyền số rổ mới (tóm tắt)': '4A_ro_moi_bao', '4B2 nhóm giao thông, 8/2020–10/2025': '4B2_8_2020_10_2025_gia_tran', '4B2 nhóm giao thông, từ 11/2025': '4B2_tu_11_2025_F', '4C hồi quy tháng': '4C_chinh_den_thang0', '4D chiếu cục bộ': '4D_thang0', '4E tháng biến động lớn': '4E_trung_vi_tat_ca'}, 'điểm % / +10% xăng dầu', 'Lệch do rổ hàng đổi: quyền số xăng dầu 3,59% ở rổ cũ, khoảng 4,5% ở rổ mới.', 3)
tom('Q4_3thang', 'Xăng dầu +10% thì CPI cao thêm bao nhiêu điểm %, cộng dồn sau 3 tháng', '4C_chinh_3thang', {'4C hồi quy tháng': '4C_chinh_3thang', '4D chiếu cục bộ': '4D_thang3', '4F biến công cụ (ECB)': '4F_ecb_2026-10', '4F biến công cụ (INSEE)': '4F_insee_2026-10'}, 'điểm % / +10% xăng dầu', '4D chia cho phần xăng dầu còn giữ được sau 3 tháng nên nhiễu hơn; 4F chỉ dùng phần xăng dầu do Brent và thuế đẩy. Khoảng tin cậy của ba cách chồng lên nhau gần hết.', 3)
TT[-1]['luu_y'] = 'Tổng 3 tháng dựa nhiều vào các năm biến động lớn. Chỉ lấy từ 8/2020 thì còn ' + f"{v('4C_vung_tu_8_2020'):.2f}" + ' và khoảng 95% chứa 0; bỏ 2020, 2022, 2026 thì còn ' + f"{v('4C_vung_bo2020_2022_2026'):.2f}" + ', khoảng 95% cũng chứa 0. Phần ngay trong tháng vững hơn nhiều (từ ' + f"{min(gia(i)['ngay_trong_thang'] for i in [k['id'] for k in KQ if k['id'].startswith('4C_vung_')]):.2f}" + ' tới ' + f"{max(gia(i)['ngay_trong_thang'] for i in [k['id'] for k in KQ if k['id'].startswith('4C_vung_')]):.2f}" + ').'
for d_, t in (('tang', 'CPI so cùng kỳ tăng từ 12/2025 tới đỉnh tháng 5/2026'), ('giam_tu_dinh', 'giảm từ đỉnh tới 11/2026'), ('giam_thang11', 'giảm riêng tháng 11/2026')):
    gia(f'5_{d_}_truc_tiep_w453')['khong_chac'].update(thap=min(v(f'5_{d_}_truc_tiep_w{q}') for q in ('359', '453', 'suy_giao_thong')), cao=max(v(f'5_{d_}_truc_tiep_w{q}') for q in ('359', '453', 'suy_giao_thong')), kieu='ba quyền số')
    TT.append(dict(id=f'Q5_{d_}', the=3, cau=f'Xăng dầu giải thích bao nhiêu trong mức {t}', don_vi='điểm %', that=v(f'5_{d_}_that'), so_chinh=v(f'5_{d_}_truc_tiep_w453'), id_chinh=f'5_{d_}_truc_tiep_w453', khoang_ba_quyen_so=list(kc(f'5_{d_}_truc_tiep_w453')), ti_le=[gia(f'5_{d_}_truc_tiep_w{q}')['ti_le'] for q in ('359', '453', 'suy_giao_thong')], dung_tep_goc_cong_thang=v(f'5_{d_}_cong_thang_w453'), ca_vong_hai=v(f'5_{d_}_ca_vong_hai'), ca_vong_hai_95=list(kc(f'5_{d_}_ca_vong_hai')), con_lai=gia(f'5_{d_}_truc_tiep_w453')['con_lai'], nhom_khac={gn: v(f'5_{d_}_nhom_{gn}') for gn in TEN_N}))

# ---------- đậu hay hỏng, theo mục 10 của phuong-phap.md ----------
DH = []
def dh(qh, dieu, dung, bang_chung, ket): DH.append(dict(quan_he=qh, quy_tac_ghi_truoc=dieu, xay_ra=bool(dung), bang_chung=bang_chung, ket_luan=ket))
for sp in ('e5', 'ron95', 'diesel'):
    q = gia(f'1D_{sp}_gia_tuan_sau'); s = [gia(f'1B_{sp}_gia_sach_{n}ngay') for n in (7, 14)]
    dh('Brent → ' + sp, 'hỏng nếu Brent tuần sau "giải thích" giá hôm nay (p<0,05 và hơn 1/5 tác động thật)', any(z['p'] < .05 and abs(z['ti_le_so_voi_that']) > .2 for z in [q] + s), {z['id']: [z['p'], z['ti_le_so_voi_that']] for z in [q] + s}, 'đậu' + (', nhưng Brent 14 ngày sau có p<0,05 với cỡ nhỏ: nêu ra' if s[1]['p'] < .05 else ''))
    q = gia(f'1B_{sp}_ngoaimau_rmse'); dh('Brent → ' + sp, 'hỏng nếu đoán ngoài mẫu 2026 kém câu "giá không đổi"', q['ti_so'] >= 1, {'ti_so': q['ti_so'], 'cong_don_that': q['cong_don_that'], 'cong_don_doan': q['cong_don_doan']}, 'đậu, nhưng đoán thiếu mức tăng cộng dồn')
    n0 = [i for i in (f'1B_{sp}_tong', f'1D_{sp}_chinh_tuan12', '1E_xang_chinh' if sp != 'diesel' else '1E_diesel_chinh') if kc(i)[0] <= 0]; dh('Brent → ' + sp, 'sai nếu khoảng 95% chứa 0 ở từ hai cách', len(n0) >= 2, n0, 'quan hệ đứng')
    z = gia(f'1C_{sp}_trung_vi_tat_ca'); dh('Brent → ' + sp, 'sai nếu giá trước thuế đi ngược Brent ở quá 1/3 số đợt', z['so_dot_nguoc_chieu'] > z['n'] / 3, {'nguoc': z['so_dot_nguoc_chieu'], 'so_dot': z['n']}, 'quan hệ đứng')
    q = gia(f'2B_{sp}_chinh'); dh('USD/VND → ' + sp, 'hỏng nếu mức nhỏ nhất phát hiện được lớn hơn con số của công thức', q['muc_nho_nhat_phat_hien'] > q['muc_theo_cong_thuc'], {'phat_hien_tu': q['muc_nho_nhat_phat_hien'], 'cong_thuc': q['muc_theo_cong_thuc']}, 'PHÉP ĐO HỎNG: chỉ có luật đỡ, không có số liệu đỡ')
    dh('USD/VND → ' + sp, 'sai nếu khoảng 95% nằm dưới 0', kc(f'2B_{sp}_chinh')[1] < 0, kc(f'2B_{sp}_chinh'), 'chưa bị bác')
tl = {i['id']: i['gia_tri'] for i in KQ if re.fullmatch(r'3B_(2023-01-01|2025-07-01|2026-07-01|2026-11-01)_(e5|ron95|e10|diesel)', i['id']) and i['gia_tri'] is not None}
dh('Thuế → giá bán lẻ', 'sai nếu tỷ lệ truyền dưới 0,5 ở từ hai kỳ chỉ đổi thuế', sum(x < .5 for x in tl.values()) >= 2, tl, 'quan hệ đứng'); dh('Thuế → giá bán lẻ', 'hỏng nếu kỳ đổi thuế trùng kỳ thường và không tách được', True, ['2019-01-01', '2026-03-26'], 'hai kỳ này không dùng làm bằng chứng')
q = [gia('4_gia_F_thang_sau_2026-11'), gia('4_gia_F_thang_sau_2025-12')]; dh('Xăng dầu → CPI', 'hỏng nếu xăng dầu tháng sau "giải thích" CPI tháng này', any(z['p'] < .05 for z in q), {z['id']: z['p'] for z in q}, 'đậu')
q = [gia('4_nhom_giao_duc'), gia('4_nhom_buu_chinh_vien_thong')]; dh('Xăng dầu → CPI', 'hỏng nếu nhóm giáo dục hay viễn thông nhúc nhích ngay', any(z['p'] < .05 for z in q), {z['id']: [z['gia_tri'], z['p']] for z in q}, 'đậu; riêng giáo dục ở sát ngưỡng và ngược dấu'); q = gia('4_nhom_giao_thong'); dh('Xăng dầu → CPI', 'hỏng nếu nhóm giao thông không nhúc nhích', q['p'] >= .05, {'gia_tri': q['gia_tri'], 'p': q['p']}, 'đậu')
nh = [i for i in ('4C_chinh_3thang', '4D_thang3', '4F_ecb_2026-10') if kc(i)[1] < .359]; dh('Xăng dầu → CPI', 'sai nếu cộng 3 tháng ≤ 0, hoặc khoảng 95% nằm hẳn dưới quyền số ở từ hai cách', v('4C_chinh_3thang') <= 0 or len(nh) >= 2, nh, 'quan hệ đứng')
q = gia('4V2_khong_xang_w359_2026-11_tre3'); dh('Vòng hai', 'khoảng 95% chứa 0 thì nói "chưa thấy rõ"', kc(q['id'])[0] < 0 < kc(q['id'])[1], {'khoang': kc(q['id']), 'nho_nhat_phat_hien': q['muc_nho_nhat_phat_hien']}, 'chưa thấy rõ; vòng hai nhỏ hơn khoảng 0,3 điểm thì số liệu không đủ sức thấy')

# ---------- giấu mức giá Finhay ----------
for k in KQ:
    if '12/2026' in k['id'] and k['quan_he'] in ('brent', 'kiem_cheo') and k['id'][:2] in ('1A', '1B', '1C', '6_'):
        f = (lambda x: None if x is None else 50 * round(x / 50)) if k['don_vi'].startswith('đồng/lít') else (lambda x, n=2 if k['id'][0] == '6' else 1: None if x is None else round(x, n))
        k['gia_tri'] = f(k['gia_tri']); k['khong_chac'].update(thap=f(k['khong_chac']['thap']), cao=f(k['khong_chac']['cao'])); k['dung_finhay'] = True
        if 'gia_xang_pct' in k: k['gia_xang_pct'] = round(k['gia_xang_pct'], 1)
        k['ghi_chu'] = (k['ghi_chu'] + ' Quy đổi bằng Brent kỳ hạn của Finhay; đã làm tròn, không ghi mức giá.').strip()

# ---------- lời giải thích cho các số mà thẻ dẫn từ trường phụ (thêm 25/12/2026, không đổi số nào) ----------
def chu(i, c): gia(i)['ghi_chu'] = (gia(i)['ghi_chu'] + ' ' + c).strip()
so_ = lambda x, n=0: f'{x:,.{n}f}'.replace(',', '\0').replace('.', ',').replace('\0', '.')
for sp, t in (('e5', 'E5'), ('ron95', 'RON95'), ('diesel', 'diesel')): q = gia(f'1B_{sp}_ngoaimau_rmse'); chu(q['id'], f"Cộng dồn từ 1/1 tới 4/6/2026, giá {t} trước thuế tăng {so_(q['cong_don_that'])} đồng/lít; quy luật tới cuối 2025 chỉ đoán được {so_(q['cong_don_doan'])}.")
q = gia('1C_e5_trung_vi_tat_ca'); chu(q['id'], f"Số đợt giá E5 trước thuế đi ngược Brent: {q['so_dot_nguoc_chieu']} trên {q['n']}.")
q = gia('1D_e5_nhip7_tuan1'); chu(q['id'], f"Sau sáu tuần là {so_(gia('1D_e5_nhip7_tuan6')['gia_tri'], 2)}.")
q = gia('4V2_khong_xang_w359_2026-11_tre3'); chu(q['id'], f"Mức nhỏ nhất phép đo này thấy được: khoảng {so_(q['muc_nho_nhat_phat_hien'], 2)}.")
q = gia('4_nhom_an_uong'); chu(q['id'], f"Cộng dồn ba tháng sau: {so_(q['sau_3_thang'], 2)} (p = {so_(q['p_3_thang'], 2)}).")
for i in ('3B_2026-07-01_e5', '3B_2026-07-01_e10', '3B_2026-07-01_ron95'):
    if any(k['id'] == i for k in KQ) and 'chỉ thấy ở tóm tắt' in gia(i)['ghi_chu']: gia(i)['ghi_chu'] = 'Thông báo gốc đã mở (x53): E5 +1.426, E10 +1.287 đồng/lít.'
gia('3B_2026-07-01_diesel')['ghi_chu'] = 'Thông báo gốc đã mở (x53): diesel giữ nguyên 21.866 đồng/lít.'
chu('5_giam_thang11_truc_tiep_w453', f"Đầu cao của khoảng ({so_(-gia('5_giam_thang11_truc_tiep_w453')['khong_chac']['thap'], 2)}) vượt cả nhóm giao thông ({so_(-gia('5_giam_thang11_nhom_giao_thong')['gia_tri'], 2)}, 5_giam_thang11_nhom_giao_thong), nên bài lấy mức của cả nhóm làm trần.")
chu('5_tang_truc_tiep_w453', f"Cả nhóm giao thông, gồm mọi xăng dầu cộng vé xe, sửa chữa: {so_(gia('5_tang_nhom_giao_thong')['gia_tri'], 2)} (5_tang_nhom_giao_thong).")
chu('3B_2026-11-01_e5', 'Giá trước kỳ này trong bộ số là 26.030, thông báo gốc ghi 26.027, tức giảm 1.804 đồng (x54); tỷ lệ vẫn là 0,94.')

vao = ['bang-chung.json', 'van-ban/xdcs_premium.txt', 'van-ban/lvn_bangia_chuoi.txt', 'tai-ve/xdcs/moi/capbach_2026.txt', 'tai-ve/moit/moit_2412.txt', 'tai-ve/moit/moit_2910.txt', 'tai-ve/moit/moit_3110.txt'] + ['du-lieu/' + f for f in sorted(os.listdir(DL)) if f.endswith('.csv')]
ra = dict(phuong_phap_sha256=GOC_SHA, phuong_phap_viet_luc=open(GOC + 'tinh/phuong-phap.gio').read().strip(), ghi_them_sha256=sha(GOC + 'phuong-phap-ghi-them.md'), chi_tren_may_tam=True,
    ma={f: sha(GOC + 'tinh/' + f) for f in ('chung.py', 'the2.py', 'the2b.py', 'the3.py', 'tinh.py')}, du_lieu_vao={f: sha(GOC + f) for f in vao}, so_muc=len(KQ), tom_tat=TT, dau_hay_hong=DH, so=KQ)
def sach(x):
    if isinstance(x, dict): return {str(k): sach(y) for k, y in x.items()}
    if isinstance(x, (list, tuple)): return [sach(y) for y in x]
    if isinstance(x, (np.floating, float)): return None if not np.isfinite(x) else float(x)
    if isinstance(x, np.integer): return int(x)
    if isinstance(x, np.bool_): return bool(x)
    return x
json.dump(sach(ra), open(GOC + 'ket-qua.json', 'w'), ensure_ascii=False, indent=1); print(len(KQ), 'số,', len(TT), 'tóm tắt,', len(DH), 'phép xét ->', GOC + 'ket-qua.json')
