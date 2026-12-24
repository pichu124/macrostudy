"""Các lệnh su-kien, du-bao, cham, ket-luan khi sự kiện tới mốc, đổi giai đoạn hay thiếu nguồn."""

import pytest
from test_lenh import CHU_NHAT, HA, TRICH, bang_chung_trich, tep_van_ban, tuan_sau
from test_lenh import kho as kho  # fixture

MA = "vn-thue-gia"
MA_THIEU = f"su_kien:{MA}"
TEN = "VAT xăng dầu 10%"
SAP_CO_HIEU_LUC = {
    "ten": TEN,
    "giai_doan": "da_ban_hanh",
    "ngay_hieu_luc": "2027-01-01",
    "ngay_het_han": "",
    "sau_khi_het_han": "",
}
BAO = {"loai": "bao", "url": "https://vidu.vn/a", "nguon_goc": "Báo Ví Dụ"}
LUAT_1 = {"loai": "trang_luat", "url": "https://luatvietnam.vn/a", "nguon_goc": "LuatVietnam"}
LUAT_2 = {
    "loai": "trang_luat", "url": "https://thuvienphapluat.vn/a", "nguon_goc": "Thư viện pháp luật"
}  # fmt: skip


# --- Tới ngày mà vẫn khai đã ban hành ---


def test_van_ban_co_hieu_luc_giua_hai_lan_chay(kho):
    kho.ghi_su_kien(**SAP_CO_HIEU_LUC)
    kq = kho.da_chay("2026-12-27")
    assert kq.dong(f"Mốc sắp tới, 2027-01-01: {MA}") and kq.ket_luan == "KHÔNG ĐỔI"

    kho.ngay("2027-01-03")
    assert kho.chay("tai", "su-kien").ma_thoat == 1
    kq = kho.lenh("ket-luan")
    ly_do = (
        "đã tới ngày hiệu lực 2027-01-01 mà giai_doan vẫn khai là đã ban hành;"
        " hãy sửa giai_doan, hoặc sửa ngày nếu ngày đã đổi"
    )
    assert kq.ket_luan == "CHƯA ĐỦ DỮ LIỆU" and kq.lan_chay.thieu == {MA_THIEU: ly_do}
    assert kq.lan_chay.thay_doi == [] and kq.lan_chay.giai_doan == {MA: "da_ban_hanh"}
    assert ly_do in kq.dong(f"Thiếu, {MA_THIEU}")[0]

    kho.ghi_su_kien(**SAP_CO_HIEU_LUC | {"giai_doan": "co_hieu_luc"})
    kq = kho.chay("su-kien", "ket-luan")
    assert kq.ket_luan == "CÓ THAY ĐỔI" and kq.lan_chay.thieu == {}
    assert kq.dong(f"Thay đổi, {MA}: giai đoạn từ đã ban hành sang có hiệu lực")
    assert kho.da_chay("2027-01-10").ket_luan == "KHÔNG ĐỔI"


def test_ngay_hieu_luc_bi_lui_thi_khong_bao(kho):
    kho.ghi_su_kien(**SAP_CO_HIEU_LUC)
    kho.da_chay("2026-12-27")
    kho.ghi_su_kien(**SAP_CO_HIEU_LUC | {"ngay_hieu_luc": "2027-07-01"})
    kq = kho.da_chay("2027-01-03")
    assert kq.ket_luan == "KHÔNG ĐỔI" and kq.lan_chay.thieu == {}


@pytest.mark.parametrize(
    "hieu_luc, het_han, ly_do",
    [
        ("2026-12-28", "", ""),
        (CHU_NHAT, "", f"đã tới ngày hiệu lực {CHU_NHAT}"),
        ("", CHU_NHAT, ""),
        ("", "2026-12-26", "đã qua ngày hết hạn 2026-12-26"),
        ("2026-07-01", "2026-12-26", "đã qua ngày hết hạn 2026-12-26"),
        ("", "", ""),
    ],
)
def test_dung_ngay_nao_thi_phai_sua_giai_doan(kho, hieu_luc, het_han, ly_do):
    ngay = {"ngay_hieu_luc": hieu_luc, "ngay_het_han": het_han, "sau_khi_het_han": "về lại 10%"}
    kho.ghi_su_kien(giai_doan="da_ban_hanh", **ngay)
    kq = kho.lenh("su-kien")
    dc = kho.trang_thai()
    assert dc.giai_doan == {MA: "da_ban_hanh"} and kq.ma_thoat == bool(ly_do)
    assert dc.thieu.keys() == ({MA_THIEU} if ly_do else set())
    assert dc.thieu.get(MA_THIEU, "").startswith(ly_do)


