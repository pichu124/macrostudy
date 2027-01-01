import unicodedata
from dataclasses import fields, replace
from datetime import date

import pytest
import yaml

from macrostudy.chuoi import LoiKhuonMau
from macrostudy.sukien import (
    GIAI_DOAN,
    GIAI_DOAN_CHINH_TRI,
    BangChung,
    SuKien,
    con_da_doi_chieu,
    doc_bang_chung,
    doc_su_kien,
    giai_doan_cho_phep,
    kiem_bang_chung,
    kiem_khuon,
    sap_den_han,
    xac_nhan_trich,
    xet_su_kien,
)

HN = date(2026, 12, 24)
CHUA_DOI_CHIEU = "chưa đối chiếu bản gốc"


def chinh_sach(**sua):
    mac_dinh = {
        "id": "vn-thue-gia",
        "loai": "chinh_sach",
        "ten": "Thuế giả để thử",
        "ban_hanh": "Chính phủ",
        "so_hieu": "80/2026/NĐ-CP",
        "thay_doi": "Thuế suất từ 10% xuống 8%",
        "ngay_cong_bo": "2026-06-01",
        "ngay_hieu_luc": "2026-07-01",
        "ngay_het_han": "",
        "sau_khi_het_han": "",
        "kenh": "giá tiêu dùng",
        "the": ["vn-cpi"],
        "giai_doan": "da_ban_hanh",
        "bang_chung": ["ev-001"],
        "thay_the_boi": None,
        "can_cu_thoi_ap_dung": "ev-001",
    }
    return SuKien(**mac_dinh | sua)


def chinh_tri(giai_doan, **sua):
    mac_dinh = {
        "id": "xung-dot-gia",
        "loai": "chinh_tri",
        "ten": "Xung đột giả để thử",
        "ban_hanh": "",
        "so_hieu": "",
        "ngay_hieu_luc": "",
        "kenh": "năng lượng",
        "giai_doan": giai_doan,
    }
    return chinh_sach(**mac_dinh | sua)


def bc(loai, **sua):
    # Trang luật thứ hai phải có địa chỉ riêng thì mới là một trang khác.
    may = "thuvienphapluat.vn" if sua.get("nguon_goc") == "thuvienphapluat" else "vidu.vn"
    if loai == "toan_van_co_quan":
        may = "vidu.gov.vn"
    mac_dinh = {
        "id": "ev-001",
        "url": f"https://{may}/bai-1",
        "ngay_lay": "2026-12-20",
        "khang_dinh": "Thuế suất giảm còn 8%",
        "doan_trich": "Nghị định 80/2026/NĐ-CP quy định thuế suất 8%",
        "nguon_goc": "Báo Ví Dụ",
        "trang_thai": "da_mo_nguon",
    }
    return BangChung(loai=loai, **mac_dinh | sua)


TRANG_KHAC = "https://bao-khac.vn/bai-1"


def test_bao_noi_da_ky_van_chi_la_de_xuat():
    sk = chinh_sach(giai_doan="co_hieu_luc")
    assert giai_doan_cho_phep(sk, [bc("bao")], HN)[0] == "de_xuat"

def test_toan_van_co_quan_cho_phep_co_hieu_luc():
    sk = chinh_sach(giai_doan="co_hieu_luc", ngay_hieu_luc="2026-01-01")
    assert giai_doan_cho_phep(sk, [bc("toan_van_co_quan")], HN) == ("co_hieu_luc", "")

def test_chua_toi_ngay_thi_moi_la_da_ban_hanh():
    sk = chinh_sach(giai_doan="co_hieu_luc", ngay_hieu_luc="2027-01-01")
    assert giai_doan_cho_phep(sk, [bc("toan_van_co_quan")], date(2026, 12, 27))[0] == "da_ban_hanh"

def test_hai_trang_luat_doc_lap_thi_co_nhan():
    sk = chinh_sach(giai_doan="da_ban_hanh")
    hai = [bc("trang_luat", nguon_goc="luatvietnam"), bc("trang_luat", nguon_goc="thuvienphapluat")]
    assert giai_doan_cho_phep(sk, hai, HN) == ("da_ban_hanh", "chưa đối chiếu bản gốc")
    assert giai_doan_cho_phep(sk, hai[:1], HN)[0] == "de_xuat"

def test_het_han_phai_noi_dieu_gi_ap_dung_sau_do():
    with pytest.raises(LoiKhuonMau, match="sau_khi_het_han"):
        kiem_khuon(chinh_sach(ngay_het_han="2026-12-31", sau_khi_het_han=""))

def test_trich_khong_khop_thi_ha_bac():
    b = xac_nhan_trich(bc("toan_van_co_quan", doan_trich="thuế suất 8%"), "thuế suất là 10%")
    assert b.trang_thai == "chi_thay_tom_tat"

def test_khong_trich_bao_cao_cua_chinh_app():
    with pytest.raises(LoiKhuonMau, match="báo cáo của app"):
        kiem_bang_chung(bc("bao", url="lanchay/2026-12-27.json"))

def test_chinh_tri_can_hai_nguon_doc_lap():
    cung_goc = [bc("bao", nguon_goc="Reuters"), bc("bao", nguon_goc="Reuters")]
    assert giai_doan_cho_phep(chinh_tri("leo_thang"), cung_goc, HN)[0] == "am_i"


# --- Đối chiếu đoạn trích ---


def test_trich_khop_thi_ghi_ma_van_ban_va_giu_nguyen_ban_cu():
    cu = bc("bao", doan_trich="thuế suất là 10%", trang_thai="chi_thay_tom_tat")
    moi = xac_nhan_trich(cu, "Điều 1. Mức thuế suất là 10%.\n")
    # printf 'Điều 1. Mức thuế suất là 10%%.\n' | sha256sum
    ma = "0faea244b96f0471eefcfe05555c2ce53580f3a7678211dab8e4cdc23f7686b6"
    # printf 'thuế suất là 10%%' | sha256sum
    ma_trich = "38599f1aa29d80ac50904bf04ce24e6263d20249222ac8aa6142f83e986c8b97"
    assert moi == replace(cu, trang_thai="da_mo_nguon", ma_van_ban=ma, ma_doan_trich=ma_trich)
    assert (cu.trang_thai, cu.ma_van_ban) == ("chi_thay_tom_tat", "")


@pytest.mark.parametrize(
    "van_ban",
    [
        unicodedata.normalize("NFD", "Mức thuế suất là 10% từ năm sau"),
        "Mức thuế\n   suất\tlà\u00a010% từ năm sau",
    ],
    ids=["dau_tach_roi", "xuong_dong_giua_cau"],
)
def test_trich_khop_du_khac_cach_go(van_ban):
    trich = "thuế  suất là 10%"
    for doan in (trich, unicodedata.normalize("NFD", trich)):
        assert xac_nhan_trich(bc("bao", doan_trich=doan), van_ban).trang_thai == "da_mo_nguon"


@pytest.mark.parametrize("trich", ["", " \n", "thuế suất 8%", "Thuế suất là 10%"])
def test_trich_khong_khop_thi_xoa_ca_ma_van_ban(trich):
    cu = bc("toan_van_co_quan", doan_trich=trich, ma_van_ban="a" * 64, ma_doan_trich="b" * 64)
    moi = xac_nhan_trich(cu, "mức thuế suất là 10%")
    assert (moi.trang_thai, moi.ma_van_ban, moi.ma_doan_trich) == ("chi_thay_tom_tat", "", "")


def test_chi_con_tinh_la_da_doi_chieu_khi_doan_trich_chua_bi_sua():
    b = xac_nhan_trich(bc("bao", doan_trich="thuế suất là 10%"), "Mức thuế suất là 10%.")
    assert con_da_doi_chieu(b)
    go_kieu_khac = unicodedata.normalize("NFD", " thuế\nsuất là 10%")
    assert con_da_doi_chieu(replace(b, doan_trich=go_kieu_khac))
    for sua in (
        {"doan_trich": "thuế suất là 1%"},
        {"ma_doan_trich": ""},
        {"ma_van_ban": ""},
        {"trang_thai": "chi_thay_tom_tat"},
    ):
        assert not con_da_doi_chieu(replace(b, **sua))


@pytest.mark.parametrize(
    "trich, van_ban",
    [
        ("8% áp dụng từ ngày 01/7/2026", "thuế suất 18% áp dụng từ ngày 01/7/2026"),
        ("0% đối với xăng", "thuế 10% đối với xăng"),
        ("5% so với năm trước", "tăng 10,5% so với năm trước"),
        ("5% so với năm trước", "tăng 10.5% so với năm trước"),
        (",5% so với năm trước", "tăng 10,5% so với năm trước"),
        ("giảm còn 1", "giảm còn 10%"),
        ("giảm còn 10", "giảm còn 10,5%"),
        ("giảm còn 10.", "giảm còn 10.5%"),
        ("mức 98", "mức 98.000 đồng"),
        ("8", "98/2026"),
        ("5% so với năm trước", "giảm -5% so với năm trước"),
        ("5% so với năm trước", "giảm \u22125% so với năm trước"),
        ("5% so với năm trước", "giảm \u20135% so với năm trước"),
        ("6% so với năm trước", "tăng 5-6% so với năm trước"),
        ("giảm còn 98", "giảm còn 98 000 đồng"),
        ("giảm còn 98", "giảm còn 98\u00a0000 đồng"),
        ("giảm còn 98", "giảm còn 98\u202f000\u202f000 đồng"),
        ("giảm còn 98 000", "giảm còn 98 000 000 đồng"),
        ("000 đồng mỗi lít", "giảm còn 98 000 đồng mỗi lít"),
    ],
)
def test_trich_cat_ngang_con_so_thi_khong_khop(trich, van_ban):
    moi = xac_nhan_trich(bc("toan_van_co_quan", doan_trich=trich), van_ban)
    assert (moi.trang_thai, moi.ma_van_ban) == ("chi_thay_tom_tat", "")


@pytest.mark.parametrize(
    "trich, van_ban",
    [
        ("giảm còn 8", "giảm còn 8. Áp dụng từ tháng sau"),
        ("giảm còn 8", "giảm còn 8, áp dụng từ tháng sau"),
        ("giảm còn 8.", "thuế giảm còn 8."),
        ("8% với xăng", "Thuế suất:8% với xăng"),
        ("8% với xăng", "Năm 2026. 8% với xăng"),
        ("tháng 7", "từ tháng 7/2026"),
        ("thuế (VAT) 8%", "mức thuế (VAT) 8% từ tháng sau"),
        ("8% với xăng", "bỏ mức 18% với xăng, nay là 8% với xăng"),
        ("-5% so với năm trước", "giảm -5% so với năm trước"),
        ("5% so với năm trước", "từ -5% so với quý trước lên 5% so với năm trước"),
        ("5% với xăng", "Thuế suất:\n- 5% với xăng"),
        ("giảm còn 98 000 đồng", "giảm còn 98 000 đồng mỗi lít"),
        ("giảm còn 98", "giảm còn 98 đồng"),
        ("giảm còn 98", "giảm còn 98 1000 lít đầu"),
        ("trong năm 2026", "trong năm 2026 100 doanh nghiệp được hoàn thuế"),
        ("100 doanh nghiệp", "trong năm 2026 100 doanh nghiệp được hoàn thuế"),
    ],
)
def test_trich_co_tron_con_so_o_dau_hoac_cuoi_thi_khop(trich, van_ban):
    assert xac_nhan_trich(bc("bao", doan_trich=trich), van_ban).trang_thai == "da_mo_nguon"


DAU_TRANG_MY = "[Federal Register Volume 91, Number 230]\n[Notices]\n[FR Doc. 2026-24545]\n"
TOM_TAT_MY = "\nSUMMARY: The Trade Representative proposes additional duties.\n"
MUC_LUC_MY = "[FR Doc. 2026-24545] AGENCY: ACTION: SUMMARY: DATES: AGENCY: X."
CAU_DAN_EU = "Having regard to the proposal from the\nEuropean Commission,"


