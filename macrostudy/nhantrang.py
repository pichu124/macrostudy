"""Tên và lời ngắn dùng trên trang đọc. Thêm thẻ, thêm chuỗi số hay nguồn thì thêm ở đây."""

# (nhóm, [(mã thẻ, chỗ trên trang, tên ngắn, câu ngắn nhất)])
NHOM_THE = [
    (
        "Giá cả",
        [
            (
                "gia-brent",
                "the-dau",
                "Giá dầu thế giới",
                "Mất dầu thật, nhiều tuần, thì giá thường tăng. Tin căng thẳng một mình chưa đủ để nói giá sẽ tăng.",
            ),
            (
                "vn-gia-xang",
                "the-gia-xang",
                "Giá xăng dầu",
                "Giá thế giới, tỷ giá và thuế cùng quyết định giá xăng trong nước.",
            ),
            (
                "vn-cpi",
                "the-cpi",
                "CPI Việt Nam",
                "Xăng dầu kéo giá chung lên xuống nhanh. Thịt, cá, rau nặng hơn trong rổ hàng.",
            ),
            (
                "vn-gia-thuc-pham",
                "the-thuc-pham",
                "Giá thực phẩm",
                "Bão lũ làm rau, thịt đắt lên ở tỉnh bị bão vài tuần. Dịch lợn có thể kéo cả năm.",
            ),
            (
                "vn-gia-dien",
                "the-dien",
                "Giá điện",
                "Giá điện do Nhà nước quyết, không chạy thẳng theo chi phí. Từ 1/11/2026 giảm 2%.",
            ),
        ],
    ),
    (
        "Tiền và lãi suất",
        [
            (
                "us-lai-suat-fed",
                "the-fed",
                "Lãi suất của Fed",
                "Thất nghiệp Mỹ cao thì Fed thường hạ lãi suất, đi từng bước nhỏ, vài quý mới xong.",
            ),
            (
                "us-ls-dai-han",
                "the-lai-dai-han",
                "Lãi suất dài hạn của Mỹ",
                "Fed tăng lãi suất chưa chắc kéo lãi 10 năm lên. Nợ công dự kiến tăng cũng đẩy lãi này lên.",
            ),
            (
                "suc-manh-usd",
                "the-usd",
                "Sức mạnh đồng USD",
                "Fed bất ngờ nâng lãi suất thì USD lên ngay trong ngày. Ngày thường mối nối này yếu hơn nhiều.",
            ),
            (
                "usd-vnd",
                "the-ty-gia",
                "Tỷ giá USD/VND",
                "USD thế giới lên thì tỷ giá thường lên theo, nhưng 2025 và 2026 đi ngược.",
            ),
            (
                "cny",
                "the-nhan-dan-te",
                "Nhân dân tệ",
                "Năm 2026 nhân dân tệ lên giá. Tiền đồng có đi theo nhân dân tệ hay không thì chưa chắc.",
            ),
            (
                "vn-ls-tien-gui",
                "the-lai-gui",
                "Lãi suất tiền gửi",
                "Cho vay chạy nhanh hơn tiền gửi thì lãi gửi dễ tăng, nhưng mới thấy ở vài đợt.",
            ),
            (
                "vn-ls-cho-vay",
                "the-lai-vay",
                "Lãi suất cho vay",
                "Lãi gửi tăng thì lãi vay thường tăng theo, phần lớn trong ba tháng.",
            ),
            (
                "vn-ls-lien-ngan-hang",
                "the-lien-ngan-hang",
                "Lãi suất các ngân hàng vay nhau",
                "Lãi qua đêm nhảy từng ngày. Một hôm tăng vọt chưa phải dấu hiệu lãi tiết kiệm sắp tăng.",
            ),
        ],
    ),
    (
        "Vàng và USD tự do",
        [
            (
                "gia-vang",
                "the-vang",
                "Giá vàng thế giới",
                "Lãi thực ở Mỹ hay đồng USD tăng thì vàng thường giảm, nhưng từ 2022 quy luật này yếu đi nhiều.",
            ),
            (
                "vn-gia-vang",
                "the-vang-trong-nuoc",
                "Vàng miếng trong nước",
                "Vàng miếng đang đắt hơn thế giới khoảng 20 triệu đồng một lượng. Phần chênh này có thể hẹp lại rất nhanh.",
            ),
            (
                "usd-tu-do",
                "the-usd-tu-do",
                "USD tự do",
                "Giá USD tự do nay gần bằng ngân hàng. Nó đo nỗi lo lúc này, không báo trước được tỷ giá.",
            ),
        ],
    ),
    (
        "Nhà đất, ngân hàng, chứng khoán",
        [
            (
                "vn-bds-nha-o",
                "the-nha-o",
                "Số nhà ở bán được",
                "Lãi vay tăng thì số nhà bán giảm trước, giá giảm sau và ít hơn, theo số liệu châu Âu.",
            ),
            (
                "vn-no-xau",
                "the-no-xau",
                "Nợ xấu ngân hàng",
                "Cho vay nhà đất nhanh có thể sinh nợ xấu vài năm sau. Số công bố có thể thấp hơn thực.",
            ),
            (
                "vn-trai-phieu-dn",
                "the-trai-phieu",
                "Trái phiếu doanh nghiệp",
                "Công ty không trả thì người mua tự chịu, không có bảo hiểm tiền gửi. Năm 2023 nhà đất chậm trả nhiều nhất.",
            ),
            (
                "vn-index-dinh-gia",
                "the-vn-index",
                "Định giá VN-Index",
                "Lãi suất lên được cho là kéo giá cổ phiếu xuống, nhưng số Việt Nam ủng hộ rất yếu.",
            ),
            (
                "vn-von-ngoai",
                "the-von-ngoai",
                "Khối ngoại mua bán cổ phiếu",
                "Khối ngoại bán ròng thì chỉ số chưa chắc giảm. Được nâng hạng cũng chưa chắc có tiền vào ròng.",
            ),
        ],
    ),
    (
        "Kinh tế Mỹ",
        [
            (
                "us-co-phieu",
                "the-co-phieu-my",
                "Giá cổ phiếu Mỹ",
                "Năm 2026 lợi nhuận tăng nhanh hơn giá. Cổ phiếu Mỹ vẫn đắt so với lịch sử và dồn vào ít công ty.",
            ),
            (
                "us-tieu-dung",
                "the-tieu-dung-my",
                "Tiêu dùng của người Mỹ",
                "Người Mỹ vẫn mua thêm, nhưng thu nhập tăng chậm hơn mức chi và tiền để dành đang ít đi.",
            ),
            (
                "us-nha-o",
                "the-nha-o-my",
                "Nhà ở Mỹ",
                "Lãi vay cao làm ít người mua, và làm chủ nhà đang vay rẻ không muốn bán.",
            ),
        ],
    ),
    (
        "Buôn bán với nước ngoài",
        [
            (
                "vn-xuat-khau-my",
                "the-xuat-khau",
                "Xuất khẩu sang Mỹ",
                "Hàng sang Mỹ tăng chủ yếu nhờ máy tính, là hàng đang được miễn thuế.",
            ),
            (
                "vn-nhap-tu-trung-quoc",
                "the-nhap-trung-quoc",
                "Hàng nhập từ Trung Quốc",
                "Phần lớn là linh kiện, máy móc, vải để làm hàng rồi bán đi. Hàng tiêu dùng chỉ là phần nhỏ.",
            ),
            (
                "vn-dien-tu",
                "the-dien-tu",
                "Xuất khẩu điện tử",
                "Tăng mạnh vì thế giới xây trung tâm dữ liệu. Phần tiền ở lại Việt Nam nhỏ hơn con số xuất khẩu nhiều.",
            ),
            (
                "cuoc-bien",
                "the-cuoc-bien",
                "Cước tàu biển",
                "Tàu phải đi vòng vì xung đột thì cước tăng mạnh. Cước cũng xuống rất nhanh, như năm 2025.",
            ),
            (
                "vn-fdi",
                "the-von-nha-may",
                "Vốn nước ngoài vào nhà máy",
                "Chưa thấy nhà máy rời Việt Nam vì thuế Mỹ, nhưng số liệu chưa đủ để nói là không.",
            ),
            (
                "vn-det-may",
                "the-det-may",
                "Dệt may, giày dép",
                "Hàng vẫn đi nhưng tăng chậm, đơn hàng không đều. Chưa đo được thuế Mỹ đã làm mất đơn hay chưa.",
            ),
        ],
    ),
    (
        "Trong nước",
        [
            (
                "vn-gdp",
                "the-gdp",
                "Tăng trưởng kinh tế",
                "GDP tăng nhanh hơn thu nhập của người lao động, nên nhiều nhà không thấy khá lên tương ứng.",
            ),
            (
                "vn-ban-le",
                "the-ban-le",
                "Bán lẻ",
                "Doanh thu tăng thêm 10 đồng thì gần 4 đồng là do giá. Nhìn số đã trừ giá mới biết sức mua.",
            ),
            (
                "vn-thep",
                "the-thep",
                "Thép và vật liệu xây nhà",
                "Thép chỉ là một phần nhỏ giá nhà. Cát, đá, gạch, xi măng và tiền công cộng lại nặng hơn.",
            ),
            (
                "vn-du-lich",
                "the-du-lich",
                "Khách quốc tế",
                "Số lượt khách tăng không có nghĩa là tiền tăng tương ứng. Miễn thị thực có lẽ giúp, nhưng tin thấp.",
            ),
        ],
    ),
    (
        "Gia đình và mầm non",
        [
            (
                "vn-chi-phi-dn-nho",
                "the-chi-phi-nho",
                "Chi phí của cơ sở nhỏ",
                "Với một quán ăn, nguyên liệu nặng nhất. Giá chợ giảm thì giá quán xuống chậm và ít.",
            ),
            (
                "vn-chi-tieu-dich-vu",
                "the-chi-tieu",
                "Chi tiêu dịch vụ",
                "Nhà khá hơn thì chi nhiều hơn cho ăn ngoài, học, giải trí. Doanh thu quán tăng có một phần là do giá.",
            ),
            (
                "mam-non-tu",
                "the-mam-non",
                "Nhu cầu mầm non tư",
                "Số trẻ 3–5 tuổi cả nước có thể giảm khoảng 7–10% tới năm học 2028–2029.",
            ),
            (
                "mam-non-chi-phi",
                "the-mam-non-chi-phi",
                "Chi phí trường mầm non tư",
                "Tiền thuê và lương gần như cố định, nên mất vài trẻ là hụt tiền ngay. Có ví dụ tính điểm hòa vốn.",
            ),
            (
                "vn-gia-hoa",
                "the-gia-hoa",
                "Già hóa dân số",
                "Người già tăng nhanh hơn người đi làm. Quỹ bảo hiểm xã hội hiện vẫn thu nhiều hơn chi.",
            ),
        ],
    ),
]