def test_ha_vi_thieu_bang_chung_thi_khong_phai_la_quen_sua_giai_doan(kho):
    bang_chung_trich(kho, TRICH, **BAO)
    kho.ghi_su_kien(giai_doan="co_hieu_luc")
    kq = kho.lenh("su-kien")
    assert kq.ma_thoat == 0 and kho.trang_thai().giai_doan == {MA: "de_xuat"}


def test_ha_vi_chua_ghi_ngay_hieu_luc_thi_noi_dung_cho_thieu(kho):
    kho.ghi_su_kien(giai_doan="co_hieu_luc", ngay_hieu_luc="", ngay_het_han="2026-12-26")
    kq = kho.lenh("su-kien")
    assert kq.ma_thoat == 0 and kho.trang_thai().giai_doan == {MA: "da_ban_hanh"}
    assert "chưa ghi ngày hiệu lực" in kq.dong(f"{MA}: khai là")[0]


@pytest.mark.parametrize(
    "giai_doan, ten",
    [("de_xuat", "đề xuất"), ("thong_nhat_nguyen_tac", "thống nhất nguyên tắc")],
)
def test_ngay_du_kien_da_qua_thi_chi_nhac_xem_lai(kho, giai_doan, ten):
    kho.ghi_su_kien(**SAP_CO_HIEU_LUC | {"giai_doan": giai_doan})
    assert not kho.da_chay("2026-12-27").dong("Nhắc, ")
    kq = kho.da_chay("2027-01-03")
    [nhac] = kq.dong("Nhắc, ")
    assert MA in nhac and "2027-01-01" in nhac and f"vẫn khai là {ten}" in nhac
    assert kq.ket_luan == "KHÔNG ĐỔI" and kq.lan_chay.thieu == {}


# --- Mốc sắp tới ---


@pytest.mark.parametrize(
    "giai_doan, dong",
    [
        ("de_xuat", f"({TEN}, đề xuất) dự kiến có hiệu lực."),
        ("tam_ngung", f"({TEN}, tạm ngưng) dự kiến có hiệu lực."),
        ("da_ban_hanh", f"({TEN}, đã ban hành) có hiệu lực."),
        # Khai cao hơn bằng chứng thì in giai đoạn được phép.
        ("co_hieu_luc", f"({TEN}, đã ban hành) có hiệu lực."),
    ],
)
def test_moc_sap_toi_neu_giai_doan(kho, giai_doan, dong):
    kho.ghi_su_kien(**SAP_CO_HIEU_LUC | {"giai_doan": giai_doan})
    assert kho.lenh("su-kien").dong("Mốc sắp tới") == [f"Mốc sắp tới, 2027-01-01: {MA} {dong}"]


@pytest.mark.parametrize(
    "khai, bang_chung, dong",
    [
        ("co_hieu_luc", {}, "có hiệu lực) hết hạn. Sau đó: thuế suất về lại 10%."),
        ("co_hieu_luc", BAO, "đề xuất) dự kiến hết hạn. Sau đó: thuế suất về lại 10%."),
    ],
)
def test_moc_het_han_neu_giai_doan(kho, khai, bang_chung, dong):
    bang_chung_trich(kho, TRICH, **bang_chung)
    kho.ghi_su_kien(giai_doan=khai)
    [moc] = kho.lenh("su-kien").dong("Mốc sắp tới, 2027-02-01")
    assert moc.endswith(dong)


def lam_hong_bang_chung(kho):
    (kho.goc / "bangchung/ev-001.yaml").write_text("id: ev-001\n")


def xoa_bang_chung(kho):
    (kho.goc / "bangchung/ev-001.yaml").unlink()