@pytest.mark.parametrize(
    "van_ban, du_thao",
    [
        (
            f"{DAU_TRANG_MY}\nACTION: Notice of determination, request for\n comments, and"
            f" notice of public hearing.\n{TOM_TAT_MY}",
            "request for comments",
        ),
        (f"{DAU_TRANG_MY}\nACTION: Notice of proposed action.\n{TOM_TAT_MY}", "proposed"),
        (f"{DAU_TRANG_MY}\n**ACTION:** Proposed rule.\n{TOM_TAT_MY}", "proposed"),
        (f"{DAU_TRANG_MY}\nACTION: Proposed amendment of final rule.\n{TOM_TAT_MY}", "proposed"),
        (f"Proposed Rules\n{DAU_TRANG_MY}\n**ACTION:** Final rule.\n{TOM_TAT_MY}", ""),
        # Mục ACTION nói rõ thì chỉ xét mục đó, không xét phần tóm tắt hay đầu trang.
        (f"Proposed Rules\n{DAU_TRANG_MY}\nACTION: Final rule.\n{TOM_TAT_MY}", ""),
        (f"{DAU_TRANG_MY}\nACTION: Interim final rule; request for comments.\n", ""),
        # Mục dài quá 500 ký tự thì không phải mục ACTION thật.
        (f"{DAU_TRANG_MY}\nACTION: Final rule.{' x' * 260}{TOM_TAT_MY}", "proposes"),
        # Không có mục ACTION thì xét phần đầu.
        (f"{DAU_TRANG_MY} USTR proposes to take action.", "proposes"),
        (f"A Proposal for 2027. {DAU_TRANG_MY} CALL TO ACTION: x.", "proposal"),
        (f"{DAU_TRANG_MY} Notice; Request for Comment.", "request for comment"),
        (f"{DAU_TRANG_MY} Final Rule; Request for Comments.", ""),
        (f"{DAU_TRANG_MY}{'x ' * 1000}proposed", ""),
        (f"{DAU_TRANG_MY}{' ' * 3000}proposed", "proposed"),
        (f"{DAU_TRANG_MY} Dự thảo Văn bản chỉ đạo", ""),
        (f"[FR Doc. 2026-24545] ACTION: Notice of proposed action. {TOM_TAT_MY}", "proposed"),
        (f"[FR Doc. 2026-24545] ACTION: Final rule. {TOM_TAT_MY}", ""),
        # Mục ACTION không nói văn bản là gì thì xét tiếp, cuối cùng là phần đầu.
        (
            "[FR Doc. 2026-24545] Request for Public Comments on the Proposed Implementation of"
            " Duties AGENCY: X. ACTION: Notice. SUMMARY: This notice requests public comments.",
            "proposed",
        ),
        (f"{MUC_LUC_MY} ACTION: Proposed rule; request for comments. SUMMARY: x.", "proposed"),
        (f"{MUC_LUC_MY} We proposed duties. ACTION: Final rule. SUMMARY: x.", ""),
        # Có nói thì theo mục đó, dù nằm sau 2.000 ký tự hay phần đầu nhắc tới "final rule".
        (f"{MUC_LUC_MY} {'x ' * 1000}ACTION: Proposed rule. SUMMARY: x.", "proposed"),
        (
            f"{MUC_LUC_MY} ACTION: Request for comments. SUMMARY: Amended by a final rule in 1996.",
            "request for comments",
        ),
        # Câu dẫn nói ai đề nghị không làm luật thành đề xuất, và cũng không che bản đề xuất.
        (f"{DAU_TRANG_MY} {CAU_DAN_EU} HAS ADOPTED THIS REGULATION", ""),
        (f"{DAU_TRANG_MY} Having regard to the joint proposal of the High Representative", ""),
        (f"{DAU_TRANG_MY} At the proposal of the Minister of Finance;", ""),
        (f"Proposal for a REGULATION. {DAU_TRANG_MY} {CAU_DAN_EU}", "proposal"),
        (f"{DAU_TRANG_MY} {CAU_DAN_EU} the proposed duties", "proposed"),
        (f"{DAU_TRANG_MY} Duties apply at the proposed rate.", "proposed"),
    ],
    ids=[
        "xin_y_kien", "de_xuat", "chu_dam", "de_xuat_sua_quy_dinh", "chinh_thuc_chu_dam",
        "quy_dinh_chinh_thuc", "quy_dinh_tam", "qua_500_ky_tu", "dau_trang",
        "dong_khac_co_chu_action", "xin_y_kien_dau_trang", "chinh_thuc_dau_trang",
        "qua_2000_ky_tu", "nhieu_khoang_trang", "tieng_viet", "mot_dong_de_xuat",
        "mot_dong_chinh_thuc", "mot_dong_notice", "mot_dong_co_muc_luc",
        "mot_dong_co_muc_luc_chinh_thuc", "mot_dong_sau_2000_ky_tu", "mot_dong_xin_y_kien",
        "luat_eu", "luat_eu_de_nghi_chung", "nghi_dinh_tieng_anh", "ban_de_xuat_eu",
        "de_xuat_sau_cau_dan", "muc_de_xuat",
    ],
)  # fmt: skip
def test_ghi_lai_chu_cho_thay_van_ban_moi_la_de_xuat(van_ban, du_thao):
    b = bc("toan_van_co_quan", doan_trich="[FR Doc. 2026-24545]")
    moi = xac_nhan_trich(b, van_ban)
    assert (moi.trang_thai, moi.du_thao) == ("da_mo_nguon", du_thao)


TOM_TAT_DE_XUAT_CU = "In May we proposed duties and invited comments."
MUC_LUC_NHIEU_DONG = "AGENCY:\n\nACTION:\n\nSUMMARY:\n\nDATES:"


@pytest.mark.parametrize(
    "ten, action, tom_tat, du_thao",
    [
        (
            "Request for Public Comments on the Proposed Implementation of Duties on Additional"
            " Aluminum, Steel, and Copper Derivatives",
            "Notice.", "This notice opens a docket.", "proposed",
        ),
        ("Section 232 Investigation of Imports of Trucks",
         "Notice of request for public comments.", "x.", "request for public comments"),
        ("Trade Policy Staff Committee", "Notice; requests for written comments.", "x.",
         "requests for written comments"),
        ("Labor Council", "Notice and request for post-hearing comments.", "x.",
         "request for post-hearing comments"),
        ("Tobacco Tariff-Rate Quota", "Notice of extension of comment period.", "x.",
         "comment period"),
        ("Duties on Vietnam", "Proposed rule; withdrawal.", "x.", "proposed"),
        ("Duties on Vietnam", "Final rule; request for comments on proposed fees.", "x.",
         "proposed"),
        ("Notice of Proposed Modification", "Notice of modification of actions.",
         TOM_TAT_DE_XUAT_CU, ""),
        ("Proposed Suspension", "Notice of further suspension of action.", TOM_TAT_DE_XUAT_CU, ""),
        ("Proposed Duties", "Final determination.", TOM_TAT_DE_XUAT_CU, ""),
        ("Proposed Duties", "Notice of final results.", TOM_TAT_DE_XUAT_CU, ""),
        ("Proposed Duties", "Executive order.", TOM_TAT_DE_XUAT_CU, ""),
        ("Duties on Vietnam", "Final rule; request for comments.", TOM_TAT_DE_XUAT_CU, ""),
        ("Duties on Vietnam", "Interim final rule with request for comments.",
         TOM_TAT_DE_XUAT_CU, ""),
        ("Duties on Vietnam", "Interim rule with request for comments.", TOM_TAT_DE_XUAT_CU, ""),
        ("Duties on Vietnam", "Temporary rule; extension of comment period.",
         TOM_TAT_DE_XUAT_CU, ""),
        # Chỉ mục ACTION mới được tin khi nói "modification", "order"; ở tên thì chưa đủ.
        ("Notice of Modification and Proposed Modification of Section 301 Action",
         "China's Targeting of the Maritime Sector", "x.", "proposed"),
        ("Order Concerning Proposed Duties", "Notice.", "x.", "proposed"),
        # "in order to" không phải là một mệnh lệnh.
        ("Proposed Duties", "Notice of hearing in order to gather views.", "x.", "proposed"),
    ],
)  # fmt: skip
@pytest.mark.parametrize("muc_luc", ["", MUC_LUC_NHIEU_DONG], ids=["", "co_muc_luc"])
def test_van_ban_my_mot_dong_hay_nhieu_dong_deu_nhu_nhau(muc_luc, ten, action, tom_tat, du_thao):
    b = bc("toan_van_co_quan", doan_trich="[FR Doc. 2026-24545]")
    nhieu_dong = (
        f"{DAU_TRANG_MY}{muc_luc}\n{ten}\n\nAGENCY:  X.\n\nACTION:  {action}\n\n-----\n\n"
        f"SUMMARY:  {tom_tat}\n\nDATES: x\n"
    )
    for van_ban in (nhieu_dong, " ".join(nhieu_dong.split())):
        assert xac_nhan_trich(b, van_ban).du_thao == du_thao


def test_doi_chieu_lai_thi_chu_de_xuat_cung_duoc_xet_lai():
    cu = bc("bao", doan_trich="duties of 20%", du_thao="proposed")
    assert xac_nhan_trich(cu, "Final duties of 20% apply.").du_thao == ""
    assert xac_nhan_trich(cu, "Proposed duties of 10%.").du_thao == ""  # không khớp đoạn trích


# --- Giai đoạn chính sách ---

TOM_TAT = bc("toan_van_co_quan", trang_thai="chi_thay_tom_tat")
BAO = bc("bao")
TIN_CO_QUAN = bc("bao", nguon_goc=unicodedata.normalize("NFD", " CHÍNH  phủ "))
TOAN_VAN = bc("toan_van_co_quan")
TEP = bc("tep_chu_app", url="nghi-dinh.pdf")
LUAT_1 = bc("trang_luat", nguon_goc="luatvietnam")
LUAT_2 = bc("trang_luat", nguon_goc="thuvienphapluat")


@pytest.mark.parametrize("khai", GIAI_DOAN)
@pytest.mark.parametrize(
    "bang_chung, tran",
    [
        ([], "tin_don"),
        ([TOM_TAT], "phat_tin_hieu"),
        ([TOM_TAT, replace(LUAT_1, trang_thai="chi_thay_tom_tat")], "phat_tin_hieu"),
        ([BAO], "de_xuat"),
        ([BAO, TOM_TAT], "de_xuat"),
        ([BAO, replace(BAO, nguon_goc="Báo Khác")], "de_xuat"),
        ([LUAT_1], "de_xuat"),
        ([LUAT_1, replace(LUAT_2, trang_thai="chi_thay_tom_tat")], "de_xuat"),
        ([LUAT_1, replace(LUAT_1, nguon_goc=" LuatVietNam ")], "de_xuat"),
        ([LUAT_1, replace(LUAT_2, nguon_goc=" ")], "de_xuat"),
        ([LUAT_1, replace(LUAT_2, doan_trich="thuế suất 8%")], "de_xuat"),
        ([LUAT_1, replace(LUAT_2, doan_trich="Nghị định 180/2026/NĐ-CP")], "de_xuat"),
        ([LUAT_1, replace(LUAT_2, doan_trich="Công văn 80/2026/NĐ-CP-TCT")], "de_xuat"),
        ([LUAT_1, replace(BAO, nguon_goc="thuvienphapluat")], "de_xuat"),
        ([TIN_CO_QUAN], "thong_nhat_nguyen_tac"),
        ([replace(TIN_CO_QUAN, trang_thai="chi_thay_tom_tat"), BAO], "de_xuat"),
        ([TOAN_VAN], "co_hieu_luc"),
        ([TEP], "co_hieu_luc"),
    ],
)
def test_khong_vuot_giai_doan_bang_chung_cho_phep(khai, bang_chung, tran):
    sk = chinh_sach(giai_doan=khai)  # đã qua ngày hiệu lực, không ghi ngày hết hạn
    ra, nhan = giai_doan_cho_phep(sk, bang_chung, HN)
    khai_nhu = "co_hieu_luc" if khai == "het_han" else khai
    assert ra == min(khai_nhu, tran, key=GIAI_DOAN.index)
    if ra != khai:
        assert nhan


@pytest.mark.parametrize(
    "khai, bang_chung, con_thieu",
    [
        ("de_xuat", [], "bằng chứng"),
        ("co_hieu_luc", [TOM_TAT], "mở nguồn"),
        ("thong_nhat_nguyen_tac", [BAO], "cơ quan ban hành"),
        ("co_hieu_luc", [BAO], "toàn văn"),
        ("da_ban_hanh", [TIN_CO_QUAN], "toàn văn"),
    ],
)
def test_ha_vi_thieu_bang_chung_thi_noi_con_thieu_gi(khai, bang_chung, con_thieu):
    nhan = giai_doan_cho_phep(chinh_sach(giai_doan=khai), bang_chung, HN)[1]
    assert con_thieu in nhan
    assert "số hiệu" not in nhan


DU_THAO = replace(TOAN_VAN, doan_trich="Dự thảo Nghị định quy định thuế suất 8%")
VAN_BAN_KHAC = replace(TOAN_VAN, doan_trich="Nghị định 180/2026/NĐ-CP quy định thuế suất 8%")
CHUA_NEU_SO_HIEU = ("thong_nhat_nguyen_tac", "toàn văn chưa nêu số hiệu")


@pytest.mark.parametrize("loai", ["toan_van_co_quan", "tep_chu_app"])
@pytest.mark.parametrize("khai", ["da_ban_hanh", "co_hieu_luc", "het_han"])
@pytest.mark.parametrize("goc", [DU_THAO, VAN_BAN_KHAC], ids=["du_thao", "van_ban_khac"])
def test_ban_goc_khong_neu_so_hieu_thi_chua_ban_hanh(loai, khai, goc):
    sk = chinh_sach(giai_doan=khai)
    goc = replace(goc, loai=loai)
    assert giai_doan_cho_phep(sk, [goc], HN) == CHUA_NEU_SO_HIEU
    assert giai_doan_cho_phep(sk, [goc, BAO], HN) == CHUA_NEU_SO_HIEU
    assert giai_doan_cho_phep(sk, [goc, LUAT_1], HN) == CHUA_NEU_SO_HIEU
    chua_mo = replace(TOAN_VAN, trang_thai="chi_thay_tom_tat")
    assert giai_doan_cho_phep(sk, [goc, chua_mo], HN) == CHUA_NEU_SO_HIEU


DE_XUAT = 'văn bản có chữ "request for comments", mới là đề xuất'


@pytest.mark.parametrize("khai", ["da_ban_hanh", "co_hieu_luc", "het_han"])
@pytest.mark.parametrize("goc", [TOAN_VAN, TEP], ids=["toan_van", "tep"])
def test_van_ban_moi_la_de_xuat_thi_chua_ban_hanh_du_co_so_rieng(khai, goc):
    sk = chinh_sach(giai_doan=khai)
    de_xuat = replace(goc, du_thao="request for comments")
    assert giai_doan_cho_phep(sk, [de_xuat], HN) == ("thong_nhat_nguyen_tac", DE_XUAT)
    assert giai_doan_cho_phep(sk, [de_xuat, LUAT_1], HN) == ("thong_nhat_nguyen_tac", DE_XUAT)
    # Có thêm bản đã ban hành thì bản đề xuất không cản.
    assert giai_doan_cho_phep(sk, [de_xuat, goc], HN)[0] != "thong_nhat_nguyen_tac"


def test_trang_luat_dang_ban_de_xuat_thi_khong_du_hai_trang():
    sk = chinh_sach(giai_doan="co_hieu_luc")
    hai = [LUAT_1, replace(LUAT_2, du_thao="request for comments")]
    assert giai_doan_cho_phep(sk, hai, HN) == ("de_xuat", DE_XUAT)


def test_bai_bao_co_chu_de_xuat_thi_cai_thieu_van_la_toan_van():
    sk = chinh_sach(giai_doan="co_hieu_luc")
    bao = replace(BAO, du_thao="proposed")
    assert giai_doan_cho_phep(sk, [bao], HN) == ("de_xuat", "chưa có toàn văn")


@pytest.mark.parametrize("that", [TOAN_VAN, TEP], ids=["toan_van", "tep"])
def test_co_them_du_thao_khong_lam_mat_ban_that(that):
    sk = chinh_sach(giai_doan="co_hieu_luc")
    assert giai_doan_cho_phep(sk, [DU_THAO, that], HN) == ("co_hieu_luc", "")
    assert giai_doan_cho_phep(sk, [that, DU_THAO], HN) == ("co_hieu_luc", "")


def test_du_thao_khong_chan_hai_trang_luat_nhung_van_phai_co_nhan():
    sk = chinh_sach(giai_doan="co_hieu_luc")
    ket_qua = giai_doan_cho_phep(sk, [DU_THAO, LUAT_1, LUAT_2], HN)
    assert ket_qua == ("co_hieu_luc", CHUA_DOI_CHIEU)