# Tên ngắn từng nguyên nhân của thẻ, theo thứ tự trong quan_he
TEN_QUAN_HE = {
    "gia-brent": ["căng thẳng", "mất dầu thật"],
    "vn-gia-xang": ["giá Brent", "tỷ giá", "thuế"],
    "us-lai-suat-fed": ["lạm phát", "thất nghiệp"],
    "usd-vnd": ["USD thế giới", "chênh lãi suất"],
    "vn-xuat-khau-my": ["thuế", "sức mua", "máy tính"],
    "mam-non-tu": ["số sinh", "miễn học phí"],
    "vn-index-dinh-gia": ["lãi suất", "lợi nhuận"],
    "vn-von-ngoai": ["USD mạnh lên", "lãi suất Mỹ", "nâng hạng"],
    "us-co-phieu": ["lãi suất dài hạn", "lợi nhuận"],
    "vn-gia-thuc-pham": ["bão lũ", "giá gạo thế giới", "dịch lợn"],
    "vn-chi-phi-dn-nho": ["nguyên liệu, xăng dầu", "lương tối thiểu", "lãi vay"],
    "vn-ls-lien-ngan-hang": ["bơm tiền", "tỷ giá"],
    "vn-trai-phieu-dn": ["nhà đất", "quy định", "lãi tiền gửi"],
    "cuoc-bien": ["xung đột", "nhu cầu chở hàng"],
    "vn-fdi": ["Mỹ – Trung", "thuế Mỹ", "thiếu điện", "thuế tối thiểu"],
    "vn-gdp": ["đầu tư công", "xuất khẩu"],
    "vn-ban-le": ["thu nhập thực", "khách quốc tế", "giảm thuế"],
    "vn-dien-tu": ["thế giới mua chip, máy tính", "nhà máy nước ngoài", "thuế Mỹ lên chip"],
    "vn-thep": ["giá thế giới", "xây dựng", "thuế chống bán phá giá", "xăng dầu, than"],
    "us-ls-dai-han": ["nợ công", "đoán về Fed"],
    "vn-gia-dien": ["chi phí, lỗ cũ", "Nhà nước giữ giá"],
    "vn-gia-hoa": ["sinh ít, sống lâu", "tuổi nghỉ hưu"],
    "mam-non-chi-phi": ["lương, tiền thuê", "sĩ số"],
    "vn-du-lich": ["miễn thị thực", "đường bay", "thu nhập nước gửi", "tỷ giá"],
    "vn-det-may": ["sức mua Mỹ, châu Âu", "thuế Mỹ", "nguồn gốc vải", "đơn hàng"],
    "gia-vang": ["lãi thực ở Mỹ", "USD mạnh lên", "ngân hàng trung ương mua"],
    "vn-gia-vang": ["siết nguồn cung", "giá thế giới"],
    "usd-tu-do": ["chênh lệch giá vàng", "sức ép tỷ giá"],
    "cny": ["USD mạnh lên", "lãi suất Mỹ", "điều hành"],
    "vn-nhap-tu-trung-quoc": ["xuất khẩu", "giá so với nơi khác", "thuế chống bán phá giá"],
    "us-tieu-dung": ["thu nhập", "thuế quan", "tài sản"],
    "us-nha-o": ["lãi vay", "khóa lãi vay"],
}