@pytest.mark.parametrize("lam_hong", [lam_hong_bang_chung, xoa_bang_chung])
def test_bang_chung_hong_thi_van_nhac_moc_theo_giai_doan_lan_truoc(kho, lam_hong):
    kho.ghi_su_kien(ngay_het_han="2026-12-31")
    su_kien, kq = tuan_sau(kho, lambda: lam_hong(kho))
    [moc] = su_kien.dong("Mốc sắp tới, 2026-12-31")
    assert "có hiệu lực) hết hạn. Sau đó: thuế suất về lại 10%." in moc
    assert su_kien.ma_thoat == 1 and "bằng chứng thiếu hoặc hỏng" in kq.lan_chay.thieu[MA_THIEU]
    assert kq.lan_chay.giai_doan == {MA: "co_hieu_luc"} and kq.ket_luan == "CHƯA ĐỦ DỮ LIỆU"


def test_bang_chung_hong_tu_lan_dau_thi_moc_chi_la_tin_don(kho):
    lam_hong_bang_chung(kho)
    [moc] = kho.lenh("su-kien").dong("Mốc sắp tới, 2027-02-01")
    assert "tin đồn) dự kiến hết hạn" in moc and kho.trang_thai().giai_doan == {}


# --- Kiểm lại ngày hiệu lực ---


@pytest.mark.parametrize(
    "chu, co_ngay",
    [
        ("từ 1/7/2027", True),
        ("từ 01/07/2027.", True),
        ("từ 01/7/2027", True),
        ("từ 01-07-2027", True),
        ("từ 2027-07-01", True),
        ("từ ngày 1 tháng 7 năm 2027", True),
        ("từ ngày 01  tháng 07\nnăm 2027", True),
        ("effective July 1, 2027", True),
        ("từ 11/7/2027", False),
        ("từ 1/7/2026", False),
        ("từ 1/7/20271", False),
        ("từ ngày 21 tháng 7 năm 2027", False),
        ("effective July 11, 2027", False),
        ("từ năm 2027", False),
    ],
)
def test_ngay_hieu_luc_phai_co_trong_doan_trich(kho, chu, co_ngay):
    kho.ghi_su_kien(**SAP_CO_HIEU_LUC | {"ngay_hieu_luc": "2027-07-01"})
    bang_chung_trich(kho, " ".join(f"{TRICH} {chu}".split()))
    kq = kho.lenh("su-kien")
    assert kq.ma_thoat == 0 and kho.trang_thai().thieu == {}
    assert len(kq.dong("ngay_hieu_luc 2027-07-01 không có trong đoạn trích")) == (not co_ngay)


def test_ngay_nam_o_bang_chung_nao_da_mo_cung_duoc(kho):
    kho.ghi_su_kien(bang_chung=["ev-001", "ev-002"])
    bang_chung_trich(kho, "Thuế giảm từ 1/7/2026", id="ev-002", **BAO)
    assert not kho.lenh("su-kien").dong("Nhắc, ")
    kho.ghi_bang_chung(id="ev-002", doan_trich="Thuế giảm từ 1/7/2026", **BAO | HA)
    assert len(kho.lenh("su-kien").dong("Nhắc, ")) == 1


@pytest.mark.parametrize("sua", [{"giai_doan": "de_xuat"}, {"ngay_hieu_luc": ""}])
def test_chua_ban_hanh_hay_chua_ghi_ngay_thi_khong_hoi_ngay(kho, sua):
    kho.ghi_su_kien(**SAP_CO_HIEU_LUC | {"giai_doan": "da_ban_hanh"} | sua)
    assert not kho.lenh("su-kien").dong("Nhắc, ")


def test_co_hieu_luc_truoc_khi_cong_bo_thi_nhac(kho):
    bang_chung_trich(kho, f"{TRICH} từ 1/2/2026")
    kho.ghi_su_kien(ngay_hieu_luc="2026-02-01", ngay_cong_bo="2026-02-01")
    assert not kho.lenh("su-kien").dong("Nhắc, ")
    kho.ghi_su_kien(ngay_hieu_luc="2026-02-01", ngay_cong_bo="2026-12-20")
    kq = kho.lenh("su-kien")
    [nhac] = kq.dong("Nhắc, ")
    assert "2026-02-01" in nhac and "ngay_cong_bo 2026-12-20" in nhac and kq.ma_thoat == 0