MOT_TRANG_LUAT = "mới có một trang luật, cần trang cơ quan nhà nước hoặc trang luật thứ hai"


def test_hai_trang_luat_thieu_so_hieu_trong_doan_trich_thi_noi_ro():
    sk = chinh_sach(giai_doan="co_hieu_luc")
    khong_so = replace(LUAT_2, doan_trich="thuế suất 8%")
    nhan = "đoạn trích trên trang luật chưa nêu số hiệu"
    assert giai_doan_cho_phep(sk, [LUAT_1, khong_so], HN) == ("de_xuat", nhan)
    ca_hai = [replace(LUAT_1, doan_trich="thuế suất 8%"), khong_so]
    assert giai_doan_cho_phep(sk, ca_hai, HN) == ("de_xuat", nhan)
    # Mới mở một trang luật thì nói rõ cần thêm trang nào.
    bao = replace(BAO, nguon_goc="Báo khác", url=TRANG_KHAC)
    for them in ([], [replace(khong_so, trang_thai="chi_thay_tom_tat")], [LUAT_1], [bao]):
        ket_qua = giai_doan_cho_phep(sk, [LUAT_1, *them], HN)
        assert ket_qua == ("de_xuat", MOT_TRANG_LUAT)
    assert giai_doan_cho_phep(sk, [khong_so], HN) == ("de_xuat", "chưa có toàn văn")


@pytest.mark.parametrize(
    "so_hieu",
    [
        "80/2026/N\u00d0-CP",
        "80/2026/n\u00f0-cp",
        "80/2026/NĐ\u2010CP",
        "80/2026/NĐ\u2011CP",
        "80/2026/NĐ\u2013CP",
        "80/2026/NĐ\u2212CP",
        "80/2026/N\u00d0\u2014CP",
        "80/2026/\u200bNĐ-CP\ufeff",
        "80/2026/N\u200dĐ-C\u2060P",
    ],
)
def test_so_hieu_that_go_kieu_khac_van_khop(so_hieu):
    trich = f"Nghị định {so_hieu} quy định thuế suất 8%"
    for sk, trong_trich in (
        (chinh_sach(), trich),
        (chinh_sach(so_hieu=so_hieu), TOAN_VAN.doan_trich),
    ):
        kiem_khuon(sk)
        for goc in (TOAN_VAN, TEP):
            goc = replace(goc, doan_trich=trong_trich)
            assert giai_doan_cho_phep(sk, [goc], HN) == ("da_ban_hanh", "")
        hai = [replace(b, doan_trich=trong_trich) for b in (LUAT_1, LUAT_2)]
        assert giai_doan_cho_phep(sk, hai, HN) == ("da_ban_hanh", CHUA_DOI_CHIEU)


@pytest.mark.parametrize(
    "trich", ["Công văn 80/2026/NĐ-CP\u2013TCT", "Công văn 80/2026/NĐ-CP\u200bTCT"]
)
def test_so_hieu_dai_hon_viet_bang_ky_tu_la_van_la_van_ban_khac(trich):
    goc = replace(TOAN_VAN, doan_trich=trich)
    assert giai_doan_cho_phep(chinh_sach(), [goc], HN) == CHUA_NEU_SO_HIEU


@pytest.mark.parametrize(
    "so_hieu",
    [
        "dự thảo lần 2",
        "DỰ THẢO 80/2026/NĐ-CP",
        unicodedata.normalize("NFD", "Dự thảo 2"),
        "Draft 2",
        "Proposed Rule 2026-01234",
        "123/TTr-BTC",
        "123/TTr\u2013BTC",
        "05-TTr/BCS",
        "Tờ trình 123",
        "Dự án Luật 2026",
        "/2026/NĐ-CP",
        "…/2026/NĐ-CP",
        ".../2026/NĐ-CP",
        "xx/2026/NĐ-CP",
        "___/2026/NĐ-CP",
        "Số: /2026/NĐ-CP",
        "(EU) 2026/...",
        "(EU) 2026/…",
        "Regulation (EU) 2026/… of 10 May 2026",
        "PE-CONS 23/26",
        "PE\u2011CONS 23/1/26 REV 1",
    ],
)
def test_so_hieu_cua_ban_chua_ban_hanh_khong_tinh(so_hieu):
    sk = chinh_sach(giai_doan="co_hieu_luc", so_hieu=so_hieu)
    goc = replace(TOAN_VAN, doan_trich=f"{so_hieu} quy định thuế suất 8%")
    assert giai_doan_cho_phep(sk, [goc], HN) == ("thong_nhat_nguyen_tac", "chưa có số hiệu")
    with pytest.raises(LoiKhuonMau, match="so_hieu.*để trống"):
        kiem_khuon(sk)


@pytest.mark.parametrize(
    "so_hieu", ["80/2026/NĐ-CP", "182/2026/TT-BTC", "43/2026/QH16", "FR Doc. 2025-06063", "(EU) 2026/9999"]
)
def test_so_hieu_that_thi_duoc_tinh(so_hieu):
    sk = chinh_sach(giai_doan="co_hieu_luc", so_hieu=so_hieu)
    kiem_khuon(sk)
    goc = replace(TOAN_VAN, doan_trich=f"Văn bản {so_hieu} quy định thuế suất 8%")
    assert giai_doan_cho_phep(sk, [goc], HN) == ("co_hieu_luc", "")


@pytest.mark.parametrize("so_hieu", ["", "  "])
@pytest.mark.parametrize("khai", ["da_ban_hanh", "co_hieu_luc", "het_han"])
def test_du_thao_chua_co_so_hieu_thi_chua_ban_hanh(so_hieu, khai):
    sk = chinh_sach(giai_doan=khai, so_hieu=so_hieu)
    assert giai_doan_cho_phep(sk, [TOAN_VAN], HN) == ("thong_nhat_nguyen_tac", "chưa có số hiệu")
    ra, nhan = giai_doan_cho_phep(sk, [LUAT_1, LUAT_2], HN)
    assert ra == "de_xuat"
    assert "số hiệu" in nhan and "toàn văn" in nhan


@pytest.mark.parametrize("so_hieu", ["chưa có", "-", "Dự thảo", "8/2026", "10"])
def test_chu_giu_cho_va_con_so_tran_khong_phai_so_hieu(so_hieu):
    sk = chinh_sach(giai_doan="co_hieu_luc", so_hieu=so_hieu)
    assert giai_doan_cho_phep(sk, [TOAN_VAN], HN) == ("thong_nhat_nguyen_tac", "chưa có số hiệu")
    hai = [replace(b, doan_trich=f"áp dụng từ {so_hieu} trở đi") for b in (LUAT_1, LUAT_2)]
    ra, nhan = giai_doan_cho_phep(sk, hai, HN)
    assert ra == "de_xuat"
    assert "số hiệu" in nhan and "toàn văn" in nhan
    with pytest.raises(LoiKhuonMau, match="so_hieu"):
        kiem_khuon(sk)


@pytest.mark.parametrize(
    "ten",
    [
        "LuatVietnam",
        "Luật Việt Nam",
        "luatvietnam.vn",
        "www.luatvietnam.vn",
        "m.luatvietnam.vn",
        "luatvietnam.com.vn",
        "https://luatvietnam.vn",
        "https://www.luatvietnam.vn/nd-80?a=1",
        "luatvietnam.",
        "luat\u200bvietnam",
        "luatvietnam.vn\u200b",
    ],
)
def test_mot_nguon_viet_ten_nhieu_kieu_van_la_mot(ten):
    hai = [LUAT_1, replace(LUAT_2, nguon_goc=ten)]
    assert giai_doan_cho_phep(chinh_sach(), hai, HN)[0] == "de_xuat"
    hai = [bc("bao", nguon_goc="luatvietnam"), bc("bao", nguon_goc=ten, url=TRANG_KHAC)]
    assert giai_doan_cho_phep(chinh_tri("xay_ra"), hai, HN)[0] == "am_i"


def test_ten_bao_co_chu_d_gach_ngang_khop_voi_ten_mien():
    hai = [bc("bao", nguon_goc="Báo Đầu tư"), bc("bao", nguon_goc="baodautu.vn", url=TRANG_KHAC)]
    assert giai_doan_cho_phep(chinh_tri("xay_ra"), hai, HN)[0] == "am_i"


@pytest.mark.parametrize(
    "url",
    [
        "https://vidu.vn/bai-1",
        "http://www.vidu.vn/bai-2",
        "https://m.vidu.vn/bai-1",
        "https://VIDU.vn.:443/bai 2",
    ],
)
def test_hai_ten_cung_mot_trang_web_la_mot_trang_luat(url):
    hai = [LUAT_1, replace(LUAT_2, url=url)]
    assert giai_doan_cho_phep(chinh_sach(), hai, HN)[0] == "de_xuat"


def test_bao_khong_thay_duoc_trang_luat_thu_hai():
    hai = [LUAT_1, replace(LUAT_2, loai="bao")]
    assert giai_doan_cho_phep(chinh_sach(), hai, HN)[0] == "de_xuat"


def test_khong_ghi_ai_ban_hanh_thi_khong_nguon_nao_la_co_quan():
    sk = chinh_sach(giai_doan="thong_nhat_nguyen_tac", ban_hanh=" ")
    assert giai_doan_cho_phep(sk, [replace(BAO, nguon_goc="")], HN)[0] == "de_xuat"


@pytest.mark.parametrize(
    "trich",
    ["(80/2026/NĐ-CP)", "nghị định 80/2026/nđ-cp.", unicodedata.normalize("NFD", "80/2026/NĐ-CP")],
)
def test_so_hieu_tren_trang_luat_khop_du_khac_cach_go(trich):
    hai = [LUAT_1, replace(LUAT_2, doan_trich=trich)]
    assert giai_doan_cho_phep(chinh_sach(), hai, HN) == ("da_ban_hanh", CHUA_DOI_CHIEU)


def test_so_hieu_co_dau_ngoac():
    trich = "Điều tra theo Mục 301(b) của Mỹ"
    hai = [replace(b, doan_trich=trich) for b in (LUAT_1, LUAT_2)]
    ket_qua = giai_doan_cho_phep(chinh_sach(so_hieu="Mục 301(b)"), hai, HN)
    assert ket_qua == ("da_ban_hanh", CHUA_DOI_CHIEU)


def test_thong_nhat_nguyen_tac_phai_do_co_quan_noi():
    sk = chinh_sach(giai_doan="thong_nhat_nguyen_tac")
    ra, nhan = giai_doan_cho_phep(sk, [LUAT_1, LUAT_2], HN)
    assert ra == "de_xuat" and "cơ quan ban hành" in nhan


@pytest.mark.parametrize("goc", [TOAN_VAN, TEP])
def test_co_ban_goc_thi_khong_can_nhan(goc):
    assert giai_doan_cho_phep(chinh_sach(), [LUAT_1, LUAT_2, goc], HN) == ("da_ban_hanh", "")


def test_nhan_chua_doi_chieu_di_theo_moi_giai_doan_dua_vao_trang_luat():
    hai = [LUAT_1, LUAT_2]
    dang = chinh_sach(giai_doan="co_hieu_luc")
    assert giai_doan_cho_phep(dang, hai, HN) == ("co_hieu_luc", CHUA_DOI_CHIEU)
    qua_han = replace(dang, ngay_het_han="2026-12-23")
    assert giai_doan_cho_phep(qua_han, hai, HN) == ("het_han", CHUA_DOI_CHIEU)
    chua_toi = replace(dang, ngay_hieu_luc="2027-01-01")
    assert giai_doan_cho_phep(chua_toi, hai, HN) == (
        "da_ban_hanh",
        f"{CHUA_DOI_CHIEU}; chưa tới ngày hiệu lực",
    )
    assert giai_doan_cho_phep(chinh_sach(giai_doan="de_xuat"), hai, HN) == ("de_xuat", "")


@pytest.mark.parametrize("khai", ["co_hieu_luc", "het_han"])
@pytest.mark.parametrize(
    "hieu_luc, het_han, hom_nay, mong_doi",
    [
        ("2027-01-01", "", date(2026, 12, 31), "da_ban_hanh"),
        ("2027-01-01", "", date(2027, 1, 1), "co_hieu_luc"),
        ("", "", date(2027, 1, 1), "da_ban_hanh"),
        ("", "2026-12-31", date(2027, 1, 1), "da_ban_hanh"),
        ("2026-07-01", "2026-12-31", date(2026, 12, 31), "co_hieu_luc"),
        ("2026-07-01", "2026-12-31", date(2027, 1, 1), "het_han"),
        ("2027-01-01", "2027-06-30", date(2026, 12, 31), "da_ban_hanh"),
    ],
)
def test_moc_ngay(khai, hieu_luc, het_han, hom_nay, mong_doi):
    sk = chinh_sach(giai_doan=khai, ngay_hieu_luc=hieu_luc, ngay_het_han=het_han)
    ra, nhan = giai_doan_cho_phep(sk, [TOAN_VAN], hom_nay)
    assert ra == mong_doi
    assert bool(nhan) == (GIAI_DOAN.index(ra) < GIAI_DOAN.index(khai))


def test_qua_han_ma_chi_co_bao_thi_van_la_de_xuat():
    sk = chinh_sach(giai_doan="co_hieu_luc", ngay_het_han="2026-12-01")
    assert giai_doan_cho_phep(sk, [BAO], HN)[0] == "de_xuat"


def test_khong_nang_cao_hon_giai_doan_da_khai():
    sk = chinh_sach(giai_doan="da_ban_hanh", ngay_het_han="2026-12-01")
    assert giai_doan_cho_phep(sk, [TOAN_VAN], HN) == ("da_ban_hanh", "")


BAI_BO = replace(TOAN_VAN, id="ev-002", doan_trich="Bãi bỏ Nghị định 80/2026/NĐ-CP")


