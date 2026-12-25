"""Ghi bang-chung.json, kiểm từng câu trích có trong văn bản."""
import json, re, unicodedata
from pathlib import Path
B = Path(__file__).resolve().parents[1]; nz = lambda t: re.sub(r'\s+', ' ', unicodedata.normalize('NFC', t)).strip()
U = {}
for l in open(B/'tai/dia-chi.tsv'):
    p = l.rstrip('\n').split('\t')
    if len(p) >= 2: U[p[0]] = p[1]
for g in ('tq', 'gdp', 'xuatkhau'):
    f = B.parent/g/'bang-chung.json'
    if f.exists():
        for r in json.load(open(f)): U.setdefault(Path(r['tep_van_ban'] or 'x').stem, r['dia_chi'])
for r in json.load(open(B.parents[1]/'gop/kho/docs/research/xuat-khau-my/bang-chung.json')): U.setdefault(Path(r['tep_van_ban'] or 'x').stem, r['dia_chi'])
U['nso_t9_26'] = 'https://www.nso.gov.vn/wp-content/uploads/2026/10/1_1.Loi-van-9.2026-02.10-19h30.docx'; U['T11'] = 'https://www.nso.gov.vn/wp-content/uploads/2026/12/01-Loi-van-T11.2026-02.12-final.docx'; U['fr_11002_trich'] = 'https://www.federalregister.gov/api/v1/documents.json?conditions[term]=semiconductors&conditions[type][]=PRESDOCU (tài liệu 2026-01052)'
C, TN, S = 'Cục Thống kê', 'Báo Thanh Niên', 'số thống kê'
R = [
 # thẻ 30
 ('T11', 'Mười một tháng 2026 xuất khẩu 564,68 tỷ USD, tăng 31,0%', 'kim ngạch xuất khẩu hàng hóa đạt 564,68 tỷ USD, tăng 31,0% so với cùng kỳ năm trước', '1–11/2026', S, C, 'riêng hàng điện tử'),
 ('T11', 'Mười một tháng 2026 xuất khẩu điện tử, máy tính và linh kiện 178,416 tỷ USD', '178.416', '1–11/2026', S+', một ô trong bảng trị giá xuất khẩu', C, 'lượng hàng, phần giữ lại'),
 ('T11', 'Mười một tháng 2026 xuất khẩu điện thoại và linh kiện 62,429 tỷ USD', '62.429', '1–11/2026', S+', một ô trong bảng trị giá xuất khẩu', C, 'lượng hàng, phần giữ lại'),
 ('T11', 'Doanh nghiệp vốn nước ngoài chiếm 81,6% tổng xuất khẩu, tăng 37,3%', 'khu vực có vốn đầu tư nước ngoài (kể cả dầu thô) đạt 461,02 tỷ USD, tăng 37,3%, chiếm 81,6%', '1–11/2026', S, C, 'riêng ngành điện tử'),
 ('T11', 'Sản lượng máy tính bảng tăng 36,9%, máy tính xách tay tăng 27,4%', 'Máy tính bảng tăng 36,9%; máy tính xách tay tăng 27,4%', '1–11/2026', S, C, 'nguyên nhân'),
 ('tn_1204', 'Điện tử xuất 178,4 tỷ USD, nhập 243,6 tỷ USD', 'Nhóm điện tử, máy tính và linh kiện xuất khẩu 178,4 tỉ USD nhưng nhập khẩu 243,6 tỉ USD, nghĩa là cứ 100 USD hàng điện tử xuất đi, cả nước nhập về khoảng 136 USD', '1–11/2026', 'báo dẫn số thống kê', C+' (qua Thanh Niên)', 'phần nhập để dùng trong nước là bao nhiêu'),
 ('nso_ky', 'Doanh nghiệp vốn nước ngoài chiếm 96,3% xuất khẩu điện tử, máy tính năm 2024', 'FDI chiếm tới 96,3% tổng kim ngạch xuất khẩu của mặt hàng này trong năm 2024', '2024', 'sách phân tích của cơ quan thống kê', C, 'phần giá trị giữ lại'),
 ('nso_ky', 'Doanh nghiệp vốn nước ngoài chiếm 99,7% xuất khẩu điện thoại năm 2024', 'chiếm tới 99,7% tổng kim ngạch xuất khẩu mặt hàng điện thoại của cả nước', '2024', 'sách phân tích của cơ quan thống kê', C, 'phần giá trị giữ lại'),
 ('nso_ky', 'Doanh nghiệp trong nước chủ yếu gia công đơn giản, phụ trợ', 'doanh nghiệp trong nước chủ yếu tham gia ở các khâu gia công đơn giản hoặc cung ứng dịch vụ phụ trợ', '2024', 'nhận định của cơ quan thống kê', C, 'tỷ lệ nội địa hóa bằng số'),
 ('f_ai', 'Nhu cầu hàng AI của Mỹ làm xuất khẩu của Việt Nam tăng mạnh', 'for AI-related products has driven a sharp increase in exports from several export-oriented economies, notably Taiwan, Mexico, and Vietnam', '2023–2025', 'lấy từ xuat-khau-my/e26; phân tích dữ liệu thương mại', 'Fed (nhân viên)', 'tác động tách khỏi chuyện chuyển nguồn hàng'),
 ('f_ai', 'Hàng AI của Việt Nam tăng ở cả nơi khác ngoài Mỹ', "Vietnam's export growth is more broad-based, with sizable increases to both the U.S. and other foreign markets in the first half of 2025", 'nửa đầu 2025', 'lấy từ xuat-khau-my/e27; phân tích dữ liệu thương mại', 'Fed (nhân viên)', 'năm 2026'),
 ('imf_cr24306', 'IMF: chu kỳ công nghệ đẩy xuất khẩu điện tử Việt Nam', 'including in the tech cycle that boosted electronics exports', '2024', 'báo cáo thường niên của IMF', 'IMF', 'mức độ'),
 ('imf_cr24306', 'IMF: xuất khẩu dựa vào vốn nước ngoài là trụ cột tăng trưởng', 'The FDI-based exports have been, and are expected to remain, a key pillar of the growth strategy', '2024', 'báo cáo thường niên của IMF', 'IMF', 'riêng ngành điện tử'),
 ('fr_11002_trich', 'Mỹ áp ngay thuế 25% với một số chip tính toán cao cấp từ tháng 1/2026', 'it is necessary and appropriate to impose an immediate 25 percent ad valorem duty rate on the import of certain advanced computing chips and certain derivative products', '14/1/2026', 'trích đoạn văn bản do Công báo Mỹ cung cấp; bản đầy đủ bị chặn', 'Nhà Trắng (Tuyên bố tổng thống về chip, số tài liệu 2026-01052)', 'thuế rộng với mọi chip'),
 ('fr_11002_trich', 'Thuế này không áp dụng khi chip nhập để xây hạ tầng công nghệ ở Mỹ', 'such tariff would not apply when the chips are imported to support the buildout of the United States technology supply chain', '14/1/2026', 'trích đoạn văn bản do Công báo Mỹ cung cấp', 'Nhà Trắng (Tuyên bố tổng thống về chip, số tài liệu 2026-01052)', 'danh sách miễn chi tiết'),
 ('fr_11002_trich', 'Giai đoạn hai, thuế rộng hơn với chip, mới là khuyến nghị', 'In the second phase—after trade negotiations have concluded—the Secretary recommended broader tariffs on semiconductors', '14/1/2026', 'trích đoạn văn bản do Công báo Mỹ cung cấp', 'Nhà Trắng (Tuyên bố tổng thống về chip, số tài liệu 2026-01052)', 'giai đoạn hai đã được quyết'),
 ('tn_mychip', 'Tháng 8/2026 báo đưa tin Mỹ xem xét đánh thuế cả thiết bị có chip; chưa có kế hoạch rõ ràng', 'ở thời điểm hiện tại vẫn chưa có kế hoạch rõ ràng nào được chính quyền Mỹ công bố', '8/2026', 'báo dẫn trang công nghệ', 'PhoneArena (qua Thanh Niên)', 'quyết định nào đã ký'),
 ('vnfrn', 'Đề xuất, chưa phải quyết định: thuế thêm tới 35% với hàng Việt Nam', 'tariffs of up to 35 percent, net of existing', 'đề xuất, 11–12/2026', 'lấy từ xuat-khau-my/e11', 'USTR', 'mức cuối cùng'),
 ('vnfrn', 'Điều trần từ 25/1/2027', 'January 25, 2027: The Section 301 Committee will convene public hearings', 'đề xuất', 'lấy từ xuat-khau-my/e14', 'USTR', 'ngày quyết định'),
 ('vnfrn_phu_luc', 'Danh sách đề xuất miễn có điện thoại thông minh', '8517.13.00 Smartphones for cellular networks', 'đề xuất', 'lấy từ xuat-khau-my/e41', 'USTR', 'danh sách cuối cùng'),
 ('vnfrn_phu_luc', 'Danh sách đề xuất miễn có máy tính xách tay', '8471.30.01 Portable automatic data processing machines, not over 10 kg', 'đề xuất', 'lấy từ xuat-khau-my/e39', 'USTR', 'danh sách cuối cùng'),
 ('tn_lg', 'Tỷ lệ nội địa hóa ngành điện tử chỉ khoảng 5–10%', 'ngành vẫn chủ yếu ở khâu lắp ráp, với tỷ lệ nội địa hóa chỉ khoảng 5 - 10%', '2026', 'báo cáo của công ty tuyển dụng, không nói cách đo', 'Navigos Search (qua Thanh Niên)', 'giá trị gia tăng thật'),
 ('tn_lg', '82% trong 22 doanh nghiệp điện tử được hỏi định tuyển thêm', '82% doanh nghiệp được khảo sát có kế hoạch mở rộng nhân sự trong 12 tháng tới', '7–9/2026', 'khảo sát nhỏ, 22 doanh nghiệp', 'Navigos Search (qua Thanh Niên)', 'cả ngành'),
 ('tn_ram', 'Samsung: chip nhớ còn thiếu trong năm tới', 'nguồn cung sẽ tiếp tục thiếu hụt trong năm tới và kéo dài sang năm sau', '7–8/2026', 'báo thuật họp báo cáo quý', 'Samsung (qua Thanh Niên)', 'giá chip sẽ ra sao'),
 ('tn_a', 'Giá chip nhớ tăng có thể làm giá điện thoại tăng và nhu cầu giảm', 'việc tăng giá bộ nhớ sẽ dẫn đến giá bán lẻ smartphone tăng, từ đó làm giảm nhu cầu của người tiêu dùng', 'cuối 2026', 'báo dẫn báo Hàn Quốc', 'SEDaily (qua Thanh Niên)', 'mức giảm'),
 # thẻ 31
 ('T11', 'Mười một tháng 2026 thép thanh, thép góc tăng 23,3%', 'thép thanh, thép góc tăng 23,3%', '1–11/2026', S, C, 'giá bán'),
 ('T11', 'Sản xuất kim loại tăng 26,3%', 'Sản xuất kim loại tăng 26,3%', '1–11/2026', S, C, 'bán trong nước hay xuất'),
 ('T11', 'Vốn đầu tư từ ngân sách 913,7 nghìn tỷ đồng, tăng 20,1%, bằng 77,4% kế hoạch', 'ước đạt 913,7 nghìn tỷ đồng, bằng 77,4% kế hoạch năm và tăng 20,1% so với cùng kỳ năm trước', '1–11/2026', S, C, 'phần chi cho xây dựng'),
 ('T11', 'Bán lẻ gỗ và vật liệu xây dựng tăng 19,3%', 'gỗ và vật liệu xây dựng tăng 19,3%', '1–11/2026', S, C, 'giá hay lượng'),
 ('nso_t9_26', 'Ngành xây dựng chín tháng 2026 tăng 12,22%', 'ngành xây dựng tăng 12,22%', '1–9/2026', S, C, 'lượng thép dùng'),
 ('nso_t9_26', 'Số xây dựng quý 2/2026 được sửa tăng sau khi cập nhật khối lượng thật từ dự án hạ tầng và bất động sản', 'ngành xây dựng tăng đáng kể nhờ bổ sung khối lượng thi công thực tế từ các dự án hạ tầng và bất động sản', '2026', 'chú thích số 6 trong báo cáo', C, 'nguyên nhân cả năm xây dựng tăng, phần của từng loại dự án'),
 ('tn_hp9t', 'Hòa Phát quý 3/2026: thép xây dựng và thép cuộn chất lượng cao hơn 1,3 triệu tấn, tăng 26%', 'sản lượng bán hàng thép xây dựng và thép cuộn chất lượng cao đạt hơn 1,3 triệu tấn, tăng 2% so với quý 2 và tăng 26% so với cùng kỳ năm trước', 'quý 3/2026', 'số công ty công bố', 'Hòa Phát (qua Thanh Niên)', 'cả ngành'),
 ('tn_hp9t', 'Hòa Phát quý 3/2026: thép cuộn cán nóng trên 2 triệu tấn, tăng 64%', 'đạt trên 2 triệu tấn trong quý 3, tăng 8% so với quý 2 và 64% so với cùng kỳ năm trước', 'quý 3/2026', 'số công ty công bố', 'Hòa Phát (qua Thanh Niên)', 'do thuế hay do nhà máy mới'),
 ('tn_gia21', 'Thép cuộn trong nước từ khoảng 12.000 lên hơn 18.000 đồng/kg trong nửa đầu 2021', 'vào cuối năm 2020 chỉ khoảng 12.000 đồng/kg thì nay đã tăng lên hơn 18.000 đồng/kg', '6/2021', 'báo ghi giá', TN, 'nguyên nhân'),
 ('tn_gia21', 'Giá quặng sắt giao ngay 206,5 USD/tấn đầu tháng 6/2021', 'giá quặng sắt giao ngay với hàm lượng sắt 62% Fe đã tăng 6 USD lên 206,5 USD/tấn', '6/2021', 'báo dẫn Bộ Công Thương', 'Bộ Công Thương (qua Thanh Niên)', 'giá hiện nay'),
 ('tn_gia21', 'Thép chiếm 12–15% giá trị công trình; thép đổi 10% thì công trình đổi khoảng 1%', 'tỷ trọng chi phí thép xây dựng chiếm từ 12 - 15% trong tổng giá trị công trình. Nếu giá thép biến động 10%, giá công trình tăng thêm 1%', '2021', 'nhà thầu ước', 'nhà thầu (qua Thanh Niên)', 'từng ngôi nhà'),
 ('tn_gia21', 'Một nhà thầu khác: thép 10–12% giá trị công trình dân dụng', 'nếu công trình dân dụng thì giá trị sắt thép chỉ chiếm khoảng 10 - 12% giá trị công trình', '2021', 'nhà thầu ước', 'nhà thầu Đông Nam (qua Thanh Niên)', 'từng ngôi nhà'),
 ('tn_giam23', 'Năm 2023 thép giảm mà giá xây nhà gần như không đổi', 'nhà ở dân dụng hầu như không thay đổi so với 1 năm trước đây', '5/2023', 'báo hỏi nhà thầu', TN, 'cả nước'),
 ('tn_giam23', 'Vật tư phần thô khoảng 30% tổng chi phí nhà', 'vật tư phần thô như sắt thép, xi măng, gạch cát nói chung chiếm 30% tổng chi phí', '5/2023', 'nhà thầu ước', 'nhà thầu Đông Nam (qua Thanh Niên)', 'từng ngôi nhà'),
 ('tn_0406', 'Tới 31/3/2026 xi măng tăng 7,2%, thép 2,2%, cát đá gạch 13,5–23,3% (so với tháng 2)', 'giá xi măng đã tăng khoảng 7,2%; thép tăng 2,2%; gạch lát khoảng 4,8%; các vật liệu cát, đá, gạch xây tăng khoảng 13,5 - 23,3%', '3/2026', 'cơ quan quản lý ước', 'Bộ Xây dựng (qua Thanh Niên)', 'sau tháng 3'),
 ('tn_0406', 'Giá nhiên liệu đẩy giá thành và chi phí chở vật liệu xây dựng', 'tạo áp lực dây chuyền lên giá thành sản xuất và chi phí vận chuyển của hầu hết các loại vật liệu xây dựng', '3/2026', 'nhận định của cơ quan quản lý', 'Bộ Xây dựng (qua Thanh Niên)', 'mức độ'),
 ('tn_0326', 'Chủ thầu: vật liệu tăng 10–20% thì đơn giá xây tăng 4–5%', 'thông thường giá vật liệu tăng 10 - 20% thì đơn giá xây dựng sẽ tăng thêm 4 - 5%', '3/2026', 'một chủ thầu nói', 'chủ thầu (qua Thanh Niên)', 'cả nước'),
 ('tn_0326', 'Hợp đồng nên ghi rõ khi giá đổi thì chia thế nào', 'Trong hợp đồng mà có điều khoản biến động giá dưới 10% được điều chỉnh thì chủ nhà và chủ thầu cùng chia sẻ với nhau', '3/2026', 'một chủ thầu nói', 'chủ thầu (qua Thanh Niên)', 'giá trị pháp lý của từng hợp đồng'),
 ('tn_0811', 'TP.HCM thiếu cát, đá; nguy cơ thiếu cuối 2026', 'Nguồn cung cát, đá, đất san lấp đang thấp hơn đáng kể so với nhu cầu', '8/2026', 'báo dẫn sở', 'Sở Nông nghiệp và Môi trường TP.HCM (qua Thanh Niên)', 'nơi khác'),
 ('moit_1959', 'Thuế chống bán phá giá thép cán nóng Trung Quốc hiệu lực 6/7/2025', 'Quyết định số 1959/QĐ-BCT có hiệu lực từ ngày 6/7/2025', 'có hiệu lực', 'lấy từ trung-quoc-viet-nam/c34', 'Bộ Công Thương', 'thép xây dựng'),
 ('lvn_1959', 'Mức thuế phần lớn 27,83%', 'Mức thuế chống bán phá giá chính thức đối với hầu hết các sản phẩm thép cán nóng nhập từ Trung Quốc là 27,83%', 'có hiệu lực', 'lấy từ trung-quoc-viet-nam/c35', 'LuatVietnam', 'thép xây dựng'),
 ('moit_1917', 'Tháng 7/2026 áp dụng biện pháp chống né thuế', 'Ngày 28 tháng 7 năm 2026, Bộ Công Thương ban hành Quyết định số 1917/QĐ-BCT về việc áp dụng biện pháp chống lẩn tránh biện pháp phòng vệ thương mại chính thức', 'đã ban hành', 'lấy từ trung-quoc-viet-nam/c37', 'Bộ Công Thương', 'thép xây dựng'),
 ('moit_thep', 'EU áp thuế chống bán phá giá thép cán nguội của Việt Nam và bốn nơi khác từ 17/11/2026', 'Thổ Nhĩ Kỳ và Việt Nam. Quy định được công bố trên Công báo EU ngày 16/11/2026 và có hiệu lực từ ngày 17/11/2026', 'có hiệu lực', 'thông tin của cơ quan quản lý', 'Bộ Công Thương', 'mức thuế với Việt Nam'),
 ('moit_thep', 'Đang điều tra thanh thép dự ứng lực Trung Quốc', 'về việc điều tra áp dụng biện pháp chống bán phá giá (CBPG) đối với một số sản phẩm thanh thép dự ứng lực có xuất xứ từ Cộng hòa Nhân dân Trung Hoa', 'mới điều tra', 'thông tin của cơ quan quản lý', 'Bộ Công Thương', 'có thuế'),
 ('tn_0401', 'Giữa tháng 3/2026 thép xây dựng tăng 350.000–600.000 đồng/tấn so với đầu năm', 'thép xây dựng tăng khoảng 350.000 - 600.000 đồng/tấn', '3/2026', 'báo ghi giá, bài có quảng bá dự án', TN, 'cuối 2026'),
]
TT = [('Tháng 12/2026 thép xây dựng trong nước khoảng 14–15,5 triệu đồng/tấn, vài lần tăng 100.000–200.000 đồng/tấn', 'https://baoxaydung.vn/nhieu-doanh-nghiep-thep-tang-gia-ban-cao-nhat-them-300000-dong-tan-192261216140350447.htm', '12/2026', 'Báo Xây dựng')]
o = []; loi = []
for i, (f, k, t, gd, c, g, ko) in enumerate(R, 1):
    s = nz((B/f'van-ban/{f}.txt').read_text(errors='replace')); t = nz(t)
    if t not in s:
        j = s.lower().find(t.lower())
        if j >= 0: t = s[j:j+len(t)]
        else: loi.append((f'e{i:02d}', f, t[:60]))
    if f not in U: loi.append(('thiếu địa chỉ', f))
    nuoc = 'Mỹ' if f in ('fr_11002_trich', 'tn_mychip', 'vnfrn', 'vnfrn_phu_luc') else 'Hàn Quốc' if f in ('tn_ram', 'tn_a') else 'Việt Nam'
    o.append(dict(id=f'e{i:02d}', khang_dinh=k, trich_nguyen_van=t, dia_chi=U.get(f, ''), ngay_lay='2026-12-25', nuoc=nuoc, giai_doan=gd, cach_lam=c, nguon_goc=g, trang_thai='da_mo_nguon', khong_chung_minh=ko, tep_van_ban=f'van-ban/{f}.txt'))
for k, u, gd, g in TT: o.append(dict(id=f'e{len(o)+1:02d}', khang_dinh=k, trich_nguyen_van='', dia_chi=u, ngay_lay='2026-12-25', nuoc='Việt Nam', giai_doan=gd, cach_lam='chỉ thấy tóm tắt của máy tìm kiếm, trang bị chặn', nguon_goc=g, trang_thai='chi_thay_tom_tat', khong_chung_minh='giá thật ở cửa hàng', tep_van_ban=''))
json.dump(o, open(B/'bang-chung.json', 'w'), ensure_ascii=False, indent=1); print('LỖI', loi)
for r in o: print(r['id'], r['khang_dinh'][:75], '|', r['dia_chi'][:60])