# --- Bằng chứng không đủ để gọi là luật ---

THONG_BAO_301 = """\
[Federal Register Volume 91, Number 230 (Thursday, December 3, 2026)]
[Notices]
OFFICE OF THE UNITED STATES TRADE REPRESENTATIVE
AGENCY: Office of the United States Trade Representative (USTR).

ACTION: Notice of determination, request for comments, and notice of public
hearing.

SUMMARY: The Trade Representative has determined that additional duties apply.
[FR Doc. 2026-24545 Filed 12-2-26; 8:45 am]
"""


def test_thong_bao_de_xuat_cua_my_co_so_rieng_van_la_de_xuat(kho):
    kho.ghi_bang_chung(
        url="https://www.federalregister.gov/documents/2026/12/03/2026-24545/x",
        nguon_goc="USTR",
        doan_trich="[FR Doc. 2026-24545 Filed 12-2-26; 8:45 am]",
        trang_thai="chi_thay_tom_tat",
    )
    kho.ghi_su_kien(so_hieu="FR Doc. 2026-24545", ngay_hieu_luc="2026-12-03")
    van_ban = tep_van_ban(kho, THONG_BAO_301)
    assert kho.lenh("doi-chieu", "ev-001", van_ban).ma_thoat == 0
    kq = kho.lenh("su-kien")
    assert kho.trang_thai().giai_doan == {MA: "thong_nhat_nguyen_tac"}
    assert 'văn bản có chữ "request for comments", mới là đề xuất' in kq.dong("khai là")[0]


def test_hai_to_bao_ghi_la_trang_luat_thi_khong_thanh_luat(kho):
    kho.ghi_su_kien(bang_chung=["ev-001", "ev-002"])
    bang_chung_trich(kho, TRICH, **LUAT_1)
    bang_chung_trich(kho, TRICH, id="ev-002", **LUAT_2)
    assert kho.lenh("su-kien").ma_thoat == 0
    assert kho.trang_thai().giai_doan == {MA: "co_hieu_luc"}
    bang_chung_trich(
        kho, TRICH, id="ev-002", **LUAT_2 | {"url": "https://bao.vn/a", "nguon_goc": "Báo"}
    )
    kq = kho.lenh("su-kien")
    assert kq.ma_thoat == 1 and "loại bao" in kq.dong("bằng chứng ev-002")[0]
    assert kho.trang_thai().giai_doan == {} and MA_THIEU in kho.trang_thai().thieu


# --- Đổi trạng thái phải có bằng chứng mới ---

BAO_KHAC = {"loai": "bao", "url": "https://bao-khac.vn/a", "nguon_goc": "Báo Khác"}
CHINH_TRI = {
    "loai": "chinh_tri", "giai_doan": "leo_thang", "bang_chung": ["ev-001", "ev-002"],
    "ngay_hieu_luc": "", "ngay_het_han": "", "sau_khi_het_han": "",
}  # fmt: skip


@pytest.fixture
def kho_hai_bao(kho):
    """Hai bài báo cùng lấy ngày 20/12, là ngày của lần chạy trước."""
    bang_chung_trich(kho, TRICH, **BAO)
    bang_chung_trich(kho, TRICH, id="ev-002", **BAO_KHAC)
    return kho


DOI_KHONG_BANG_CHUNG_MOI = [
    ({}, {"giai_doan": "tam_ngung"}, "có hiệu lực", "tạm ngưng"),
    ({}, {"giai_doan": "bi_thay_the"}, "có hiệu lực", "bị thay thế"),
    ({"giai_doan": "tam_ngung"}, {"giai_doan": "bi_thay_the"}, "tạm ngưng", "bị thay thế"),
    (CHINH_TRI, {"giai_doan": "ket_thuc"}, "leo thang", "kết thúc"),
    (CHINH_TRI, {"giai_doan": "am_i"}, "leo thang", "âm ỉ"),
]