# (từ thẻ, tới thẻ) -> (chiều, bậc tin về hướng ghi ở thẻ đích)
MUI_TEN = {
    ("gia-brent", "vn-gia-xang"): ("+", "vua"),
    ("vn-gia-xang", "vn-cpi"): ("+", "vua"),
    ("vn-cpi", "vn-chi-tieu-dich-vu"): ("-", "thap"),
    ("us-lai-suat-fed", "suc-manh-usd"): ("+", "vua"),
    ("us-lai-suat-fed", "usd-vnd"): ("+", "rat_thap"),
    ("suc-manh-usd", "usd-vnd"): ("+", "thap"),
    ("us-co-phieu", "us-tieu-dung"): ("+", "rat_thap"),
    ("us-tieu-dung", "vn-xuat-khau-my"): ("+", "thap"),
    ("vn-gia-thuc-pham", "vn-cpi"): ("+", "vua"),
    ("vn-gia-thuc-pham", "vn-chi-phi-dn-nho"): ("+", "thap"),
    ("vn-gia-xang", "vn-chi-phi-dn-nho"): ("+", "thap"),
    ("vn-ls-cho-vay", "vn-chi-phi-dn-nho"): ("+", "rat_thap"),
    ("usd-vnd", "vn-ls-lien-ngan-hang"): ("+", "rat_thap"),
    ("vn-bds-nha-o", "vn-trai-phieu-dn"): ("-", "rat_thap"),
    ("vn-ls-tien-gui", "vn-trai-phieu-dn"): ("+", "rat_thap"),
    ("us-tieu-dung", "cuoc-bien"): ("+", "thap"),
    ("vn-fdi", "vn-dien-tu"): ("+", "vua"),
    ("vn-dien-tu", "vn-nhap-tu-trung-quoc"): ("+", "vua"),
    ("vn-dien-tu", "vn-gdp"): ("+", "rat_thap"),
    ("vn-xuat-khau-my", "vn-gdp"): ("+", "rat_thap"),
    ("vn-gia-xang", "vn-thep"): ("+", "rat_thap"),
    ("vn-cpi", "vn-ban-le"): ("-", "thap"),
    ("us-ls-dai-han", "us-co-phieu"): ("-", "thap"),
    ("us-ls-dai-han", "gia-vang"): ("-", "thap"),
    ("us-ls-dai-han", "us-nha-o"): ("-", "vua"),
    ("mam-non-tu", "mam-non-chi-phi"): ("+", "thap"),
    ("vn-du-lich", "vn-ban-le"): ("+", "thap"),
    ("us-tieu-dung", "vn-det-may"): ("+", "rat_thap"),
    ("usd-vnd", "vn-du-lich"): ("+", "rat_thap"),
    ("suc-manh-usd", "gia-vang"): ("-", "thap"),
    ("gia-vang", "vn-gia-vang"): ("-", "rat_thap"),
    ("vn-gia-vang", "usd-tu-do"): ("+", "thap"),
    ("usd-vnd", "usd-tu-do"): ("+", "rat_thap"),
    ("us-lai-suat-fed", "cny"): ("+", "rat_thap"),
    ("suc-manh-usd", "cny"): ("+", "vua"),
    ("us-lai-suat-fed", "vn-von-ngoai"): ("-", "rat_thap"),
    ("suc-manh-usd", "vn-von-ngoai"): ("-", "thap"),
    ("usd-vnd", "vn-gia-xang"): ("+", "rat_thap"),
    ("vn-ls-tien-gui", "vn-ls-cho-vay"): ("+", "vua"),
    ("vn-ls-tien-gui", "vn-index-dinh-gia"): ("-", "rat_thap"),
    ("vn-ls-tien-gui", "usd-vnd"): ("-", "rat_thap"),
    ("vn-ls-cho-vay", "vn-bds-nha-o"): ("-", "thap"),
}