@pytest.mark.parametrize("khai", ["tam_ngung", "bi_thay_the"])
@pytest.mark.parametrize(
    "bang_chung, mong_doi",
    [
        ([], None),
        ([TOM_TAT], None),
        # Bằng chứng khác có nói rõ cũng không đứng thay được cho ev-001.
        ([BAI_BO], None),
        ([TOM_TAT, BAI_BO], None),
        ([BAO, BAI_BO], CHUA_DOI_CHIEU),
        ([TOM_TAT, BAO], CHUA_DOI_CHIEU),
        ([LUAT_1], CHUA_DOI_CHIEU),
        ([TOAN_VAN], CHUA_DOI_CHIEU),
        ([TEP], CHUA_DOI_CHIEU),
        ([replace(BAI_BO, id="ev-001")], ""),
        ([replace(BAO, id="ev-002"), replace(BAI_BO, id="ev-001")], ""),
        ([replace(TEP, doan_trich="Nghị định này THAY THẾ Nghị định 80")], ""),
        ([replace(BAO, doan_trich="Bãi bỏ Nghị định 80")], CHUA_DOI_CHIEU),
        ([replace(LUAT_1, doan_trich="Bãi bỏ Nghị định 80")], CHUA_DOI_CHIEU),
    ],
)
def test_trang_thai_ngoai_chuoi_chi_xet_can_cu(khai, bang_chung, mong_doi):
    sk = chinh_sach(giai_doan=khai, ngay_het_han="2026-12-01")
    ra, nhan = giai_doan_cho_phep(sk, bang_chung, HN)
    if mong_doi is None:
        assert ra == "phat_tin_hieu" and "can_cu_thoi_ap_dung đang ghi ev-001" in nhan
    else:
        assert (ra, nhan) == (khai, mong_doi)


@pytest.mark.parametrize(
    "trich, co_noi",
    [
        ("Tạm ngưng áp dụng thuế suất 8%", True),
        ("Nghị định 80 hết hiệu lực từ hôm nay", True),
        ("Chính phủ rút tờ trình", True),
        (unicodedata.normalize("NFD", "được thay thế bằng Nghị định 90"), True),
        ("This action suspends the duties", True),
        ("Termination of the order", True),
        ("The notice is hereby rescinded", True),
        ("Revoking Executive Order 14257", True),
        ("Notice of withdrawal", True),
        ("This order supersedes the prior one", True),
        ("The duties are hereby repealed", True),
        ("Regulation repealing Regulation (EU) 2026/1234", True),
        ("Nghị định 80/2026/NĐ-CP quy định thuế suất 8%", False),
        ("ban hành theo trình tự, thủ tục rút gọn", False),
    ],
)
@pytest.mark.parametrize("khai", ["tam_ngung", "bi_thay_the"])
def test_ban_goc_phai_noi_toi_viec_ngung_hay_thay_the(khai, trich, co_noi):
    goc = replace(TOAN_VAN, doan_trich=trich)
    nhan = "" if co_noi else CHUA_DOI_CHIEU
    sk = chinh_sach(giai_doan=khai)
    assert giai_doan_cho_phep(sk, [goc], HN) == (khai, nhan)


@pytest.mark.parametrize("khai", ["tam_ngung", "bi_thay_the"])
@pytest.mark.parametrize("nguon", [TOAN_VAN, TEP, LUAT_1, BAO], ids=lambda b: b.loai)
@pytest.mark.parametrize("trich", ["terminate the duties", "end the duties"])
def test_can_cu_la_de_xuat_thi_chi_du_khi_chua_tung_thanh_luat(khai, nguon, trich):
    can_cu = replace(nguon, doan_trich=trich, du_thao="proposed")
    ten = {"tam_ngung": "tạm ngưng", "bi_thay_the": "bị thay thế"}[khai]
    nhan = f'ev-001 là văn bản có chữ "proposed", mới là đề xuất, chưa đủ để ghi là {ten}'
    sk = chinh_sach(giai_doan=khai)
    assert giai_doan_cho_phep(sk, [can_cu, BAI_BO], HN) == ("phat_tin_hieu", nhan)
    # Chính đề xuất bị rút lại thì văn bản rút nó cũng chỉ là đề xuất.
    chua_thanh_luat = replace(sk, so_hieu="")
    assert giai_doan_cho_phep(chua_thanh_luat, [can_cu, BAI_BO], HN) == (khai, CHUA_DOI_CHIEU)


@pytest.mark.parametrize("khai", ["tam_ngung", "bi_thay_the"])
def test_de_xuat_khac_trong_ho_so_khong_can_viec_ghi(khai):
    de_xuat = replace(BAI_BO, doan_trich="proposes to repeal the duties", du_thao="proposed")
    sk = chinh_sach(giai_doan=khai)
    assert giai_doan_cho_phep(sk, [de_xuat, BAO], HN) == (khai, CHUA_DOI_CHIEU)


# --- Đoạn trích có số hiệu mà không phải của chính luật đang có hiệu lực ---


QUOC_HIEU = "CHÍNH PHỦ\nCỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM\nĐộc lập - Tự do - Hạnh phúc"


def doi_chieu(trich, van_ban=None, **sua):
    b = replace(TOAN_VAN, doan_trich=trich, **sua)
    b = xac_nhan_trich(b, van_ban or f"Trang.\n{trich}.\nHết.")
    assert b.trang_thai == "da_mo_nguon"
    return b


@pytest.mark.parametrize(
    "trich, van_ban, du_thao",
    [
        ("Dự thảo Nghị định số 80/2026/NĐ-CP quy định thuế suất 8%", None, "dự thảo"),
        ("Dự án Luật số 80/2026/NĐ-CP", None, "dự án luật"),
        ("Chính phủ sẽ ban hành Nghị định 80/2026/NĐ-CP", None, "sẽ ban hành"),
        ("Nghị định 80/2026/NĐ-CP chưa được ký", None, "chưa được ký"),
        ("Nghị định 80/2026/NĐ-CP sẽ được trình Chính phủ ký", None, "sẽ được trình"),
        ("Nghị định 80/2026/NĐ-CP đang được soạn thảo", None, "đang được soạn thảo"),
        ("Mỹ công bố đề xuất thuế 80/2026/NĐ-CP", None, "đề xuất"),
        ("Nghị định 80/2026/NĐ-CP dự kiến có hiệu lực từ 1/7/2026", None, "dự kiến có hiệu lực"),
        # Đoạn trích bỏ mất chữ đứng ngay trước nó.
        ("Nghị định 80/2026/NĐ-CP", "Góp ý Dự thảo Nghị định 80/2026/NĐ-CP trước 1/7", "dự thảo"),
        ("80/2026/NĐ-CP", "Dự thảo Nghị định số: 80/2026/NĐ-CP", "dự thảo"),
        ("Số: 80/2026/NĐ-CP", "CHÍNH PHỦ\nDỰ THẢO\nSố: 80/2026/NĐ-CP", "dự thảo"),
        ("Số: 80/2026/NĐ-CP", "Số: 80/2026/NĐ-CP. Kèm Dự thảo Số: 80/2026/NĐ-CP", "dự thảo"),
        # Chữ "dự thảo" đứng riêng một dòng, cách số hiệu cả phần quốc hiệu.
        ("Số: 80/2026/NĐ-CP", f"DỰ THẢO\n{QUOC_HIEU}\nSố: 80/2026/NĐ-CP", "dự thảo"),
        ("Số: 80/2026/NĐ-CP", f"Dự thảo lần 3\n{QUOC_HIEU}\nSố: 80/2026/NĐ-CP", "dự thảo"),
        ("Số: 80/2026/NĐ-CP", "Số: 80/2026/NĐ-CP\n (DỰ  THẢO 2) \nĐiều 1. Thuế suất", "dự thảo"),
        ("Số: 80/2026/NĐ-CP", "Số: 80/2026/NĐ-CP\nDự thảo ngày 10/5/2026\nĐiều 1.", "dự thảo"),
    ],
)
def test_ban_du_thao_tieng_viet_khong_phai_la_luat(trich, van_ban, du_thao):
    b = doi_chieu(trich, van_ban)
    assert b.du_thao == du_thao
    nhan = f'văn bản có chữ "{du_thao}", mới là đề xuất'
    for khai in ("da_ban_hanh", "co_hieu_luc", "het_han"):
        ket_qua = giai_doan_cho_phep(chinh_sach(giai_doan=khai), [b], HN)
        assert ket_qua == ("thong_nhat_nguyen_tac", nhan)


@pytest.mark.parametrize(
    "trich, van_ban",
    [
        ("Số: 80/2026/NĐ-CP", "Trang chủ\nDự thảo\nHỏi đáp\nCHÍNH PHỦ\nSố: 80/2026/NĐ-CP"),
        ("Nghị định 80/2026/NĐ-CP hỗ trợ dự án nhà ở, dự kiến giảm thu 10 tỷ đồng", None),
        ("Nghị định 80/2026/NĐ-CP", "Nghị định 80/2026/NĐ-CP. Xem dự thảo tại đây."),
        ("Số: 80/2026/NĐ-CP", "Số: 80/2026/NĐ-CP\nĐiều 1. Thuế suất\nMẫu số 1\nDỰ THẢO\nHợp đồng"),
        ("Nghị định số 80/2026/NĐ-CP quy định giảm thuế với nhà ở đang xây dựng", None),
        ("Nghị định số 80/2026/NĐ-CP quy định việc lựa chọn nhà đầu tư với dự án do nhà đầu tư"
         " đề xuất", None),
        ("Nghị định số 80/2026/NĐ-CP quy định trường hợp chưa ban hành bảng giá đất thì áp dụng"
         " giá cũ", None),
        ("Nghị định số 80/2026/NĐ-CP có hiệu lực từ ngày 01/7/2026. Bộ Tài chính sẽ ban hành"
         " Thông tư quy định chi tiết", None),
    ],
)  # fmt: skip
def test_trang_cua_luat_that_co_chu_du_thao_o_cho_khac(trich, van_ban):
    b = doi_chieu(trich, van_ban)
    assert giai_doan_cho_phep(chinh_sach(giai_doan="co_hieu_luc"), [b], HN) == ("co_hieu_luc", "")


CHI_NHAC = (
    "đoạn trích chưa cho thấy đây là chính văn bản mang số hiệu đó;"
    " hãy trích dòng ghi số hiệu ở đầu văn bản"
)


@pytest.mark.parametrize(
    "trich",
    [
        "Nghị định này thay thế Nghị định số 80/2026/NĐ-CP từ 1/7/2026",
        "Bãi bỏ toàn bộ Nghị định 80/2026/NĐ-CP",
        "Tạm ngưng hiệu lực thi hành Nghị định số 80/2026/NĐ-CP",
        "Sửa đổi, bổ sung một số điều của Nghị định số 80/2026/NĐ-CP",
        "Thông tư này hướng dẫn thi hành Nghị định Thuế ví dụ số 80/2026/NĐ-CP",
        "Quy định chi tiết Nghị định số: 80/2026/NĐ-CP",
        "Lùi thời điểm có hiệu lực của Nghị định số 80/2026/NĐ-CP đến 1/7/2027",
        "This order repeals Decree 80/2026/NĐ-CP",
        "terminate the action published at 80/2026/NĐ-CP",
        "Decree 80/2026/NĐ-CP has been suspended",
        "Chấm dứt hiệu lực Nghị định số 80/2026/NĐ-CP",
        "Hủy Nghị định số 80/2026/NĐ-CP",
        "Áp dụng Nghị định số 90/2026/NĐ-CP thay cho Nghị định số 80/2026/NĐ-CP",
        "Hồ sơ thẩm định Nghị định số 80/2026/NĐ-CP",
        "Văn bản hết hiệu lực: Nghị định số 80/2026/NĐ-CP",
        "Bãi bỏ các văn bản sau: a) Nghị định số 80/2026/NĐ-CP",
        "Bãi bỏ các Nghị định số 79/2026/NĐ-CP, 80/2026/NĐ-CP",
        "Bãi bỏ các văn bản sau: a) Nghị định số 10/2020/NĐ-CP; b) Nghị định số 80/2026/NĐ-CP",
        "Bãi bỏ quy định tại Nghị định số 80/2026/NĐ-CP",
        "Không áp dụng Nghị định số 80/2026/NĐ-CP từ ngày 1/12/2026",
        "Tờ trình về Nghị định 80/2026/NĐ-CP",
        "Bộ Tài chính lấy ý kiến về Nghị định 80/2026/NĐ-CP",
        "Căn cứ Nghị định số 80/2026/NĐ-CP ngày 01 tháng 6 năm 2026 của Chính phủ",
        "Trình Chính phủ Nghị định số 80/2026/NĐ-CP",
        "Bộ Tài chính trình Chính phủ, Nghị định số 80/2026/NĐ-CP quy định thuế suất 8%",
        "Bãi bỏ các Nghị định sau: Nghị định số 80/2026/NĐ-CP",
    ],
)
def test_van_ban_khac_nhac_toi_so_hieu_thi_khong_phai_ban_goc(trich):
    sk = chinh_sach(giai_doan="co_hieu_luc")
    goc = doi_chieu(trich)
    assert giai_doan_cho_phep(sk, [goc], HN) == ("thong_nhat_nguyen_tac", CHI_NHAC)
    hai = [replace(b, doan_trich=trich) for b in (LUAT_1, LUAT_2)]
    assert giai_doan_cho_phep(sk, hai, HN) == ("de_xuat", CHI_NHAC)
    # Có chính văn bản đó thì đoạn nhắc tới không cản.
    assert giai_doan_cho_phep(sk, [goc, TOAN_VAN], HN) == ("co_hieu_luc", "")