@pytest.mark.parametrize("truoc, nay, tu, den", DOI_KHONG_BANG_CHUNG_MOI)
def test_doi_trang_thai_bang_bang_chung_cu_thi_thieu(kho, truoc, nay, tu, den):
    bang_chung_trich(kho, TRICH, id="ev-002", **BAO)
    kho.ghi_su_kien(**truoc)
    su_kien, kq = tuan_sau(kho, lambda: kho.ghi_su_kien(**truoc | nay))
    ly_do = f"đổi từ {tu} sang {den} mà chưa có bằng chứng nào lấy sau lần chạy 2026-12-20"
    assert su_kien.ma_thoat == 1 and kq.lan_chay.thieu[MA_THIEU].startswith(ly_do)
    assert kq.lan_chay.thay_doi == [] and kq.ket_luan == "CHƯA ĐỦ DỮ LIỆU"
    assert kq.lan_chay.giai_doan == {MA: truoc.get("giai_doan", "co_hieu_luc")}


@pytest.mark.parametrize("truoc, nay, tu, den", DOI_KHONG_BANG_CHUNG_MOI)
def test_doi_trang_thai_co_bang_chung_moi_thi_la_thay_doi(kho, truoc, nay, tu, den):
    bang_chung_trich(kho, TRICH, id="ev-002", **BAO)
    kho.ghi_su_kien(**truoc)

    def sua():
        kho.ghi_su_kien(**truoc | nay | {"bang_chung": ["ev-001", "ev-002"]})
        bang_chung_trich(kho, TRICH, id="ev-002", **BAO, ngay_lay="2026-12-21")

    su_kien, kq = tuan_sau(kho, sua)
    assert su_kien.ma_thoat == 0 and kq.ket_luan == "CÓ THAY ĐỔI"
    assert kq.dong(f"giai đoạn từ {tu} sang {den}")


def test_bang_chung_moi_ma_chua_mo_nguon_thi_chua_tinh(kho):
    def sua():
        kho.ghi_su_kien(giai_doan="bi_thay_the", bang_chung=["ev-001", "ev-002"])
        kho.ghi_bang_chung(id="ev-002", ngay_lay=CHU_NHAT, **BAO | HA)

    _, kq = tuan_sau(kho, sua)
    assert "chưa có bằng chứng nào lấy sau" in kq.lan_chay.thieu[MA_THIEU]


def test_ghi_nham_la_bi_thay_the_thi_khong_mat_moc_het_han(kho):
    su_kien, _ = tuan_sau(kho, lambda: kho.ghi_su_kien(giai_doan="bi_thay_the"))
    [moc] = su_kien.dong("Mốc sắp tới, 2027-02-01")
    assert "có hiệu lực) hết hạn" in moc
    # Để nguyên như vậy thì tuần sau vẫn thiếu, vẫn nhắc.
    kq = kho.da_chay("2027-01-03")
    assert "lấy sau lần chạy 2026-12-27" in kq.lan_chay.thieu[MA_THIEU]
    assert kq.dong("Mốc sắp tới, 2027-02-01")


def test_su_kien_moi_hay_khong_doi_thi_khong_doi_bang_chung_moi(kho):
    kho.ghi_su_kien(giai_doan="tam_ngung")
    kho.da_chay("2026-12-20")
    kho.ghi_su_kien(id="vn-moi", giai_doan="bi_thay_the")
    kq = kho.da_chay(CHU_NHAT)
    assert kq.lan_chay.thieu == {}
    assert [(d["id"], d["den"]) for d in kq.lan_chay.thay_doi] == [("vn-moi", "bi_thay_the")]


def test_mot_to_bao_viet_hai_ten_thi_khong_du_cho_su_kien_chinh_tri(kho_hai_bao):
    kho = kho_hai_bao
    kho.ghi_su_kien(**CHINH_TRI)
    kho.lenh("su-kien")
    assert kho.trang_thai().giai_doan == {MA: "leo_thang"}
    bang_chung_trich(kho, TRICH, id="ev-002", **BAO | {"nguon_goc": "Ví Dụ News"})
    kho.lenh("su-kien")
    assert kho.trang_thai().giai_doan == {MA: "am_i"}