BAC = {"rat_thap": (1, "rất thấp"), "thap": (2, "thấp"), "vua": (3, "vừa"), "cao": (4, "cao")}

HIEN_NAY = {"dung": "đang đúng", "dang_xet": "chưa rõ lúc này còn đúng không", "gay": "đã gãy"}

# Đầu mã kết quả của nhóm gia-xang-cpi -> cách đo, nói bằng lời
CACH_DO = {
    "4B2": "Đo nhóm giao thông đi theo giá xăng dầu ra sao, rồi nhân với tỷ trọng của nhóm này trong rổ hàng.",
    "4V2": "So theo từng tháng phần CPI đã bỏ xăng dầu, để xem giá có lan sang món khác không.",
    "1A": "Tính theo công thức giá trong luật.",
    "1B": "So mức giá đổi ở từng kỳ điều hành với mức Brent đổi ở kỳ đó và hai kỳ trước.",
    "1C": "Tách từng đợt Brent lên hoặc xuống từ 20%, xem giá trong nước đổi bao nhiêu.",
    "1D": "So theo từng tuần, xem giá trong nước đổi sau bao nhiêu tuần.",
    "1E": "So theo từng tháng, bằng số của Cục Thống kê.",
    "2A": "Nhân theo công thức, không phải số đo.",
    "2B": "So theo từng tháng, tách phần của Brent và phần của tỷ giá.",
    "3A": "Cộng trừ thuế theo luật, giữ giá thế giới đứng yên.",
    "3B": "Lấy những lần chỉ có thuế đổi: mức giá đổi thật chia cho mức tính theo luật.",
    "3C": "Lấy dầu diesel, loại không chịu thuế này, làm mốc so sánh.",
    "3D": "So mọi kỳ điều hành cùng lúc với Brent và với mức thuế tính sẵn.",
    "4A": "Nhân mức xăng dầu đổi với tỷ trọng của xăng dầu trong rổ hàng.",
    "4C": "So CPI từng tháng với mức xăng dầu đổi, sau khi trừ mùa vụ và Tết.",
    "4D": "So CPI từng tháng với mức xăng dầu đổi, xem kéo dài bao lâu.",
    "4E": "Chỉ lấy những tháng xăng dầu đổi mạnh.",
    "4_": "So theo từng tháng như với CPI, nhưng thử với nhóm hàng khác hoặc với câu hỏi đáng lẽ phải ra số không.",
}