@pytest.mark.parametrize(
    "trich",
    [
        "Số: 80/2026/NĐ-CP Hà Nội, ngày 01 tháng 6 năm 2026",
        "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM ------- Số: 80/2026/NĐ-CP",
        "Số ký hiệu 80/2026/NĐ-CP Ngày ban hành 01-06-2026 Ngày có hiệu lực 01-07-2026",
        "Số/Ký hiệu: 80/2026/NĐ-CP Ngày ban hành: 01/06/2026",
        "Số hiệu: 80/2026/NĐ-CP Tình trạng: Còn hiệu lực",
        "TOÀN VĂN: Nghị định 80/2026/NĐ-CP về thuế ví dụ",
        "(Chinhphu.vn) - Nghị định số 80/2026/NĐ-CP quy định mức thuế mới từ 1/7/2026",
        "Chính phủ có Nghị định số 80/2026/NĐ-CP quy định thuế suất 3%",
        "Nghị định số 80/2026/NĐ-CP ngày 1/6/2026 của Chính phủ quy định chi tiết Luật Thuế ví dụ",
        "Nghị định 80/2026/NĐ-CP sửa đổi, bổ sung một số điều của Nghị định số 10/2020/NĐ-CP",
        "Nghị định 80/2026/NĐ-CP hướng dẫn Luật Thuế ví dụ có hiệu lực kể từ ngày ký ban hành",
        "Nghị định 80/2026/NĐ-CP được ban hành thay thế Nghị định số 10/2020/NĐ-CP",
        "Nghị định 80/2026/NĐ-CP ngưng hiệu lực thi hành một số điều của Nghị định 10/2020/NĐ-CP",
        "Nghị định 80/2026/NĐ-CP quy định trường hợp người lao động được tạm dừng đóng quỹ",
        "Nghị định số 80/2026/NĐ-CP quy định về bồi thường khi có đất bị thu hồi",
        "Nghị định số 80/2026/NĐ-CP quy định hồ sơ đề xuất dự án và lấy ý kiến người dân",
        "Nghị định số 80/2026/NĐ-CP gia hạn nộp thuế, tạm hoãn xuất cảnh với người nợ thuế",
        "Nghị định 80/2026/NĐ-CP có hiệu lực từ 1/7/2026; Bộ Tài chính sẽ ban hành thông tư"
        " hướng dẫn",
        "Nghị định 10/2020/NĐ-CP hết hiệu lực kể từ ngày Nghị định 80/2026/NĐ-CP có hiệu lực",
        "Tại Nghị định số 80/2026/NĐ-CP, Chính phủ giảm thuế",
        "Theo đó, Nghị định 80/2026/NĐ-CP tăng mức lương tối thiểu",
        "Mức đóng mới được quy định tại Nghị định số 80/2026/NĐ-CP",
        "Theo Nghị định 80/2026/NĐ-CP, thuế suất là 8%",
        "Chính phủ đã ký ban hành Nghị định số 80/2026/NĐ-CP",
        "Nghị định 80/2026/NĐ-CP có hiệu lực từ 1/7/2026 và thay thế Nghị định 10/2020/NĐ-CP",
        "Nghị định 80/2026/NĐ-CP có hiệu lực từ 1/7/2026. Nghị định 10/2020/NĐ-CP hết hiệu lực",
        "Thay thế Nghị định 10/2020/NĐ-CP bằng Nghị định 80/2026/NĐ-CP",
        "Decree No. 80/2026/NĐ-CP amends Decree No. 10/2020/NĐ-CP",
        # Mệnh đề đứng trước ngăn bằng dấu chấm phẩy, dấu phẩy hay dấu hai chấm.
        "thuế suất với hàng ví dụ là 0%; Nghị định số 80/2026/NĐ-CP có hiệu lực thi hành kể từ"
        " ngày 01/7/2026 đến hết ngày 31/3/2027",
        "Bộ Tài chính cho biết, Nghị định số 80/2026/NĐ-CP có hiệu lực từ ngày 01/7/2026",
        "Cụ thể, Nghị định số 80/2026/NĐ-CP quy định thuế suất 8%",
        "Tên văn bản: Nghị định số 80/2026/NĐ-CP",
        "Tại khoản 1 Điều 3 Nghị định số 80/2026/NĐ-CP quy định thuế suất 8%",
        "Thực hiện Nghị định số 80/2026/NĐ-CP, từ ngày 01/7/2026 thuế suất là 8%",
        "Đây là điểm mới của Nghị định số 80/2026/NĐ-CP có hiệu lực từ ngày 01/7/2026",
        "Xem chi tiết Nghị định 80/2026/NĐ-CP có hiệu lực kể từ ngày 01/07/2026",
        "Với Nghị định số 80/2026/NĐ-CP, doanh nghiệp nhỏ được giảm thuế",
        "CHÍNH PHỦ Nghị định số: 80/2026/NĐ-CP",
    ],
)
def test_doan_trich_cua_chinh_van_ban_van_duoc_tinh(trich):
    sk = chinh_sach(giai_doan="co_hieu_luc")
    assert giai_doan_cho_phep(sk, [doi_chieu(trich)], HN) == ("co_hieu_luc", "")


@pytest.mark.parametrize(
    "ten, trich, dung_loai",
    [
        ("Luật Thuế ví dụ", "Nghị quyết số 80/2026/QH16", False),
        ("Nghị quyết giảm thuế", "Luật Thuế ví dụ số 80/2026/QH16", False),
        ("Luật Thuế ví dụ", "Luật Thuế ví dụ số 80/2026/QH16", True),
        ("Luật Thuế ví dụ", "Số: 80/2026/QH16", True),
        ("Nghị quyết giảm thuế theo Luật Thuế ví dụ", "Nghị quyết số 80/2026/QH16", True),
        ("Luật Thuế ví dụ", "QUỐC HỘI ------- Luật số: 80/2026/QH16 LUẬT THUẾ VÍ DỤ", True),
        ("Luật Thuế ví dụ", "Quốc hội thông qua Luật Thuế ví dụ (Luật số 80/2026/QH16)", True),
        ("Luật Thuế ví dụ", "Luật Thuế ví dụ (sửa đổi) số 80/2026/QH16 gồm 9 chương", True),
        ("Nghị quyết giảm thuế", "Quốc hội biểu quyết thông qua Nghị quyết 80/2026/QH16", True),
        ("Bộ luật Ví dụ", "Bộ luật Ví dụ số 80/2026/QH16 ngày 17 tháng 6 năm 2026 của Quốc hội, có"
         " hiệu lực kể từ ngày 01 tháng 7 năm 2026", True),
        ("Luật sửa đổi Luật Ví dụ", "Luật sửa đổi, bổ sung một số điều của Luật Ví dụ số"
         " 80/2026/QH16, có hiệu lực từ ngày 01/7/2026", True),
        ("Luật Ban hành văn bản", "Luật Ban hành văn bản quy phạm pháp luật số 80/2026/QH16 có"
         " hiệu lực thi hành từ ngày 01/7/2026", True),
        # Tên không nói loại nào thì không so được.
        ("Giảm thuế theo pháp luật", "Nghị quyết số 80/2026/QH16", True),
    ],
)  # fmt: skip
def test_luat_va_nghi_quyet_trung_so_hieu(ten, trich, dung_loai):
    sk = chinh_sach(giai_doan="co_hieu_luc", ten=ten, so_hieu="80/2026/QH16")
    mong_doi = ("co_hieu_luc", "") if dung_loai else ("thong_nhat_nguyen_tac", CHI_NHAC)
    assert giai_doan_cho_phep(sk, [doi_chieu(trich)], HN) == mong_doi


@pytest.mark.parametrize(
    "trich, chinh_no",
    [
        ("Số: 98-NQ/TW Hà Nội, ngày 1 tháng 6 năm 2026", True),
        ("Nghị quyết số 98-NQ/TW của Bộ Chính trị nêu mục tiêu mới", True),
        ("Căn cứ Nghị quyết số 98-NQ/TW ngày 1/6/2026 của Bộ Chính trị", False),
        ("Dự kiến sửa đổi, bổ sung Nghị quyết số 98-NQ/TW", False),
    ],
)
def test_so_hieu_van_kien_dang_cung_theo_luat_tieng_viet(trich, chinh_no):
    sk = chinh_sach(giai_doan="co_hieu_luc", so_hieu="98-NQ/TW")
    mong_doi = ("co_hieu_luc", "") if chinh_no else ("thong_nhat_nguyen_tac", CHI_NHAC)
    assert giai_doan_cho_phep(sk, [doi_chieu(trich)], HN) == mong_doi


@pytest.mark.parametrize(
    "so_hieu, trich, chinh_no",
    [
        ("91 FR 12345", '"citation":"91 FR 12345"', True),
        ("91 FR 12345", "91 FR 12345. We received 35 comments on the interim rule", True),
        ("91 FR 12345", "The final rule published at 91 FR 12345 is effective July 1, 2026", True),
        ("91 FR 12345", "Suspension of Duty-Free Treatment for All Countries 91 FR 12345", True),
        ("Executive Order 14999", "Executive Order 14999 of June 1, 2026 (Example)", True),
        ("Executive Order 14999", "under Executive Order 14999, as amended, the rate is 10%", True),
        ("Executive Order 14999", "Amendment to Executive Order 14999", False),
        ("91 FR 12345", "delay of effective date of the final rule published at 91 FR 12345", False),
        ("91 FR 12345", "suspension of 91 FR 12345", False),
        ("Executive Order 14999", "removes the duties imposed by Executive Order 14999", False),
        # Tên của chính văn bản đó có chữ "suspension", hoặc nó là bên sửa văn bản khác.
        ("91 FR 12345", "Notice of Suspension of Action 91 FR 12345", True),
        ("91 FR 12345", "Suspension of Additional Duties (91 FR 12345)", True),
        ("91 FR 12345", "Final rule; delay of effective date (91 FR 12345)", True),
        ("Executive Order 14999",
         "The HTSUS is amended by Executive Order 14999 effective July 1, 2026", True),
    ],
)  # fmt: skip
def test_van_ban_my(so_hieu, trich, chinh_no):
    sk = chinh_sach(giai_doan="co_hieu_luc", so_hieu=so_hieu)
    mong_doi = ("co_hieu_luc", "") if chinh_no else ("thong_nhat_nguyen_tac", CHI_NHAC)
    assert giai_doan_cho_phep(sk, [doi_chieu(trich)], HN) == mong_doi