# Giai đoạn -> tên nhóm, theo thứ tự hiện trên trang
NHOM_SU_KIEN = {
    "de_xuat": "Mới là đề xuất",
    "tin_don": "Mới là tin đồn",
    "phat_tin_hieu": "Mới phát tín hiệu",
    "thong_nhat_nguyen_tac": "Đã thống nhất nguyên tắc, chưa ký chính thức",
    "da_ban_hanh": "Đã ký, chưa tới ngày áp dụng",
    "co_hieu_luc": "Đang áp dụng",
    "xay_ra": "Chính trị, đang xảy ra",
    "leo_thang": "Chính trị, đang leo thang",
    "ha_nhiet": "Chính trị, đang hạ nhiệt",
    "am_i": "Chính trị, còn âm ỉ",
    "tam_ngung": "Đang tạm ngưng",
    "bi_thay_the": "Đã bị thay thế",
    "het_han": "Đã hết hạn",
    "ket_thuc": "Chính trị, đã kết thúc",
}

NHOM_SO_LIEU = {
    "Việt Nam": [
        "vn_cpi_yoy",
        "vn_cpi_mom",
        "vn_gdp_yoy",
        "vn_xuat_khau",
        "vn_ban_le_yoy",
        "vn_pmi",
        "vn_ls_tien_gui_12t",
        "vn_loi_suat_10y",
        "usd_vnd",
        "vnindex",
    ],
    "Mỹ": [
        "us_cpi_yoy",
        "us_cpi_loi_yoy",
        "us_that_nghiep",
        "us_viec_lam",
        "us_ls_fed",
        "us_2y",
        "us_10y",
        "usd_index",
    ],
    "Thế giới": ["brent", "vang"],
}

NGUON = {
    "finhay": "Finhay",
    "ssi": "SSI",
    "treasury": "Bộ Tài chính Mỹ",
    "fed": "Fed",
    "bls": "Cục Thống kê Lao động Mỹ",
    "nso": "Cục Thống kê",
    "cuc_thong_ke": "Cục Thống kê",
    "dbnomics": "DBnomics",
    "bis": "BIS",
    "vcb": "Vietcombank",
}

TEN_DAU_HIEU = {
    "chua_toi": "chưa tới ngày",
    "tu_xem": "tới ngày, đang chờ người đọc tin",
    "chua_co_so": "tới ngày mà chưa có số",
    "co": "đã xảy ra",
    "khong": "không xảy ra",
}

# Trang Lịch: mốc chạm tới ai, và ngày của mốc chắc tới đâu.
AI_CHAM = {"gia-dinh": "Gia đình", "kinh-doanh": "Kinh doanh nhỏ", "dau-tu": "Đầu tư"}
CHAC_CUA_NGAY = {
    "da_mo": "",
    "tim_kiem": "Ngày này chưa xác nhận bằng trang gốc.",
    "tu_tinh": "Ngày này do app tự tính.",
}

# Dải số ở đầu trang chủ: mã chuỗi -> tên gọi ngắn.
SO_CHINH = {
    "brent": "Dầu Brent",
    "usd_vnd": "Tỷ giá USD",
    "vn_cpi_yoy": "Giá cả Việt Nam, sau 1 năm",
    "vn_ls_tien_gui_12t": "Lãi gửi 12 tháng",
    "vnindex": "VN-Index",
    "us_10y": "Mỹ vay 10 năm",
}