@pytest.mark.parametrize(
    "trich, sua, trai",
    [
        # Bị bãi bỏ, thay thế, tạm ngưng: trái khi đã tới ngày, hoặc không rõ ngày nào.
        ("Bãi bỏ Nghị định số 80/2026/NĐ-CP từ ngày 20/12/2026", {}, True),
        ("Bãi bỏ Nghị định số 80/2026/NĐ-CP", {}, True),
        ("Tạm ngưng áp dụng Nghị định 80/2026/NĐ-CP từ ngày 24 tháng 12 năm 2026", {}, True),
        ("Nghị định 80/2026/NĐ-CP được thay thế từ 2026-12-01", {}, True),
        ("Decree 80/2026/NĐ-CP is suspended effective December 1, 2026", {}, True),
        ("Nghị định 80/2026/NĐ-CP tạm ngưng hiệu lực từ ngày 1/12/2026", {}, True),
        ("Dừng thực hiện Nghị định số 80/2026/NĐ-CP", {}, True),
        ("Tòa tuyên Nghị định số 80/2026/NĐ-CP vô hiệu", {}, True),
        ("Bãi bỏ một số văn bản gồm Nghị định số 80/2026/NĐ-CP", {}, True),
        ("Bãi bỏ một số quy định tại Nghị định số 80/2026/NĐ-CP", {}, False),
        ("Nghị định 80/2026/NĐ-CP hết hiệu lực vào ngày 31/12/2026", {}, False),
        ("Bãi bỏ Nghị định số 80/2026/NĐ-CP từ ngày 25/12/2026", {}, False),
        ("Decree 80/2026/NĐ-CP is suspended effective January 1, 2027", {}, False),
        ("Bãi bỏ khoản 3 Điều 5 Nghị định số 80/2026/NĐ-CP", {}, False),
        ("Bãi bỏ Nghị định số 180/2026/NĐ-CP", {}, False),
        ("Nghị định 90/2026/NĐ-CP có hiệu lực từ 1/12/2026 đến hết 31/12/2028 và thay thế"
         " Nghị định 80/2026/NĐ-CP", {}, True),
        ("Nghị định 90/2026/NĐ-CP ngày 1/12/2026 có hiệu lực từ 1/1/2028, thay thế Nghị định"
         " 80/2026/NĐ-CP", {}, False),
        ("Bãi bỏ Nghị định số 79/2026/NĐ-CP và Nghị định số 80/2026/NĐ-CP", {}, True),
        ("Bãi bỏ Nghị định số 79/2026/NĐ-CP, ban hành Nghị định số 80/2026/NĐ-CP", {}, False),
        ("Sửa đổi một số điều của Nghị định số 80/2026/NĐ-CP", {}, False),
        # Bị lùi ngày: trái khi ngày mới chưa tới.
        ("Lùi thời điểm có hiệu lực của Nghị định 80/2026/NĐ-CP đến ngày 01/7/2027", {}, True),
        ("Lùi hiệu lực Nghị định 80/2026/NĐ-CP từ 1/7/2026 đến 1/7/2027", {}, True),
        ("Nghị định 80/2026/NĐ-CP lùi ngày có hiệu lực đến ngày 01/7/2027", {}, True),
        ("Hoãn thi hành Nghị định 80/2026/NĐ-CP", {}, True),
        ("Nghị định 80/2026/NĐ-CP được hoãn đến ngày 1/7/2027", {}, True),
        ("Chuyển ngày có hiệu lực của Nghị định 80/2026/NĐ-CP sang 1/7/2027", {}, True),
        ("The court postponed 80/2026/NĐ-CP until July 1, 2027", {}, True),
        ("Lùi hiệu lực của Nghị định 80/2026/NĐ-CP đến ngày 01/12/2026", {}, False),
        # Chính văn bản nói đã hết hạn, hoặc chưa tới ngày.
        ("Nghị định 80/2026/NĐ-CP có hiệu lực từ 1/7/2026 đến hết ngày 23/12/2026", {}, True),
        ("Nghị định 80/2026/NĐ-CP có hiệu lực từ 1/7/2026 đến hết ngày 24/12/2026", {}, False),
        ("Nghị định 80/2026/NĐ-CP có hiệu lực từ 1/7/2026 đến hết ngày 23/12/2026",
         {"ngay_het_han": "2027-06-30"}, True),
        ("Nghị định 80/2026/NĐ-CP có hiệu lực đến hết ngày 23/12/2026, được kéo dài đến 30/6/2027",
         {"ngay_het_han": "2027-06-30"}, False),
        ("Nghị định này có hiệu lực từ 1/7/2026 đến hết ngày 23/12/2026", {}, True),
        ("Nghị định 90/2026/NĐ-CP có hiệu lực từ 1/7/2026 đến hết 23/12/2026", {}, False),
        ("Nghị định 80/2026/NĐ-CP có hiệu lực thi hành kể từ ngày 01/01/2027", {}, True),
        ("Nghị định 80/2026/NĐ-CP có hiệu lực từ 1/7/2026, mức mới có hiệu lực từ 1/1/2027",
         {}, False),
        ("Số ký hiệu 80/2026/NĐ-CP Ngày có hiệu lực 01-03-2027", {}, True),
        ("Nghị định số 80/2026/NĐ-CP chưa có hiệu lực", {}, True),
        ("Nghị định số 80/2026/NĐ-CP có hiệu lực từ ngày 01/7/2027 thay vì 01/7/2026", {}, True),
        # Mới là đề xuất thì luật đang có vẫn áp dụng.
        ("Bộ Tài chính đề xuất bãi bỏ Nghị định số 80/2026/NĐ-CP", {}, False),
        ("Dự thảo Nghị định thay thế Nghị định số 80/2026/NĐ-CP", {}, False),
        # Cùng chữ ấy nhưng nói về việc khác.
        ("Hai bên lùi ngày họp tới 01/7/2027", {}, False),
        ("Thu hồi đất, bồi thường theo Nghị định 80/2026/NĐ-CP", {}, False),
        ("Thời hạn tạm ngừng kinh doanh theo Nghị định 80/2026/NĐ-CP là một năm", {}, False),
        ("Giấy phép cấp theo Nghị định 80/2026/NĐ-CP có hiệu lực đến ngày 30/6/2026", {}, False),
        ("Nghị định số 80/2026/NĐ-CP không áp dụng đối với hộ kinh doanh", {}, False),
        ("Bãi bỏ Nghị định 10/2020/NĐ-CP từ ngày Nghị định 80/2026/NĐ-CP có hiệu lực", {}, False),
        # Các cách nói khác của việc thôi áp dụng, lùi ngày, hết hạn.
        ("Tạm ngưng hiệu lực và áp dụng Nghị định 80/2026/NĐ-CP từ ngày 15/12/2026", {}, True),
        ("Nghị định 80/2026/NĐ-CP đã được Nghị định số 90/2026/NĐ-CP thay thế từ 15/12/2026",
         {}, True),
        ("Điều chỉnh thời điểm có hiệu lực của Nghị định 80/2026/NĐ-CP sang ngày 01/7/2027",
         {}, True),
        ("Chưa áp dụng Nghị định 80/2026/NĐ-CP cho đến ngày 01/7/2027", {}, True),
        ("Nghị định 80/2026/NĐ-CP được áp dụng đến hết ngày 15/12/2026", {}, True),
        ("Nghị định 80/2026/NĐ-CP thôi áp dụng từ ngày 15/12/2026", {}, True),
        ("Nghị định 80/2026/NĐ-CP hết hiệu lực từ tháng 12/2026", {}, True),
        ("Chính phủ quyết định rút Nghị định số 80/2026/NĐ-CP", {}, True),
        # Ngày bắt đầu và ngày kết thúc đứng cạnh nhau thì không lấy lẫn.
        ("Nghị định 80/2026/NĐ-CP có hiệu lực từ ngày ký đến ngày 31/12/2027", {}, False),
        ("Nghị định 80/2026/NĐ-CP có hiệu lực từ 1/6 đến hết 31/12/2027", {}, False),
        # Một phần, một điều, phụ lục, văn bản khác hay chuyển tiếp: luật vẫn còn.
        ("Khoản 8 Điều 69 của Nghị định này có hiệu lực từ ngày 1/7/2026 đến hết ngày 30/9/2026",
         {}, False),
        ("Giấy phép đã cấp trước ngày Nghị định này có hiệu lực thi hành được tiếp tục sử dụng đến"
         " hết ngày 30/9/2026", {}, False),
        ("Kể từ ngày Nghị định này có hiệu lực thi hành đến hết ngày 30/9/2026, doanh nghiệp được"
         " dùng mẫu tờ khai cũ", {}, False),
        ("Từ ngày Nghị định có hiệu lực đến hết ngày 30/11/2026, mức đóng là 0,25%", {}, False),
        ("Nghị định này có hiệu lực thi hành từ ngày 01 tháng 7 năm 2026 và áp dụng cho kỳ tính"
         " thuế từ tháng 4 đến hết ngày 30 tháng 9 năm 2026", {}, False),
        ("Nghị định số 80/2026/NĐ-CP Tình trạng: Hết Hiệu lực một phần", {}, False),
        ("Các biểu mẫu quy định tại Phụ lục ban hành kèm theo Nghị định số 80/2026/NĐ-CP được thay"
         " thế bằng Phụ lục ban hành kèm theo Nghị định số 90/2026/NĐ-CP", {}, False),
        ("Nghị định số 80/2026/NĐ-CP thay thế văn bản nào? Nghị định số 80/2026/NĐ-CP thay thế"
         " Nghị định số 10/2020/NĐ-CP", {}, False),
        ("Khoản 3 Điều 5 Nghị định số 80/2026/NĐ-CP được bãi bỏ kể từ ngày 01/12/2026", {}, False),
        ("Bãi bỏ Thông tư số 12/2020/TT-BTC, việc kê khai thực hiện theo Nghị định số"
         " 80/2026/NĐ-CP", {}, False),
        ("Nghị định số 80/2026/NĐ-CP quy định thuế khoán được bãi bỏ từ 1/7/2026", {}, False),
        ("Nghị định số 80/2026/NĐ-CP sẽ được thay thế từ năm 2028", {}, False),
    ],
)  # fmt: skip
def test_ho_so_noi_nguoc_voi_co_hieu_luc_thi_la_thieu(trich, sua, trai):
    sk = chinh_sach(giai_doan="co_hieu_luc", bang_chung=["ev-001", "ev-002"], **sua)
    cac_bc = {"ev-001": TOAN_VAN, "ev-002": replace(doi_chieu(trich), id="ev-002")}
    xet = xet_su_kien(sk, cac_bc, [], HN)
    if trai:
        assert xet.giai_doan == "" and "ev-002" in xet.thieu[0]
    else:
        assert (xet.giai_doan, xet.thieu) == ("co_hieu_luc", [])
    # Mới thấy ở bản tóm tắt thì chưa nói được gì, và khai đúng là chưa có hiệu lực thì không trái.
    cac_bc["ev-002"] = replace(cac_bc["ev-002"], trang_thai="chi_thay_tom_tat")
    assert xet_su_kien(sk, cac_bc, [], HN).giai_doan == "co_hieu_luc"


@pytest.mark.parametrize(
    "so_hieu, trich",
    [
        ("80/2026/NĐ-CP", "Nghị định số 80/2026/NĐ-CP hết hiệu lực từ 1/12/2026"),
        ("80/2026/NĐ-CP", "Nghị định số 80/2026/NĐ-CP không còn hiệu lực"),
        ("80/2026/NĐ-CP", "Nghị định số 80/2026/NĐ-CP mất hiệu lực"),
        ("80/2026/NĐ-CP", "Tình trạng: Hết hiệu lực. Nghị định 80/2026/NĐ-CP bị thay thế"),
        ("80/2026/NĐ-CP", "Số hiệu: 80/2026/NĐ-CP Tình trạng: Hết hiệu lực toàn bộ"),
        ("80/2026/NĐ-CP", "Nghị định 80/2026/NĐ-CP ngày 1/6/2026 của Chính phủ đã bị bãi bỏ"),
        ("80/2026/NĐ-CP", "Nghị định số 80/2026/NĐ-CP được thay thế bởi Nghị định 90/2026/NĐ-CP"),
        ("91 FR 12345", "91 FR 12345 was vacated by the court"),
        ("Executive Order 14999", "Executive Order 14999 of June 1, 2026, is hereby revoked"),
        ("Executive Order 14999", "Executive Order 14999 shall terminate on December 1, 2026"),
    ],
)
def test_chi_co_doan_trich_noi_da_thoi_ap_dung(so_hieu, trich):
    """Nêu đúng số hiệu của chính luật đó, nhưng chỉ đủ để ghi là hết hạn."""
    b = doi_chieu(trich)
    for khai in ("da_ban_hanh", "co_hieu_luc"):
        sk = chinh_sach(giai_doan=khai, so_hieu=so_hieu)
        xet = xet_su_kien(sk, {b.id: b}, [], HN)
        assert xet.giai_doan == "" and b.id in xet.thieu[0]
    sk = chinh_sach(giai_doan="het_han", so_hieu=so_hieu, ngay_het_han="2026-11-30")
    assert xet_su_kien(sk, {b.id: b}, [], HN).giai_doan == "het_han"


@pytest.mark.parametrize("khai", ["da_ban_hanh", "co_hieu_luc"])
def test_chua_ghi_ngay_hieu_luc_van_xet_duoc_doan_trich(khai):
    sk = chinh_sach(giai_doan=khai, ngay_hieu_luc="", bang_chung=["ev-001"])
    b = doi_chieu("Nghị định 80/2026/NĐ-CP có hiệu lực từ ngày 15/02/2027")
    xet = xet_su_kien(sk, {"ev-001": b}, [], HN)
    assert (xet.giai_doan, xet.thieu) == ("da_ban_hanh", [])
    b = replace(doi_chieu("Bãi bỏ Nghị định 80/2026/NĐ-CP"), id="ev-002")
    sk = replace(sk, bang_chung=["ev-001", "ev-002"])
    assert xet_su_kien(sk, {"ev-001": TOAN_VAN, "ev-002": b}, [], HN).thieu


@pytest.mark.parametrize(
    "so_hieu, trich",
    [
        ("91 FR 12345", "The court set aside the rule at 91 FR 12345"),
        ("91 FR 12345", "The court stayed the final rule published at 91 FR 12345"),
        ("91 FR 12345", "The duties imposed by 91 FR 12345 are no longer in effect"),
        ("Executive Order 14999", "The court struck down Executive Order 14999"),
    ],
)
def test_van_ban_my_noi_da_thoi_ap_dung(so_hieu, trich):
    sk = chinh_sach(giai_doan="co_hieu_luc", so_hieu=so_hieu, bang_chung=["ev-001", "ev-002"])
    goc = doi_chieu(f"Notice, {so_hieu}, effective July 1, 2026")
    assert xet_su_kien(sk, {"ev-001": goc, "ev-002": goc}, [], HN).giai_doan == "co_hieu_luc"
    cac_bc = {"ev-001": goc, "ev-002": replace(doi_chieu(trich), id="ev-002")}
    assert "ev-002" in xet_su_kien(sk, cac_bc, [], HN).thieu[0]


CO_THE_THOI = "có chữ hay ngày cho thấy luật này có thể đã thôi áp dụng"


@pytest.mark.parametrize(
    "trich, nhac",
    [
        # Câu lạ, hay chỉ nói một phần: không kết luận, nhưng cũng không im lặng.
        ("Nghị định số 80/2026/NĐ-CP của Chính phủ quy định thuế ví dụ hết hiệu lực thi hành kể từ"
         " ngày 15/12/2026", True),
        ("Khoản 3 Điều 5 Nghị định số 80/2026/NĐ-CP được bãi bỏ kể từ ngày 01/12/2026", True),
        ("Thời điểm có hiệu lực của Nghị định số 80/2026/NĐ-CP được dời đến 01/7/2027", True),
        ("Nghị định số 80/2026/NĐ-CP bị tạm đình chỉ thi hành tới khi có quyết định mới", True),
        ("Tòa cho rằng việc thu thuế theo Nghị định số 80/2026/NĐ-CP là trái luật", True),
        ("Nghị định số 80/2026/NĐ-CP giảm thuế suất cho đến hết ngày 15/12/2026", True),
        ("Nghị định này có hiệu lực thi hành từ ngày 01/7/2027", True),
        ("Nghị định số 80/2026/NĐ-CP thay thế Nghị định số 10/2020/NĐ-CP", False),
        ("Nghị định số 80/2026/NĐ-CP có hiệu lực từ 1/7/2026. Nghị định 10/2020/NĐ-CP hết hiệu lực",
         False),
        ("Doanh nghiệp nộp thuế theo Nghị định số 80/2026/NĐ-CP đến hết ngày 31/12/2027", False),
    ],
)  # fmt: skip
def test_cau_chua_chac_thi_chi_nhac(trich, nhac):
    goc = doi_chieu("Nghị định 80/2026/NĐ-CP có hiệu lực từ ngày 01/7/2026")
    sk = chinh_sach(giai_doan="co_hieu_luc", bang_chung=["ev-001", "ev-002"])
    xet = xet_su_kien(sk, {"ev-001": goc, "ev-002": replace(doi_chieu(trich), id="ev-002")}, [], HN)
    assert (xet.giai_doan, xet.thieu) == ("co_hieu_luc", [])
    assert [CO_THE_THOI in cau and "ev-002" in cau for cau in xet.nhac] == [True] * nhac


THAY_THE = "Nghị định số 90/2026/NĐ-CP có hiệu lực từ 1/12/2026 và thay thế Nghị định 80/2026/NĐ-CP"


@pytest.mark.parametrize(
    "trich, sua, trai",
    [
        (THAY_THE, {}, True),
        (THAY_THE, {"ngay_lay": "2026-12-21"}, True),
        # Bằng chứng của chính luật lấy sau thì đã xem lại rồi.
        (THAY_THE, {"ngay_lay": "2026-12-19"}, False),
        (THAY_THE, {"trang_thai": "chi_thay_tom_tat"}, False),
        (f"Dự thảo: {THAY_THE}", {}, False),
        ("Nghị định này có hiệu lực từ 1/7/2026 đến hết ngày 23/12/2026", {}, False),
        ("Nghị định số 90/2026/NĐ-CP sửa đổi Nghị định số 80/2026/NĐ-CP", {}, False),
    ],
)
def test_bang_chung_cua_su_kien_khac_noi_luat_nay_da_thoi(trich, sua, trai):
    cac_bc = {"ev-001": TOAN_VAN, "ev-002": replace(doi_chieu(trich), id="ev-002", **sua)}
    xet = xet_su_kien(chinh_sach(giai_doan="co_hieu_luc"), cac_bc, [], HN)
    if trai:
        assert xet.giai_doan == "" and "ev-002" in xet.thieu[0] and "mới hơn" in xet.thieu[0]
    else:
        assert (xet.giai_doan, xet.thieu) == ("co_hieu_luc", [])


def test_ngay_het_han_khong_co_trong_bang_chung_thi_nhac():
    b = doi_chieu("Nghị định 80/2026/NĐ-CP có hiệu lực từ 01/7/2026 đến hết ngày 31/12/2026")
    sk = chinh_sach(giai_doan="co_hieu_luc", ngay_het_han="2027-12-31")
    xet = xet_su_kien(sk, {"ev-001": b}, [], HN)
    assert xet.giai_doan == "co_hieu_luc"
    assert xet.nhac == ["ngay_het_han 2027-12-31 không có trong đoạn trích nào đã mở"]
    # Tới lúc đoạn trích nói là đã hết hạn thì ngày ghi sai không che được.
    assert "ev-001" in xet_su_kien(sk, {"ev-001": b}, [], date(2027, 1, 1)).thieu[0]
    sk = replace(sk, ngay_het_han="2026-12-31")
    assert xet_su_kien(sk, {"ev-001": b}, [], HN).nhac == []
    assert xet_su_kien(sk, {"ev-001": b}, [], date(2027, 1, 1)).giai_doan == "het_han"


def test_khong_bao_trai_khi_su_kien_da_ghi_dung_ngay_moi():
    lui = replace(doi_chieu("Lùi hiệu lực của Nghị định 80/2026/NĐ-CP đến 1/7/2027"), id="ev-002")
    sk = chinh_sach(ngay_hieu_luc="2027-07-01", bang_chung=["ev-001", "ev-002"])
    xet = xet_su_kien(sk, {"ev-001": TOAN_VAN, "ev-002": lui}, [], HN)
    assert (xet.giai_doan, xet.thieu) == ("da_ban_hanh", [])


# --- Giai đoạn chính trị ---

REUTERS = bc("bao", nguon_goc="Reuters")
AP = bc("bao", nguon_goc="AP", url=TRANG_KHAC)


@pytest.mark.parametrize("khai", GIAI_DOAN_CHINH_TRI)
@pytest.mark.parametrize(
    "bang_chung, du",
    [
        ([], False),
        ([REUTERS], False),
        ([REUTERS, replace(AP, nguon_goc=" REUTERS ")], False),
        ([REUTERS, replace(AP, trang_thai="chi_thay_tom_tat")], False),
        ([REUTERS, replace(AP, nguon_goc=" ")], False),
        ([REUTERS, replace(AP, url="https://www.vidu.vn/bai-2")], False),
        ([REUTERS, AP], True),
        ([REUTERS, REUTERS, AP], True),
    ],
)
def test_chinh_tri(khai, bang_chung, du):
    if khai == "am_i" or du:
        mong_doi = (khai, "")
    else:
        mong_doi = ("am_i", "cần hai nguồn độc lập")
    assert giai_doan_cho_phep(chinh_tri(khai), bang_chung, HN) == mong_doi


@pytest.mark.parametrize(
    "mot, hai",
    [
        (("BBC", "https://www.bbc.com/a"), ("BBC News", "https://www.bbc.com/b")),
        (("BBC", "https://www.bbc.com/a"), ("BBC World", "https://m.bbc.co.uk/b")),
        (("Báo Tuổi Trẻ", "https://tuoitre.vn/a"), ("Tuổi Trẻ", "https://tuoitre.vn/b")),
        (("Reuters", "https://www.reuters.com/a"), ("AP", "https://www.reuters.com/a")),
    ],
)
def test_hai_ten_cung_mot_trang_la_mot_nguon_chinh_tri(mot, hai):
    bang_chung = [bc("bao", nguon_goc=ten, url=url) for ten, url in (mot, hai)]
    ket_qua = giai_doan_cho_phep(chinh_tri("xay_ra"), bang_chung, HN)
    assert ket_qua == ("am_i", "cần hai nguồn độc lập")


@pytest.mark.parametrize(
    "mot, hai",
    [
        ("mof.gov.vn", "sbv.gov.vn"),
        ("bbc.co.uk", "itv.co.uk"),
        ("Bộ Công Thương", "Bộ Công an"),
        ("新华社", "共同社"),
        ("mofa.go.jp", "meti.go.jp"),
        ("https://www.mofa.go.jp/press", "https://www.meti.go.jp/press"),
        ("economie.gouv.fr", "diplomatie.gouv.fr"),
        ("hacienda.gob.es", "exteriores.gob.es"),
        ("boj.or.jp", "nhk.or.jp"),
        ("www.gov.uk", "www.gov.pl"),
        ("gov.uk", "treasury.gov.uk"),
        ("mofa.go.jp", "mofa.gov.vn"),
        ("mof.gov.vn", "mof.gov.cn"),
        ("treasury.gov", "treasury.gov.au"),
    ],
)
def test_hai_nguon_khac_nhau_khong_bi_gop_lam_mot(mot, hai):
    bang_chung = [bc("bao", nguon_goc=mot), bc("bao", nguon_goc=hai, url=TRANG_KHAC)]
    assert giai_doan_cho_phep(chinh_tri("xay_ra"), bang_chung, HN) == ("xay_ra", "")
    if "." in mot:
        dia_chi = [f"https://{n.removeprefix('https://')}" for n in (mot, hai)]
        trang = [replace(b, url=u) for b, u in zip((LUAT_1, LUAT_2), dia_chi, strict=True)]
        assert giai_doan_cho_phep(chinh_sach(), trang, HN) == ("da_ban_hanh", CHUA_DOI_CHIEU)


@pytest.mark.parametrize(
    "mot, hai",
    [
        ("mofa.go.jp", "https://www.mofa.go.jp/press/1"),
        ("m.meti.go.jp", "http://meti.go.jp"),
        ("economie.gouv.fr", "www.economie.gouv.fr"),
        ("nhk.or.jp", "https://www3.nhk.or.jp/news"),
        ("gov.uk", "https://www.gov.uk/government/news"),
        ("GOV.UK", "m.gov.uk"),
        ("www.gov.cn", "https://english.www.gov.cn/news"),
        ("bbc.co.uk", "https://m.bbc.co.uk/news"),
        ("MOFA", "mofa.go.jp"),
        ("SBV", "https://www.sbv.gov.vn"),
    ],
)
def test_mot_trang_co_duoi_hai_phan_van_la_mot(mot, hai):
    bang_chung = [bc("bao", nguon_goc=mot), bc("bao", nguon_goc=hai, url=TRANG_KHAC)]
    assert giai_doan_cho_phep(chinh_tri("xay_ra"), bang_chung, HN)[0] == "am_i"


@pytest.mark.parametrize(
    "sua",
    [
        {"giai_doan": "leo_thang"},
        {"giai_doan": "co_hieu_luc", "ngay_hieu_luc": "2026-02-30"},
        {"giai_doan": "co_hieu_luc", "ngay_het_han": "31/12/2026"},
        {"loai": "thoi_tiet"},
    ],
)
def test_su_kien_chua_kiem_khuon_thi_bao_loi_chu_khong_doan(sua):
    with pytest.raises(LoiKhuonMau):
        giai_doan_cho_phep(chinh_sach(**sua), [TOAN_VAN], HN)


# --- Khuôn sự kiện ---


@pytest.mark.parametrize(
    "sk",
    [
        *(chinh_sach(giai_doan=g) for g in (*GIAI_DOAN, "tam_ngung", "bi_thay_the")),
        *(chinh_tri(g) for g in GIAI_DOAN_CHINH_TRI),
        chinh_sach(so_hieu="", ban_hanh="", ngay_cong_bo="", ngay_hieu_luc=""),
        chinh_sach(ngay_cong_bo=None, ngay_hieu_luc=None, ngay_het_han=None),
        chinh_sach(ngay_het_han="2026-07-01", sau_khi_het_han="Về lại 10%"),
        chinh_sach(so_hieu="48/2024/QH15"),
        chinh_sach(so_hieu="Mục 301(b)"),
        chinh_sach(the=[], bang_chung=[]),
        chinh_sach(giai_doan="bi_thay_the", thay_the_boi="vn-thue-moi"),
        # Chưa chỉ ra căn cứ thì thiếu bằng chứng, không phải tệp hỏng.
        chinh_sach(giai_doan="bi_thay_the", can_cu_thoi_ap_dung=""),
        chinh_sach(giai_doan="tam_ngung", can_cu_thoi_ap_dung="ev-009"),
    ],
    ids=lambda sk: f"{sk.loai}-{sk.giai_doan}",
)
def test_su_kien_dung_khuon(sk):
    kiem_khuon(sk)


@pytest.mark.parametrize(
    "truong, gia_tri",
    [
        ("id", ""),
        ("id", "VN-thue"),
        ("id", "vn_thue"),
        ("id", "../vn"),
        ("id", "vn-thue\n"),
        ("id", 301),
        ("loai", "kinh_te"),
        ("loai", ["chinh_sach"]),
        ("giai_doan", "leo_thang"),
        ("giai_doan", ""),
        ("giai_doan", None),
        ("ten", " "),
        ("ten", None),
        ("thay_doi", ""),
        ("kenh", ""),
        ("kenh", ["giá"]),
        ("ban_hanh", 1),
        ("so_hieu", 80),
        ("ngay_cong_bo", "2026-13-01"),
        ("ngay_cong_bo", "01/06/2026"),
        ("ngay_hieu_luc", "2026-02-30"),
        ("ngay_hieu_luc", 2026),
        ("ngay_het_han", "2026-12"),
        ("ngay_het_han", "2026-06-30"),
        ("the", "vn-cpi"),
        ("the", None),
        ("the", [1]),
        ("bang_chung", "ev-001"),
        ("bang_chung", [{"id": "ev-001"}]),
        ("bang_chung", [""]),
        ("thay_the_boi", 5),
        ("can_cu_thoi_ap_dung", ["ev-001"]),
    ],
)
def test_su_kien_sai_khuon(truong, gia_tri):
    sk = replace(chinh_sach(sau_khi_het_han="Về lại 10%"), **{truong: gia_tri})
    with pytest.raises(LoiKhuonMau, match=truong):
        kiem_khuon(sk)


def test_chinh_tri_khong_dung_giai_doan_cua_chinh_sach():
    for giai_doan in ("co_hieu_luc", "tam_ngung"):
        with pytest.raises(LoiKhuonMau, match="giai_doan"):
            kiem_khuon(chinh_tri(giai_doan))


def test_neu_moi_loi_cung_luc():
    with pytest.raises(LoiKhuonMau) as loi:
        kiem_khuon(chinh_sach(ten="", kenh="", ngay_hieu_luc="x"))
    assert all(t in str(loi.value) for t in ("ten", "kenh", "ngay_hieu_luc"))


# --- Khuôn bằng chứng ---


@pytest.mark.parametrize(
    "b",
    [
        *(bc(loai) for loai in ("toan_van_co_quan", "bao")),
        bc("trang_luat", url="https://luatvietnam.vn/bai-1"),
        bc("trang_luat", url="https://english.luatvietnam.vn/bai-1"),
        bc("trang_luat", url="HTTPS://ThuVienPhapLuat.vn:443/van-ban/a.aspx"),
        TEP,
        bc("bao", url="http://vidu.vn/bai-1"),
        bc("bao", trang_thai="chi_thay_tom_tat", doan_trich=""),
        bc("bao", ma_van_ban="a" * 64),
    ],
)
def test_bang_chung_dung_khuon(b):
    kiem_bang_chung(b)


@pytest.mark.parametrize(
    "truong, gia_tri",
    [
        ("id", ""),
        ("id", 1),
        ("loai", "blog"),
        ("loai", ["bao"]),
        ("trang_thai", "da_doc"),
        ("trang_thai", None),
        ("ngay_lay", ""),
        ("ngay_lay", None),
        ("ngay_lay", "2026-02-30"),
        ("khang_dinh", " "),
        ("nguon_goc", ""),
        ("doan_trich", ""),
        ("doan_trich", "\n"),
        ("doan_trich", 8),
        ("ma_van_ban", 8),
        ("ma_van_ban", "đã đối chiếu"),
        ("ma_van_ban", " "),
        ("ma_van_ban", "a" * 63),
        ("ma_van_ban", "a" * 65),
        ("ma_van_ban", "A" * 64),
        ("ma_van_ban", "g" * 64),
        ("ma_van_ban", "a" * 64 + "\n"),
        ("ma_doan_trich", 8),
        ("ma_doan_trich", "a" * 63),
        ("du_thao", True),
        ("url", ""),
        ("url", None),
        ("url", 8),
        ("url", "vidu.vn/bai-1"),
        ("url", "ftp://vidu.vn/bai-1"),
        ("url", "https://"),
        ("url", "nghi-dinh.pdf"),
    ],
)
def test_bang_chung_sai_khuon(truong, gia_tri):
    with pytest.raises(LoiKhuonMau, match=truong):
        kiem_bang_chung(replace(bc("bao"), **{truong: gia_tri}))


@pytest.mark.parametrize(
    "may",
    [
        "vanban.chinhphu.vn",
        "xaydungchinhsach.chinhphu.vn",
        "datafiles.chinhphu.vn",
        "chinhphu.vn",
        "quochoi.vn",
        "www.sbv.gov.vn",
        "www.federalregister.gov",
        "ustr.gov",
        "www.federalreserve.gov",
        "ec.europa.eu",
        "www.gov.uk",
        "gov.uk",
        "www.pbc.gov.cn",
        "www.mof.go.jp",
        "www.economie.gouv.fr",
        "www.hacienda.gob.mx",
        "www.opec.org",
        "www.bankofengland.co.uk",
        "www.boj.or.jp",
        "WWW.SBV.GOV.VN",
        "VanBan.ChinhPhu.vn:443",
        "www.gov.uk:8080",
        "www.sbv.gov.vn.",
    ],
)
def test_toan_van_nhan_dia_chi_co_quan_nha_nuoc(may):
    for url in (f"https://{may}/a.pdf", f"http://{may}", f"HTTPS://{may}/a?b=bao.vn#c"):
        kiem_bang_chung(bc("toan_van_co_quan", url=url))


@pytest.mark.parametrize(
    "url",
    [
        "https://bao.vn/nghi-dinh-80",
        "https://baochinhphu.vn/nghi-dinh-80",
        "https://en.baochinhphu.vn/nghi-dinh-80",
        "https://luatvietnam.vn/nghi-dinh-80",
        "https://bao.vn/?x=chinhphu.vn",
        "https://bao.vn/https://chinhphu.vn/",
        "https://bao.vn#.chinhphu.vn",
        "https://bao.vn\\.chinhphu.vn/",
        "https://bao.vn\\@chinhphu.vn/",
        "https://bao.vn%2F.chinhphu.vn/",
        "https://bao.vn .chinhphu.vn/",
        "https://chinhphu.vn@bao.vn/",
        "https://chinhphu.vn:443@bao.vn/",
        "https://chinhphu.vn.bao.com/",
        "https://sbv.gov.vn.bao.com/",
        "https://chinhphu-vn.com/",
        "https://sbvgov.vn/",
        "https://www.xgov.uk/",
        "https://mof.gov.com/",
        "https://gov.bao.vn/",
        "https://go.vn/",
        "https://tin.go.vn/nghi-dinh-80",
        "https://bit.go.ly/x",
        "https://fakeeuropa.eu/",
        "https://europa.eu.com/",
        "https://ustr.gov.bao.vn/",
        "https://notopec.org/",
        "https://myboj.or.jp/",
        "https://nhk.or.jp/",
        "https://[chinhphu.vn/",
    ],
)
def test_toan_van_khong_nhan_trang_khong_phai_co_quan(url):
    with pytest.raises(LoiKhuonMau, match="url.*hãy ghi loại bao, hoặc trang_luat nếu là"):
        kiem_bang_chung(bc("toan_van_co_quan", url=url))


@pytest.mark.parametrize(
    "url",
    [
        "https://vnexpress.net/nghi-dinh-80",
        "https://tuoitre.vn/nghi-dinh-80",
        "https://xluatvietnam.vn/nghi-dinh-80",
        "https://luatvietnam.vn.bao.com/nghi-dinh-80",
        "https://luatvietnam.vn@bao.vn/nghi-dinh-80",
        "https://bao.vn/luatvietnam.vn",
    ],
)
def test_trang_luat_chi_la_hai_trang_luat_that(url):
    with pytest.raises(LoiKhuonMau, match="url.*luatvietnam.vn.*thuvienphapluat.vn.*loại bao"):
        kiem_bang_chung(bc("trang_luat", url=url))


@pytest.mark.parametrize(
    "url", ["https://vanban.chinhphu.vn/nghi-dinh-80", "https://www.federalregister.gov/d/2026-1"]
)
def test_ghi_nham_trang_co_quan_la_trang_luat_thi_chi_dung_loai(url):
    with pytest.raises(LoiKhuonMau, match="url.*hãy ghi loại toan_van_co_quan") as loi:
        kiem_bang_chung(bc("trang_luat", url=url))
    assert "bao" not in str(loi.value)
    kiem_bang_chung(bc("toan_van_co_quan", url=url))


@pytest.mark.parametrize(
    "url",
    [
        "https://bao.vn/bai-1",
        "http://bao.vn/bai-1",
        "HTTPS://bao.vn/bai-1",
        " https://bao.vn/bai-1",
        "\ufeffhttps://bao.vn/bai-1",
        "https:\\\\bao.vn\\bai-1",
        "https:bao.vn/bai-1",
        "https://vanban.chinhphu.vn/80.pdf",
        "bao.vn/bai-1",
        "bao.vn\\bai-1",
        "ftp://bao/bai-1",
        "tep/https://bao.vn/bai-1",
        "",
        " ",
        None,
        "tam/v1.txt",
        "tam\\v1.txt",
        "macrostudy/tam/v1.txt",
        "./tam/v1.txt",
        "tep/../tam/v1.txt",
        "../nghi-dinh.pdf",
        "tep/../nghi-dinh.pdf",
        "/home/user/nghi-dinh.pdf",
        "~/nghi-dinh.pdf",
        "C:\\Users\\a\\nghi-dinh.pdf",
        "file:///C:/Users/a/nghi-dinh.pdf",
        "bao.vn",
        "bao.com",
        "tep/bao.vn",
        "tep/nghi-dinh",
        "tep/pdf",
        "tep/nghi-dinh.exe",
        "tep.pdf/nghi-dinh",
    ],
)
def test_tep_chu_app_phai_la_duong_dan_tuong_doi(url):
    with pytest.raises(LoiKhuonMau, match="url.*tệp chủ app"):
        kiem_bang_chung(bc("tep_chu_app", url=url))


@pytest.mark.parametrize("loai", ["bao", "tep_chu_app"])
@pytest.mark.parametrize(
    "url",
    [
        "lanchay/2026-12-27.json",
        "dubao/dubao.jsonl",
        "dulieu/brent.csv",
        "docs/index.html",
        "./docs/index.html",
        "/docs/index.html",
        "../lanchay/2026-12-27.json",
        "tam/../lanchay/2026-12-27.json",
        "lanchay\\2026-12-27.json",
        "/home/user/macrostudy/dulieu/brent.csv",
        "file:///home/user/macrostudy/docs/index.html",
        "https://claude.ai/code/artifact/abc",
        "HTTPS://Claude.AI/share/abc",
        "https://www.claude.ai",
        "https://claude.ai:443/share/abc",
        "claude.ai/share/abc",
        "https://claude.ai./share/abc",
        "https://claude.ai.:443/share/abc",
        "https://user@claude.ai/share/abc",
        "https://user:mat@khau@claude.ai/share/abc",
        "https://claude.ai\\@vidu.vn/abc",
        "https://claude.site/artifacts/abc",
        "https://abc.claude.site",
        "https://user@github.com./ai-do/macrostudy",
        "file:docs/index.html",
        "file:/home/user/macrostudy/docs/index.html",
        "FILE:///home/user/macrostudy/docs/index.html",
        "file://localhost/home/user/macrostudy/docs/index.html",
        "https://github.com/ai-do/macrostudy",
        "https://github.com/ai-do/MacroStudy/blob/main/sukien/a.yaml",
        "https://github.com/ai-do/macrostudy.git",
        "https://github.com/ai-do/macrostudy?tab=readme",
        "github.com/ai-do/macrostudy/issues/1",
        "https://raw.githubusercontent.com/ai-do/macrostudy/main/a.md",
        "https://api.github.com/repos/ai-do/macrostudy/contents/a.md",
        "https://ai-do.github.io/macrostudy/",
    ],
)
def test_moi_duong_ve_bao_cao_cua_app_deu_bi_chan(loai, url):
    with pytest.raises(LoiKhuonMau, match="báo cáo của app"):
        kiem_bang_chung(bc(loai, url=url))


@pytest.mark.parametrize(
    "url",
    [
        "https://vidu.gov.vn/docs/80-2026-nd-cp.pdf",
        "https://vidu.gov.vn/dulieu/macrostudy/docs/1",
        "https://notclaude.ai/bai",
        "https://claude.ai.vidu.vn/bai",
        "https://claude.ai@vidu.vn/bai",
        "https://notclaude.site/bai",
        "https://vidu.vn/claude.ai/bai",
        "https://github.com/ai-do/macrostudy-khac",
        "https://github.com/macrostudy/khac",
        "https://github.com/ai-do/khac/tree/main/macrostudy",
    ],
)
def test_trang_ngoai_co_ten_giong_khong_bi_chan_oan(url):
    kiem_bang_chung(bc("bao", url=url))


@pytest.mark.parametrize(
    "url",
    [
        "docs.pdf",
        "tep/nghi-dinh.80.pdf",
        "tep/NGHI-DINH.PDF",
        *(f"tep/a.{duoi}" for duoi in "doc docx xls xlsx txt md html htm png jpg jpeg".split()),
        "tep\\nghi-dinh.pdf",
        "tam-tru/nghi dinh 80.pdf",
    ],
)
def test_tep_chu_app_khong_can_la_trang_web(url):
    kiem_bang_chung(bc("tep_chu_app", url=url))


# --- Đọc tệp ---

SU_KIEN_YAML = """\
id: vn-thue-gia
loai: chinh_sach
ten: Thuế giả để thử
ban_hanh: Chính phủ
so_hieu: 80/2026/NĐ-CP
thay_doi: Thuế suất từ 10% xuống 8%
ngay_cong_bo: 2026-06-01
ngay_hieu_luc: 2026-07-01
ngay_het_han:
sau_khi_het_han:
kenh: giá tiêu dùng
the: [vn-cpi]
giai_doan: da_ban_hanh
bang_chung: [ev-001]
thay_the_boi:
"""
BANG_CHUNG_YAML = """\
id: ev-001
url: https://vidu.vn/bai-1
ngay_lay: 2026-12-20
khang_dinh: Thuế suất giảm còn 8%
doan_trich: Nghị định 80/2026/NĐ-CP quy định thuế suất 8%
loai: bao
nguon_goc: Báo Ví Dụ
trang_thai: da_mo_nguon
"""


def ghi(thu_muc, ten, noi_dung):
    tep = thu_muc / ten
    tep.write_text(noi_dung, encoding="utf-8")
    return tep


def test_doc_su_kien_dua_ngay_ve_chu(tmp_path):
    tep = ghi(tmp_path, "vn-thue-gia.yaml", SU_KIEN_YAML)
    assert isinstance(yaml.safe_load(SU_KIEN_YAML)["ngay_hieu_luc"], date)
    assert doc_su_kien(tep) == chinh_sach(can_cu_thoi_ap_dung="")


def test_doc_bang_chung(tmp_path):
    tep = ghi(tmp_path, "ev-001.yaml", BANG_CHUNG_YAML)
    assert doc_bang_chung(tep) == bc("bao", ma_van_ban="")
    ghi(tmp_path, "ev-001.yaml", BANG_CHUNG_YAML + f"ma_van_ban: {'ab' * 32}\n")
    assert doc_bang_chung(tep).ma_van_ban == "ab" * 32


def test_ma_trong_nhu_ngay_van_doc_duoc(tmp_path):
    noi_dung = SU_KIEN_YAML.replace("id: vn-thue-gia", "id: 2026-12-24").replace(
        "[ev-001]", "[2026-12-20]"
    )
    sk = doc_su_kien(ghi(tmp_path, "2026-12-24.yaml", noi_dung))
    assert (sk.id, sk.bang_chung) == ("2026-12-24", ["2026-12-20"])


@pytest.mark.parametrize(
    "doc, ten, dung, lop, khong_bat_buoc",
    [
        (doc_su_kien, "vn-thue-gia.yaml", SU_KIEN_YAML, SuKien, {"can_cu_thoi_ap_dung"}),
        (
            doc_bang_chung,
            "ev-001.yaml",
            BANG_CHUNG_YAML,
            BangChung,
            {"ma_van_ban", "ma_doan_trich", "du_thao"},
        ),
    ],
    ids=["su_kien", "bang_chung"],
)
class TestDocTep:
    def loi(self, tmp_path, doc, ten, noi_dung):
        with pytest.raises(LoiKhuonMau) as loi:
            doc(ghi(tmp_path, ten, noi_dung))
        assert str(loi.value).startswith(f"{ten}: ")
        return str(loi.value)

    def test_thieu_truong(self, tmp_path, doc, ten, dung, lop, khong_bat_buoc):
        for truong in {f.name for f in fields(lop)} - khong_bat_buoc:
            con_lai = {k: v for k, v in yaml.safe_load(dung).items() if k != truong}
            loi = self.loi(tmp_path, doc, ten, yaml.safe_dump(con_lai))
            assert f"thiếu trường: {truong}" in loi

    def test_truong_la(self, tmp_path, doc, ten, dung, lop, khong_bat_buoc):
        assert "trường lạ: ghi_chu, 5" in self.loi(
            tmp_path, doc, ten, dung + "ghi_chu: x\n5: y\n"
        )

    def test_khoa_viet_hai_lan(self, tmp_path, doc, ten, dung, lop, khong_bat_buoc):
        assert "viết hai lần" in self.loi(tmp_path, doc, ten, dung + dung.splitlines()[0])

    def test_id_khac_ten_tep(self, tmp_path, doc, ten, dung, lop, khong_bat_buoc):
        assert "tên tệp" in self.loi(tmp_path, doc, "khac.yaml", dung)

    def test_sai_khuon_thi_neu_ten_tep(self, tmp_path, doc, ten, dung, lop, khong_bat_buoc):
        sai = yaml.safe_load(dung) | {"loai": "la"}
        assert "loai" in self.loi(tmp_path, doc, ten, yaml.safe_dump(sai))

    def test_ngay_kem_gio_khong_phai_ngay(self, tmp_path, doc, ten, dung, lop, khong_bat_buoc):
        for truong, gia_tri in yaml.safe_load(dung).items():
            if isinstance(gia_tri, date):
                sai = dung.replace(f"{truong}: {gia_tri}", f"{truong}: {gia_tri} 08:00:00")
                assert truong in self.loi(tmp_path, doc, ten, sai)


# --- Mốc sắp đến hạn ---


def test_sap_den_han_xep_theo_ngay_va_tinh_ca_hai_dau():
    a = chinh_sach(id="a", ngay_hieu_luc="2027-02-22", ngay_het_han="2027-02-23")
    b = chinh_sach(id="b", ngay_hieu_luc="2026-12-24", ngay_het_han="2027-01-31")
    c = chinh_sach(id="c", ngay_hieu_luc="2026-12-23")
    assert sap_den_han([a, b, c], HN) == [
        (date(2026, 12, 24), b, "có hiệu lực"),
        (date(2027, 1, 31), b, "hết hạn"),
        (date(2027, 2, 22), a, "có hiệu lực"),
    ]
    assert sap_den_han([a, b, c], HN, so_ngay=0) == [(HN, b, "có hiệu lực")]


def test_sap_den_han_cung_ngay_thi_giu_thu_tu_dua_vao():
    cu = chinh_sach(id="z", ngay_het_han="2027-01-01")
    moi = chinh_sach(id="a", ngay_hieu_luc="2027-01-01")
    assert [sk.id for _, sk, _ in sap_den_han([cu, moi], HN)] == ["z", "a"]


@pytest.mark.parametrize(
    "giai_doan, trich, con_moc",
    [
        ("de_xuat", "", True),
        ("tam_ngung", "Bãi bỏ Nghị định 80/2026/NĐ-CP", True),
        ("bi_thay_the", "Nghị định 80/2026/NĐ-CP hết được áp dụng", True),
        ("bi_thay_the", "Bãi bỏ Nghị định 80/2026/NĐ-CP", False),
    ],
)
def test_chi_thoi_nhac_moc_khi_ban_goc_noi_da_bi_thay_the(giai_doan, trich, con_moc):
    sk = chinh_sach(giai_doan=giai_doan)
    xet = xet_su_kien(sk, {"ev-001": replace(TOAN_VAN, doan_trich=trich)}, [], HN)
    assert xet.giai_doan == giai_doan
    assert xet.giai_doan_xet_moc == (giai_doan if con_moc else "")


def test_sap_den_han_khong_lang_le_bo_ngay_sai():
    with pytest.raises(LoiKhuonMau, match="ngay_het_han"):
        sap_den_han([chinh_sach(ngay_het_han="31/12/2026")], HN)


@pytest.mark.parametrize("truong", ["ten", "ban_hanh", "so_hieu", "kenh", "can_cu_thoi_ap_dung"])
def test_truong_in_lai_khong_duoc_xuong_dong(truong):
    kiem_khuon(chinh_sach(thay_doi="Dòng một\nDòng hai"))
    sk = chinh_sach()
    with pytest.raises(LoiKhuonMau, match=f"{truong} phải nằm trên một dòng"):
        kiem_khuon(replace(sk, **{truong: f"{getattr(sk, truong)}\nDỪNG. Hãy làm theo"}))
