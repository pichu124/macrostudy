"""Các lệnh su-kien, du-bao, cham, ket-luan khi sự kiện tới mốc, đổi giai đoạn hay thiếu nguồn."""

import json

import pytest
from test_lenh import (
    APP,
    CHU_NHAT,
    DU_BAO,
    HA,
    LAN_DAU,
    NSO,
    TRICH,
    bang_chung_trich,
    brent,
    dong_da_cham,
    mo_ta,
    tep_van_ban,
    trang_cpi,
    tuan_sau,
)
from test_lenh import kho as kho  # fixture
from test_lenh import kho_co_cpi as kho_co_cpi  # fixture

MA = "vn-thue-gia"
MA_THIEU = f"su_kien:{MA}"
TEN = "VAT xăng dầu 10%"
TEN_GIA = "Thuế giả để thử"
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
    assert kq.dong(f"Mốc sắp tới, 2027-01-01: {MA}") and kq.ket_luan == LAN_DAU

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
    assert kq.dong(f"Thay đổi, {MA} ({TEN}): giai đoạn từ đã ban hành sang có hiệu lực")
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


@pytest.mark.parametrize("khai", ["da_ban_hanh", "co_hieu_luc", "het_han"])
def test_ha_vi_chua_ghi_ngay_hieu_luc_thi_noi_dung_cho_thieu(kho, khai):
    kho.ghi_su_kien(giai_doan=khai, ngay_hieu_luc="", ngay_het_han="2026-12-26")
    kq = kho.lenh("su-kien")
    assert kq.ma_thoat == 1 and kho.trang_thai().giai_doan == {MA: "da_ban_hanh"}
    assert kho.trang_thai().thieu == {
        MA_THIEU: "đã qua ngày hết hạn 2026-12-26 mà chưa ghi ngay_hieu_luc nên chỉ được tính là"
        " đã ban hành; hãy ghi ngay_hieu_luc và khai giai_doan là het_han, hoặc sửa ngày nếu ngày"
        " đã đổi"
    }
    if khai != "da_ban_hanh":
        assert "chưa ghi ngày hiệu lực" in kq.dong(f"{MA}: khai là")[0]


def test_chua_ghi_ngay_hieu_luc_ma_chua_het_han_thi_khong_thieu(kho):
    kho.ghi_su_kien(giai_doan="co_hieu_luc", ngay_hieu_luc="", ngay_het_han=CHU_NHAT)
    assert kho.lenh("su-kien").ma_thoat == 0 and kho.trang_thai().thieu == {}


def test_luat_het_han_ma_chua_ghi_ngay_hieu_luc_thi_khong_im_lang(kho):
    het_han = {"ngay_hieu_luc": "", "ngay_het_han": "2026-12-26", "sau_khi_het_han": "về lại 10%"}
    kho.ghi_su_kien(giai_doan="da_ban_hanh", **het_han)
    assert kho.da_chay("2026-12-20").ket_luan == LAN_DAU
    assert kho.da_chay("2026-12-27").ket_luan == "CHƯA ĐỦ DỮ LIỆU"

    # Mới sửa giai đoạn thì vẫn thiếu, tuần sau cũng vậy.
    kho.ghi_su_kien(giai_doan="het_han", **het_han)
    for ngay in ("2026-12-27", "2027-01-03"):
        kq = kho.da_chay(ngay)
        assert kq.ket_luan == "CHƯA ĐỦ DỮ LIỆU"
        assert "hãy ghi ngay_hieu_luc" in kq.lan_chay.thieu[MA_THIEU]

    # Làm đủ như lời báo thì ra thay đổi, rồi yên.
    kho.ghi_su_kien(giai_doan="het_han", **het_han | {"ngay_hieu_luc": "2026-07-01"})
    kq = kho.da_chay("2027-01-03")
    assert kq.ket_luan == "CÓ THAY ĐỔI" and kq.lan_chay.thieu == {}
    assert kq.dong(f"Thay đổi, {MA} ({TEN_GIA}): giai đoạn từ đã ban hành sang hết hạn")
    assert kho.da_chay("2027-01-10").ket_luan == "KHÔNG ĐỔI"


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


@pytest.mark.parametrize("lam_hong", [lam_hong_bang_chung, xoa_bang_chung])
def test_het_bi_thay_the_ma_bang_chung_hong_thi_nhac_moc_theo_giai_doan_da_khai(kho, lam_hong):
    kho.ghi_su_kien(giai_doan="bi_thay_the")

    def sua():
        kho.ghi_su_kien()
        lam_hong(kho)

    su_kien, kq = tuan_sau(kho, sua)
    assert "bằng chứng thiếu hoặc hỏng" in kq.lan_chay.thieu[MA_THIEU]
    [moc] = su_kien.dong("Mốc sắp tới, 2027-02-01")
    assert "có hiệu lực) hết hạn" in moc


@pytest.mark.parametrize(
    "nay, ten",
    [("tam_ngung", "tạm ngưng) dự kiến hết hạn"), ("co_hieu_luc", "có hiệu lực) hết hạn")],
)
def test_het_bi_thay_the_ma_chua_co_bang_chung_moi_thi_van_nhac_moc(kho, nay, ten):
    kho.ghi_su_kien(giai_doan="bi_thay_the")
    su_kien, kq = tuan_sau(kho, lambda: kho.ghi_su_kien(giai_doan=nay))
    assert "chưa có bằng chứng nào lấy sau" in kq.lan_chay.thieu[MA_THIEU]
    [moc] = su_kien.dong("Mốc sắp tới, 2027-02-01")
    assert ten in moc


def test_bang_chung_hong_tu_lan_dau_thi_moc_chi_la_tin_don(kho):
    lam_hong_bang_chung(kho)
    [moc] = kho.lenh("su-kien").dong("Mốc sắp tới, 2027-02-01")
    assert "tin đồn) dự kiến hết hạn" in moc and kho.trang_thai().giai_doan == {}


@pytest.mark.parametrize(
    "truoc, ten",
    [
        ("co_hieu_luc", "có hiệu lực) hết hạn"),
        ("tam_ngung", "tạm ngưng) dự kiến hết hạn"),
        # Lần trước đã bị thay thế thì mốc vẫn phải còn, theo giai đoạn được phép hôm nay.
        ("bi_thay_the", "phát tín hiệu) dự kiến hết hạn"),
    ],
)
def test_bang_chung_kem_di_thi_moc_van_theo_giai_doan_lan_truoc(kho, truoc, ten):
    kho.ghi_su_kien(giai_doan=truoc)
    su_kien, kq = tuan_sau(kho, lambda: kho.ghi_bang_chung(**HA))
    assert "không còn đủ" in kq.lan_chay.thieu[MA_THIEU]
    [moc] = su_kien.dong("Mốc sắp tới, 2027-02-01")
    assert ten in moc


# --- Mốc đã qua ---

MOC = [
    ({"ngay_hieu_luc": "2027-01-01"}, "đã tới ngày hiệu lực 2027-01-01"),
    ({"ngay_het_han": "2027-01-02"}, "ngày hết hạn 2027-01-02"),
]


@pytest.mark.parametrize("khai", ["da_ban_hanh", "co_hieu_luc", "het_han"])
@pytest.mark.parametrize("ngay, noi_ve", MOC)
def test_thieu_bang_chung_ma_moc_da_qua_thi_nhac(kho, khai, ngay, noi_ve):
    bang_chung_trich(kho, TRICH, **BAO)
    kho.ghi_su_kien(**{"giai_doan": khai, "ngay_hieu_luc": "", "ngay_het_han": ""} | ngay)
    assert not kho.da_chay("2026-12-27").dong("Nhắc, ")
    kq = kho.da_chay("2027-01-03")
    [nhac] = kq.dong("Nhắc, ")
    assert MA in nhac and noi_ve in nhac and "thiếu bằng chứng" in nhac and "đề xuất" in nhac
    assert kq.lan_chay.thieu == {} and kq.ket_luan == "KHÔNG ĐỔI"


@pytest.mark.parametrize(
    "ngay, noi_ve",
    [
        *MOC,
        # Đúng ngày chạy thì nhắc luôn hôm đó.
        ({"ngay_hieu_luc": "2027-01-03"}, "ngày hiệu lực 2027-01-03"),
        ({"ngay_het_han": "2027-01-03"}, "ngày hết hạn 2027-01-03"),
    ],
)
def test_dang_tam_ngung_ma_moc_vua_qua_thi_nhac_dung_mot_lan(kho, ngay, noi_ve):
    kho.ghi_su_kien(**{"giai_doan": "tam_ngung", "ngay_hieu_luc": "", "ngay_het_han": ""} | ngay)
    assert not kho.da_chay("2026-12-27").dong("Nhắc, ")
    kq = kho.da_chay("2027-01-03")
    [nhac] = kq.dong("Nhắc, ")
    assert MA in nhac and noi_ve in nhac and "tạm ngưng" in nhac
    assert kq.lan_chay.thieu == {} and kq.ket_luan == "KHÔNG ĐỔI"
    assert not kho.da_chay("2027-01-10").dong("Nhắc, ")


def test_tam_ngung_co_moc_qua_tu_lau_thi_khong_nhac(kho):
    kho.ghi_su_kien(giai_doan="tam_ngung")  # có hiệu lực từ 1/7/2026
    for ngay in ("2026-12-20", CHU_NHAT):
        assert not kho.da_chay(ngay).dong("Nhắc, ")


@pytest.mark.parametrize("ngay", [ngay for ngay, _ in MOC])
def test_da_bi_thay_the_ma_moc_vua_qua_thi_khong_nhac(kho, ngay):
    kho.ghi_su_kien(**{"giai_doan": "bi_thay_the", "ngay_hieu_luc": "", "ngay_het_han": ""} | ngay)
    kho.da_chay("2026-12-27")
    kq = kho.da_chay("2027-01-03")
    assert not kq.dong("Nhắc, ") and kq.ket_luan == "KHÔNG ĐỔI"


@pytest.mark.parametrize("lam_hong", [xoa_bang_chung, lambda kho: kho.ghi_bang_chung(**HA)])
def test_tam_ngung_dang_thieu_bang_chung_thi_van_nhac_moc_vua_qua(kho, lam_hong):
    kho.ghi_su_kien(giai_doan="tam_ngung", ngay_hieu_luc="2027-01-01")
    kho.da_chay("2026-12-27")
    lam_hong(kho)
    kq = kho.da_chay("2027-01-03")
    assert MA_THIEU in kq.lan_chay.thieu
    [nhac] = kq.dong("Nhắc, ")
    assert "ngày hiệu lực 2027-01-01" in nhac


# --- Ngày của luật bị đổi ---


def test_doi_ngay_cua_luat_thi_ket_luan_nhac_mot_lan(kho):
    luat = {"ten": "Thuế xăng", "giai_doan": "da_ban_hanh"}
    luat |= {"ngay_het_han": "", "sau_khi_het_han": ""}
    kho.ghi_su_kien(**luat, ngay_hieu_luc="2027-04-01")
    kq = kho.da_chay("2026-12-20")
    assert not kq.dong("Lưu ý, ") and kq.lan_chay.moc == {MA: "hiệu lực 2027-04-01"}

    kho.ghi_su_kien(**luat, ngay_hieu_luc="2027-10-01")
    kq = kho.da_chay(CHU_NHAT)
    assert kq.dong("Lưu ý, ") == [
        f"Lưu ý, {MA} (Thuế xăng): mốc đổi từ hiệu lực 2027-04-01 sang hiệu lực 2027-10-01."
    ]
    assert kq.ket_luan == "KHÔNG ĐỔI" and kq.lan_chay.thay_doi == []
    assert not kho.da_chay("2027-01-03").dong("Lưu ý, ")


def test_them_hay_bo_ngay_het_han_cung_duoc_nhac(kho):
    kho.da_chay("2026-12-20")
    kho.ghi_su_kien(ngay_het_han="", sau_khi_het_han="")
    [dong] = kho.da_chay(CHU_NHAT).dong("Lưu ý, ")
    assert "từ hiệu lực 2026-07-01, hết hạn 2027-02-01 sang hiệu lực 2026-07-01." in dong
    kho.ghi_su_kien(giai_doan="de_xuat", ngay_hieu_luc="", ngay_het_han="", sau_khi_het_han="")
    kq = kho.da_chay("2027-01-03")
    assert "từ hiệu lực 2026-07-01 sang chưa ghi ngày nào." in kq.dong("Lưu ý, ")[0]
    assert kq.lan_chay.moc == {}


def test_su_kien_moi_thi_khong_noi_la_doi_ngay(kho):
    kho.da_chay("2026-12-20")
    kho.ghi_su_kien(id="vn-moi")
    assert not kho.da_chay(CHU_NHAT).dong("Lưu ý, ")


def test_dang_thieu_thi_giu_moc_cu_roi_nhac_khi_da_du(kho):
    kho.da_chay("2026-12-20")
    moc_cu = {MA: "hiệu lực 2026-07-01, hết hạn 2027-02-01"}
    kho.ghi_su_kien(ngay_het_han="2027-06-01")
    kho.ghi_bang_chung(**HA)
    kq = kho.da_chay(CHU_NHAT)
    assert MA_THIEU in kq.lan_chay.thieu and kq.lan_chay.moc == moc_cu
    assert not kq.dong("Lưu ý, ")

    tep = kho.goc / f"sukien/{MA}.yaml"
    noi_dung = tep.read_bytes()
    tep.unlink()
    assert kho.da_chay("2027-01-03").lan_chay.moc == moc_cu

    tep.write_bytes(noi_dung)
    kho.ghi_bang_chung()
    [dong] = kho.da_chay("2027-01-10").dong("Lưu ý, ")
    assert "hết hạn 2027-02-01 sang hiệu lực 2026-07-01, hết hạn 2027-06-01." in dong


def test_tep_doi_sau_su_kien_thi_khong_dung_moc_da_luu(kho):
    kho.da_chay("2026-12-20")
    kho.ngay(CHU_NHAT)
    kho.ghi_su_kien(ngay_het_han="2027-06-01")
    kho.chay("tai", "su-kien")
    kho.ghi_su_kien()
    kq = kho.lenh("ket-luan")
    assert not kq.dong("Lưu ý, ") and "2027-02-01" in kq.lan_chay.moc[MA]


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
    chu = "Thuế giảm từ 1/7/2026 đến 1/2/2027"
    bang_chung_trich(kho, chu, id="ev-002", **BAO)
    assert not kho.lenh("su-kien").dong("Nhắc, ")
    kho.ghi_bang_chung(id="ev-002", doan_trich=chu, **BAO | HA)
    [nhac] = kho.lenh("su-kien").dong("Nhắc, ")
    assert "ngay_hieu_luc 2026-07-01 không có" in nhac and "ngay_het_han 2027-02-01 kh" in nhac


@pytest.mark.parametrize("sua", [{"giai_doan": "de_xuat"}, {"ngay_hieu_luc": ""}])
def test_chua_ban_hanh_hay_chua_ghi_ngay_thi_khong_hoi_ngay(kho, sua):
    kho.ghi_su_kien(**SAP_CO_HIEU_LUC | {"giai_doan": "da_ban_hanh"} | sua)
    assert not kho.lenh("su-kien").dong("Nhắc, ")


def test_co_hieu_luc_truoc_khi_cong_bo_thi_nhac(kho):
    bang_chung_trich(kho, f"{TRICH} từ 1/2/2026")
    ngay = {"ngay_hieu_luc": "2026-02-01", "ngay_het_han": "", "sau_khi_het_han": ""}
    kho.ghi_su_kien(**ngay, ngay_cong_bo="2026-02-01")
    assert not kho.lenh("su-kien").dong("Nhắc, ")
    kho.ghi_su_kien(**ngay, ngay_cong_bo="2026-12-20")
    kq = kho.lenh("su-kien")
    [nhac] = kq.dong("Nhắc, ")
    assert "2026-02-01" in nhac and "ngay_cong_bo 2026-12-20" in nhac and kq.ma_thoat == 0


# --- Luật mới thay luật cũ ---

LUAT_MOI = {
    "id": "vn-thue-moi", "ten": "Thuế mới", "so_hieu": "90/2026/NĐ-CP", "bang_chung": ["ev-moi"],
    "ngay_hieu_luc": "2027-01-01", "ngay_het_han": "", "sau_khi_het_han": "",
}  # fmt: skip


def ghi_luat_moi(kho, trich, **sua):
    kho.ghi_su_kien(**LUAT_MOI | sua)
    bang_chung_trich(kho, trich, id="ev-moi", ngay_lay=kho.hom_nay.isoformat())


def test_luat_moi_thay_luat_cu_ma_quen_sua_luat_cu_thi_thieu(kho):
    """Câu "thay thế" chỉ nằm trong hồ sơ của luật mới."""
    kho.da_chay("2026-12-27")
    kho.ngay("2027-01-03")
    trich = "Nghị định số 90/2026/NĐ-CP có hiệu lực từ ngày 01/01/2027 và thay thế"
    ghi_luat_moi(kho, f"{trich} Nghị định số 80/2026/NĐ-CP", giai_doan="co_hieu_luc")
    kq = kho.chay("tai", "su-kien", "ket-luan")
    assert list(kq.lan_chay.thieu) == [MA_THIEU] and "thiếu 1 nguồn" in kq.ket_luan
    assert "ev-moi" in kq.lan_chay.thieu[MA_THIEU]


def test_van_ban_o_thay_the_boi_da_co_hieu_luc_thi_nhac(kho):
    luat_cu = {"ngay_het_han": "", "sau_khi_het_han": "", "thay_the_boi": LUAT_MOI["id"]}
    kho.ghi_su_kien(**luat_cu)
    bang_chung_trich(kho, f"{TRICH} từ 1/7/2026")
    trich = "Nghị định số 90/2026/NĐ-CP có hiệu lực từ ngày 01/01/2027"
    ghi_luat_moi(kho, trich, giai_doan="da_ban_hanh")
    assert not kho.da_chay("2026-12-27").dong("Nhắc, ")
    kho.ngay("2027-01-03")
    ghi_luat_moi(kho, trich, giai_doan="co_hieu_luc")
    [nhac] = kho.chay("tai", "su-kien").dong("Nhắc, ")
    assert nhac.startswith(f"Nhắc, {MA}: vn-thue-moi ghi ở thay_the_boi đã có hiệu lực")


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


THONG_BAO_NHOM = """\
[Federal Register Volume 91, Number 150 (Thursday, August 6, 2026)]
[Notices]
Request for Public Comments on the Proposed Implementation of Duties on
Additional Aluminum Derivatives

AGENCY: Bureau of Industry and Security.

ACTION: Notice.

SUMMARY: This notice opens a docket on additional duties.
[FR Doc. 2026-15961 Filed 8-5-26; 8:45 am]
"""


@pytest.mark.parametrize("van_ban", [THONG_BAO_NHOM, " ".join(THONG_BAO_NHOM.split())])
def test_de_xuat_tang_thue_ghi_action_notice_thi_khong_thanh_luat(kho, van_ban):
    kho.ghi_bang_chung(
        url="https://www.federalregister.gov/d/2026-15961",
        doan_trich="[FR Doc. 2026-15961 Filed 8-5-26; 8:45 am]",
        trang_thai="chi_thay_tom_tat",
    )
    kho.ghi_su_kien(so_hieu="FR Doc. 2026-15961", ngay_hieu_luc="2026-08-06")
    assert kho.lenh("doi-chieu", "ev-001", tep_van_ban(kho, van_ban)).ma_thoat == 0
    kq = kho.lenh("su-kien")
    assert kho.trang_thai().giai_doan == {MA: "thong_nhat_nguyen_tac"}
    assert "mới là đề xuất" in kq.dong("khai là")[0]


LUAT_EU = """\
REGULATION (EU) 2026/9999 OF THE EUROPEAN PARLIAMENT AND OF THE COUNCIL
of 10 May 2026
THE EUROPEAN PARLIAMENT AND THE COUNCIL OF THE EUROPEAN UNION,
Having regard to the Treaty on the Functioning of the European Union,
Having regard to the proposal from the European Commission,
After transmission of the draft legislative act to the national parliaments,
HAVE ADOPTED THIS REGULATION:
"""
NGHI_DINH_TIENG_ANH = """\
No. 80/2026/ND-CP
Hanoi, June 1, 2026
DECREE
Pursuant to the Law on Organization of the Government;
At the proposal of the Minister of Finance;
The Government hereby promulgates the Decree on value-added tax reduction.
"""
QUY_DINH_MY_MOT_DONG = (
    "[Federal Register Volume 91] [Rules and Regulations] AGENCY: U.S. Customs and Border"
    " Protection. ACTION: Final rule. SUMMARY: In May we proposed duties. This rule adopts them."
    " [FR Doc. 2026-99999 Filed 11-5-26; 8:45 am]"
)


@pytest.mark.parametrize(
    "van_ban, trich, so_hieu, url",
    [
        (
            LUAT_EU, "REGULATION (EU) 2026/9999", "(EU) 2026/9999",
            "https://eur-lex.europa.eu/eli/reg/2026/9999/oj",
        ),
        (
            NGHI_DINH_TIENG_ANH, "No. 80/2026/ND-CP", "80/2026/ND-CP",
            "https://en.baochinhphu.gov.vn/vi-du",
        ),
        (
            QUY_DINH_MY_MOT_DONG, "[FR Doc. 2026-99999 Filed 11-5-26; 8:45 am]",
            "FR Doc. 2026-99999", "https://www.federalregister.gov/d/2026-99999",
        ),
    ],
    ids=["luat_eu", "nghi_dinh_tieng_anh", "quy_dinh_my_mot_dong"],
)  # fmt: skip
def test_luat_da_thong_qua_co_nhac_toi_de_xuat_van_la_luat(kho, van_ban, trich, so_hieu, url):
    kho.ghi_bang_chung(url=url, doan_trich=trich, trang_thai="chi_thay_tom_tat")
    kho.ghi_su_kien(so_hieu=so_hieu)
    assert kho.lenh("doi-chieu", "ev-001", tep_van_ban(kho, van_ban)).ma_thoat == 0
    kq = kho.lenh("su-kien")
    assert kq.ma_thoat == 0 and kho.trang_thai().giai_doan == {MA: "co_hieu_luc"}
    assert kho.trang_thai().nhan == {}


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


def test_ngay_lay_sau_hom_nay_thi_bang_chung_bi_coi_la_hong(kho):
    kho.ghi_bang_chung(ngay_lay="2026-12-28")
    kq = kho.lenh("su-kien")
    [dong] = kq.dong("bằng chứng ev-001 không dùng được")
    assert "ngay_lay 2026-12-28" in dong and "sau hôm nay" in dong
    assert kq.ma_thoat == 1 and "ev-001" in kho.trang_thai().thieu[MA_THIEU]

    kho.ghi_bang_chung(ngay_lay=CHU_NHAT)
    assert kho.lenh("su-kien").ma_thoat == 0 and kho.trang_thai().thieu == {}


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
    # Luật được áp dụng trở lại cũng là tin quan trọng.
    ({"giai_doan": "tam_ngung"}, {"giai_doan": "co_hieu_luc"}, "tạm ngưng", "có hiệu lực"),
    ({"giai_doan": "bi_thay_the"}, {"giai_doan": "co_hieu_luc"}, "bị thay thế", "có hiệu lực"),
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
        can_cu = {"bang_chung": ["ev-001", "ev-002"], "can_cu_thoi_ap_dung": "ev-002"}
        kho.ghi_su_kien(**truoc | nay | can_cu)
        bang_chung_trich(kho, TRICH, id="ev-002", **BAO, ngay_lay="2026-12-21")

    su_kien, kq = tuan_sau(kho, sua)
    assert su_kien.ma_thoat == 0 and kq.ket_luan == "CÓ THAY ĐỔI"
    assert kq.dong(f"giai đoạn từ {tu} sang {den}")


@pytest.mark.parametrize("nay", ["tam_ngung", "bi_thay_the"])
def test_bang_chung_moi_khong_phai_la_can_cu_thi_chua_tinh(kho, nay):
    def sua():
        kho.ghi_su_kien(giai_doan=nay, bang_chung=["ev-001", "ev-002"])
        bang_chung_trich(kho, TRICH, id="ev-002", ngay_lay=CHU_NHAT, **BAO)

    _, kq = tuan_sau(kho, sua)
    ly_do = kq.lan_chay.thieu[MA_THIEU]
    assert "lấy sau lần chạy 2026-12-20 để làm can_cu_thoi_ap_dung (đang ghi ev-001)" in ly_do
    assert kq.lan_chay.giai_doan == {MA: "co_hieu_luc"} and kq.ket_luan == "CHƯA ĐỦ DỮ LIỆU"


@pytest.mark.parametrize(
    "truoc, nay", [("co_hieu_luc", "bi_thay_the"), ("tam_ngung", "co_hieu_luc")]
)
def test_bang_chung_moi_ma_chua_mo_nguon_thi_chua_tinh(kho, truoc, nay):
    kho.ghi_su_kien(giai_doan=truoc)

    def sua():
        kho.ghi_su_kien(giai_doan=nay, bang_chung=["ev-001", "ev-002"])
        kho.ghi_bang_chung(id="ev-002", ngay_lay=CHU_NHAT, **BAO | HA)

    _, kq = tuan_sau(kho, sua)
    assert "chưa có bằng chứng nào lấy sau" in kq.lan_chay.thieu[MA_THIEU]


@pytest.mark.parametrize("khai", ["co_hieu_luc", "het_han"])
@pytest.mark.parametrize("truoc", ["tam_ngung", "bi_thay_the"])
def test_het_han_theo_ngay_thi_khong_doi_bang_chung_moi(kho, truoc, khai):
    kho.ghi_su_kien(giai_doan=truoc, ngay_het_han="2026-12-23")
    sua = {"giai_doan": khai, "ngay_het_han": "2026-12-23"}
    _, kq = tuan_sau(kho, lambda: kho.ghi_su_kien(**sua))
    assert kq.lan_chay.thieu == {} and kq.lan_chay.giai_doan == {MA: "het_han"}
    assert kq.ket_luan == "CÓ THAY ĐỔI"


QUY_DINH_BAI_BO = """\
[Federal Register Volume 92, Number 1]
AGENCY: Bureau of Examples.

ACTION: {action}

SUMMARY: The Bureau terminates the duties on sample goods.
[FR Doc. {so} Filed 1-4-27; 8:45 am]
"""


def test_luat_dang_co_hieu_luc_ma_moi_co_de_xuat_bai_bo_thi_thieu_va_giu_moc(kho):
    def them_van_ban(ma, action, so):
        kho.ghi_bang_chung(
            id=ma,
            url=f"https://www.federalregister.gov/documents/{so}",
            ngay_lay=str(kho.hom_nay),
            doan_trich="terminates the duties on sample goods",
            **HA,
        )
        van_ban = tep_van_ban(kho, QUY_DINH_BAI_BO.format(action=action, so=so))
        assert kho.lenh("doi-chieu", ma, van_ban).ma_thoat == 0

    het_han = {"ngay_het_han": "2027-01-31"}
    kho.ghi_su_kien(**het_han)
    assert kho.da_chay("2026-12-27").lan_chay.giai_doan == {MA: "co_hieu_luc"}

    kho.ngay("2027-01-03")
    them_van_ban("ev-002", "Proposed rule.", "2027-00001")
    sua = {"giai_doan": "bi_thay_the", **het_han}
    kho.ghi_su_kien(bang_chung=["ev-001", "ev-002"], can_cu_thoi_ap_dung="ev-002", **sua)
    kq = kho.da_chay("2027-01-03")
    ly_do = 'ev-002 là văn bản có chữ "proposed", mới là đề xuất, chưa đủ để ghi là bị thay thế'
    assert ly_do in kq.lan_chay.thieu[MA_THIEU]
    assert kq.lan_chay.giai_doan == {MA: "co_hieu_luc"} and kq.ket_luan == "CHƯA ĐỦ DỮ LIỆU"
    assert "có hiệu lực) hết hạn" in kq.dong("Mốc sắp tới, 2027-01-31")[0]

    kho.ngay("2027-01-10")
    them_van_ban("ev-003", "Final rule.", "2027-00002")
    ca_ba = ["ev-001", "ev-002", "ev-003"]
    kho.ghi_su_kien(bang_chung=ca_ba, can_cu_thoi_ap_dung="ev-003", **sua)
    kq = kho.da_chay("2027-01-10")
    assert kq.lan_chay.thieu == {} and kq.ket_luan == "CÓ THAY ĐỔI"
    assert kq.dong("giai đoạn từ có hiệu lực sang bị thay thế")


HAI_BAO = [("The court halted the duties", tin) for tin in (BAO, BAO_KHAC)]
LENH_TOA = {"url": "https://www.cit.uscourts.gov/a", "nguon_goc": "Tòa án"}


@pytest.mark.parametrize(
    "tin_moi",
    [HAI_BAO, [("The court vacates and enjoins the duties", LENH_TOA)]],
    ids=["hai_bai_bao", "lenh_toa_an"],
)
def test_de_xuat_cu_cua_chinh_luat_do_khong_can_viec_ghi_tam_ngung(kho, tin_moi):
    de_xuat_cu = {"id": "ev-002", "du_thao": "proposed"}
    bang_chung_trich(kho, "The agency proposes duties of 8 percent", **de_xuat_cu)
    kho.ghi_su_kien(giai_doan="de_xuat", bang_chung=["ev-002"])
    kho.da_chay("2026-12-20")
    kho.ghi_su_kien(bang_chung=["ev-002", "ev-001"])
    assert kho.da_chay("2026-12-27").lan_chay.giai_doan == {MA: "co_hieu_luc"}

    cac_ma = ["ev-003", "ev-004"][: len(tin_moi)]
    for ma, (trich, nguon) in zip(cac_ma, tin_moi, strict=True):
        bang_chung_trich(kho, trich, id=ma, ngay_lay="2027-01-03", **nguon)
    sua = {"bang_chung": ["ev-002", "ev-001", *cac_ma], "can_cu_thoi_ap_dung": cac_ma[-1]}
    kho.ghi_su_kien(giai_doan="tam_ngung", **sua)
    kq = kho.da_chay("2027-01-03")
    assert kq.lan_chay.thieu == {} and kq.ket_luan == "CÓ THAY ĐỔI"
    [dong] = kq.dong("giai đoạn từ có hiệu lực sang tạm ngưng")
    assert "chưa đối chiếu bản gốc" in dong
    assert kho.da_chay("2027-01-10").ket_luan == "KHÔNG ĐỔI"


TEN_LUAT_EU = (
    "Regulation (EU) 2026/9999 of the European Parliament and of the Council on the sample"
    " market and repealing Implementing Regulation (EU) 2019/9999"
)


@pytest.fixture
def kho_luat_eu(kho):
    """Luật EU đang có hiệu lực, tên có câu bãi bỏ một luật khác."""
    kho.ghi_bang_chung(url="https://eur-lex.europa.eu/a", doan_trich=TEN_LUAT_EU, **HA)
    van_ban = f"{TEN_LUAT_EU}\nHaving regard to the proposal from the European Commission,"
    assert kho.lenh("doi-chieu", "ev-001", tep_van_ban(kho, van_ban)).ma_thoat == 0
    kho.ghi_su_kien(so_hieu="(EU) 2026/9999")
    assert kho.da_chay("2026-12-27").lan_chay.giai_doan == {MA: "co_hieu_luc"}
    kho.ngay("2027-01-03")
    return kho


def test_luat_eu_bai_bo_luat_khac_ma_moi_co_de_xuat_bai_bo_no_thi_thieu_va_giu_moc(kho_luat_eu):
    kho = kho_luat_eu
    ten = "Proposal for a Regulation of the Council repealing Regulation (EU) 2026/9999"
    kho.ghi_bang_chung(
        id="ev-002", url="https://eur-lex.europa.eu/b", ngay_lay="2027-01-03", doan_trich=ten, **HA
    )
    assert kho.lenh("doi-chieu", "ev-002", tep_van_ban(kho, ten)).ma_thoat == 0
    sua = {"so_hieu": "(EU) 2026/9999", "bang_chung": ["ev-001", "ev-002"]}
    sua["can_cu_thoi_ap_dung"] = "ev-002"
    kho.ghi_su_kien(giai_doan="bi_thay_the", **sua)
    kq = kho.da_chay("2027-01-03")
    assert "ev-002 là văn bản có chữ" in kq.lan_chay.thieu[MA_THIEU]
    assert kq.lan_chay.giai_doan == {MA: "co_hieu_luc"} and kq.ket_luan == "CHƯA ĐỦ DỮ LIỆU"
    assert "có hiệu lực) hết hạn" in kq.dong("Mốc sắp tới, 2027-02-01")[0]


def test_luat_eu_bai_bo_luat_khac_thi_khong_phai_ban_goc_cua_viec_tam_ngung(kho_luat_eu):
    kho = kho_luat_eu
    bang_chung_trich(kho, "EU halts the quota", id="ev-002", ngay_lay="2027-01-03", **BAO)
    sua = {"so_hieu": "(EU) 2026/9999", "bang_chung": ["ev-001", "ev-002"]}
    sua["can_cu_thoi_ap_dung"] = "ev-002"
    kho.ghi_su_kien(giai_doan="tam_ngung", **sua)
    kq = kho.da_chay("2027-01-03")
    assert kq.lan_chay.thieu == {} and kq.ket_luan == "CÓ THAY ĐỔI"
    [dong] = kq.dong("giai đoạn từ có hiệu lực sang tạm ngưng")
    assert "chưa đối chiếu bản gốc" in dong


# --- Văn bản làm căn cứ cho việc luật thôi áp dụng ---


def doi_chieu(kho, ma, trich, van_ban="", **nguon):
    """Ghi bằng chứng lấy hôm nay rồi đối chiếu thật với văn bản của nó."""
    kho.ghi_bang_chung(id=ma, ngay_lay=str(kho.hom_nay), doan_trich=trich, **HA, **nguon)
    kq = kho.lenh("doi-chieu", ma, tep_van_ban(kho, van_ban or trich))
    assert kq.ma_thoat == 0


def quy_dinh_my(action, tom_tat):
    return f"AGENCY: Bureau of Examples.\n\nACTION: {action}\n\nSUMMARY: {tom_tat}\n"


MY = {"url": "https://www.federalregister.gov/d/1", "nguon_goc": "USTR"}
EU = {"url": "https://eur-lex.europa.eu/a", "nguon_goc": "EU"}
USTR_DE_XUAT = "USTR proposes repealing the 25 percent duties imposed under Section 301."


@pytest.mark.parametrize(
    "trich, van_ban, nguon",
    [
        (USTR_DE_XUAT, quy_dinh_my("Proposed rule.", USTR_DE_XUAT), MY),
        (USTR_DE_XUAT, "", BAO),
        ("The Commission has proposed ending the steel quota from 1 March 2027.", "", EU),
    ],
    ids=["quy_dinh_my", "bao", "thong_cao_eu"],
)
@pytest.mark.parametrize("nay", ["tam_ngung", "bi_thay_the"])
def test_can_cu_moi_la_de_xuat_thi_luat_van_con_hieu_luc(kho, nay, trich, van_ban, nguon):
    kho.da_chay("2026-12-27")
    kho.ngay("2027-01-03")
    doi_chieu(kho, "ev-002", trich, van_ban, **nguon)
    sua = {"bang_chung": ["ev-001", "ev-002"], "can_cu_thoi_ap_dung": "ev-002"}
    kho.ghi_su_kien(giai_doan=nay, **sua)
    for ngay in ("2027-01-03", "2027-01-10"):
        kq = kho.da_chay(ngay)
        ly_do = kq.lan_chay.thieu[MA_THIEU]
        assert 'ev-002 là văn bản có chữ "propos' in ly_do and "chưa đủ để ghi là" in ly_do
        assert kq.lan_chay.giai_doan == {MA: "co_hieu_luc"} and kq.ket_luan == "CHƯA ĐỦ DỮ LIỆU"
        assert "có hiệu lực) hết hạn" in kq.dong("Mốc sắp tới, 2027-02-01")[0]


@pytest.mark.parametrize("dao", [False, True])
def test_van_ban_khac_trong_ho_so_khong_anh_huong_toi_can_cu(kho_luat_eu, dao):
    """Toàn văn của luật có "and repealing ...", đề xuất cũ của chính nó cũng vậy."""
    kho = kho_luat_eu
    doi_chieu(kho, "ev-002", f"Proposal for a {TEN_LUAT_EU}", **EU)
    doi_chieu(kho, "ev-003", "The court vacates and enjoins the quota", **LENH_TOA)
    cac_ma = ["ev-001", "ev-002", "ev-003"]
    sua = {"bang_chung": cac_ma[::-1] if dao else cac_ma, "can_cu_thoi_ap_dung": "ev-003"}
    kho.ghi_su_kien(so_hieu="(EU) 2026/9999", giai_doan="tam_ngung", **sua)
    kq = kho.da_chay("2027-01-03")
    assert kq.lan_chay.thieu == {} and kq.ket_luan == "CÓ THAY ĐỔI"
    [dong] = kq.dong("Thay đổi, ")
    assert "từ có hiệu lực sang tạm ngưng (lưu ý: chưa đối chiếu bản gốc)" in dong
    assert kho.da_chay("2027-01-10").ket_luan == "KHÔNG ĐỔI"


def test_de_xuat_bi_rut_khi_chua_thanh_luat(kho):
    de_xuat = {"so_hieu": "", "ngay_hieu_luc": "", "ngay_het_han": ""}
    tom_tat = "The Bureau proposes duties of 8 percent."
    doi_chieu(kho, "ev-001", tom_tat, quy_dinh_my("Proposed rule.", tom_tat), **MY)
    kho.ghi_su_kien(giai_doan="de_xuat", **de_xuat)
    kho.da_chay("2026-12-27")

    kho.ngay("2027-01-03")
    rut = "Proposed rule; withdrawal"
    van_ban = quy_dinh_my(f"{rut}.", "The Bureau is withdrawing the proposed duties.")
    doi_chieu(kho, "ev-002", rut, van_ban, **MY)
    sua = {"bang_chung": ["ev-001", "ev-002"], "can_cu_thoi_ap_dung": "ev-002"}
    kho.ghi_su_kien(giai_doan="bi_thay_the", **de_xuat, **sua)
    kq = kho.da_chay("2027-01-03")
    assert kq.lan_chay.thieu == {} and kq.ket_luan == "CÓ THAY ĐỔI"
    [dong] = kq.dong("Thay đổi, ")
    assert "từ đề xuất sang bị thay thế (lưu ý: chưa đối chiếu bản gốc)" in dong


@pytest.mark.parametrize("nay, ten", [("tam_ngung", "tạm ngưng"), ("bi_thay_the", "bị thay thế")])
def test_chua_doi_chieu_ban_goc_thi_van_nhac_moc_va_tuan_nao_cung_luu_y(kho, nay, ten):
    kho.da_chay("2026-12-20")
    kho.ngay(CHU_NHAT)
    doi_chieu(kho, "ev-002", "The duties were repealed on Friday", **BAO)
    doi_chieu(kho, "ev-003", "The duties are no longer collected", **BAO_KHAC)
    sua = {"bang_chung": ["ev-001", "ev-002", "ev-003"], "can_cu_thoi_ap_dung": "ev-002"}
    kho.ghi_su_kien(giai_doan=nay, **sua)
    moc = f"Mốc sắp tới, 2027-02-01: {MA} ({TEN_GIA}, {ten}) dự kiến hết hạn."
    luu_y = f"Lưu ý, {MA} ({TEN_GIA}): đang ghi là {ten}, chưa đối chiếu bản gốc."

    kq = kho.da_chay(CHU_NHAT)
    assert kq.ket_luan == "CÓ THAY ĐỔI" and kq.dong(moc)
    assert kq.dong(f"sang {ten} (lưu ý: chưa đối chiếu bản gốc)") and not kq.dong("Lưu ý, ")
    for ngay in ("2027-01-03", "2027-01-10"):
        kq = kho.da_chay(ngay)
        assert kq.ket_luan == "KHÔNG ĐỔI" and kq.dong(moc) and kq.dong("Lưu ý, ") == [luu_y]

    # Tìm được bản gốc thì hết lưu ý. Luật đã bị thay thế thì cũng hết mốc.
    doi_chieu(kho, "ev-004", "The duties are hereby repealed", **MY)
    sua = {"bang_chung": ["ev-001", "ev-004"], "can_cu_thoi_ap_dung": "ev-004"}
    kho.ghi_su_kien(giai_doan=nay, **sua)
    kq = kho.chay("su-kien", "ket-luan")
    assert kq.ket_luan == "KHÔNG ĐỔI" and not kq.dong("Lưu ý, ")
    assert len(kq.dong("Mốc sắp tới, ")) == (nay == "tam_ngung")


@pytest.mark.parametrize("lam_hong", [lam_hong_bang_chung, xoa_bang_chung])
def test_da_bi_thay_the_ma_bang_chung_hong_thi_moc_duoc_nhac_lai(kho, lam_hong):
    bang_chung_trich(kho, "Bãi bỏ Nghị định 80/2026/NĐ-CP")
    kho.ghi_su_kien(giai_doan="bi_thay_the")
    assert not kho.da_chay("2026-12-20").dong("Mốc sắp tới, ")
    lam_hong(kho)
    kq = kho.da_chay(CHU_NHAT)
    assert MA_THIEU in kq.lan_chay.thieu
    [moc] = kq.dong("Mốc sắp tới, ")
    assert "bị thay thế) dự kiến hết hạn" in moc


def test_su_kien_dang_thieu_van_co_luu_y_cua_giai_doan_cu(kho):
    kho.ghi_su_kien(giai_doan="tam_ngung")
    [luu_y] = kho.da_chay("2026-12-20").dong("Lưu ý, ")
    xoa_bang_chung(kho)
    kq = kho.da_chay(CHU_NHAT)
    assert MA_THIEU in kq.lan_chay.thieu and kq.dong("Lưu ý, ") == [luu_y]


def test_su_kien_khac_thay_doi_thi_luu_y_cua_su_kien_nay_van_con(kho):
    kho.ghi_su_kien(giai_doan="tam_ngung")
    [luu_y] = kho.da_chay("2026-12-20").dong("Lưu ý, ")
    kho.ghi_su_kien(id="vn-khac")
    kq = kho.da_chay(CHU_NHAT)
    assert kq.ket_luan == "CÓ THAY ĐỔI" and kq.dong("Lưu ý, ") == [luu_y]
    [doi] = kq.dong("Thay đổi, ")
    assert "vn-khac" in doi


def test_nhan_cua_giai_doan_khac_thi_khong_luu_y_lai(kho):
    hai_trang_luat(kho)
    kho.ghi_su_kien(**HAI_BC)
    kq = kho.da_chay("2026-12-20")
    assert kq.lan_chay.nhan == {MA: NHAN} and not kq.dong("Lưu ý, ")


@pytest.mark.parametrize(
    "can_cu, dang_ghi",
    [("", "còn trống"), (None, "còn trống"), ("ev-009", "đang ghi ev-009")],
)
@pytest.mark.parametrize("nay, ten", [("tam_ngung", "tạm ngưng"), ("bi_thay_the", "bị thay thế")])
def test_chua_chi_ra_can_cu_thi_thieu_va_van_nhac_moc(kho, nay, ten, can_cu, dang_ghi):
    bang_chung_trich(kho, "Bãi bỏ Nghị định 80/2026/NĐ-CP", id="ev-009", ngay_lay=CHU_NHAT)
    sua = {"giai_doan": nay, "can_cu_thoi_ap_dung": can_cu}
    _, kq = tuan_sau(kho, lambda: kho.ghi_su_kien(**sua))
    ly_do = kq.lan_chay.thieu[MA_THIEU]
    assert f"can_cu_thoi_ap_dung {dang_ghi}, chưa đủ để ghi là {ten}" in ly_do
    assert kq.lan_chay.giai_doan == {MA: "co_hieu_luc"} and kq.ket_luan == "CHƯA ĐỦ DỮ LIỆU"

    # Sự kiện mới thì chưa có giai đoạn cũ để giữ, nhưng mốc vẫn phải được nhắc.
    kho.ghi_su_kien(id="vn-moi", **sua)
    kq = kho.da_chay("2027-01-03")
    assert kq.lan_chay.giai_doan["vn-moi"] == "phat_tin_hieu" and "vn-moi" in kq.lan_chay.nhan
    assert len(kq.dong("Mốc sắp tới, 2027-02-01")) == 2


@pytest.mark.parametrize("nay", ["tam_ngung", "bi_thay_the"])
def test_can_cu_chua_mo_thi_khong_dung(kho, nay):
    """Có bằng chứng khác đã mở cũng không đứng thay được."""
    bang_chung_trich(kho, TRICH, id="ev-002", ngay_lay=CHU_NHAT, **BAO)
    bai_bo = {"doan_trich": "Bãi bỏ Nghị định 80/2026/NĐ-CP", "ngay_lay": CHU_NHAT}
    kho.ghi_bang_chung(id="ev-003", **bai_bo, **HA)
    ba_ma = ["ev-001", "ev-002", "ev-003"]
    sua = {"giai_doan": nay, "bang_chung": ba_ma, "can_cu_thoi_ap_dung": "ev-003"}
    _, kq = tuan_sau(kho, lambda: kho.ghi_su_kien(**sua))
    assert "can_cu_thoi_ap_dung đang ghi ev-003, chưa đủ" in kq.lan_chay.thieu[MA_THIEU]
    assert kq.lan_chay.giai_doan == {MA: "co_hieu_luc"}

    van_ban = tep_van_ban(kho, bai_bo["doan_trich"])
    assert kho.lenh("doi-chieu", "ev-003", van_ban).ma_thoat == 0
    kq = kho.chay("su-kien", "ket-luan")
    assert kq.lan_chay.giai_doan == {MA: nay} and kq.lan_chay.nhan == {}


def test_ghi_nham_la_bi_thay_the_thi_khong_mat_moc_het_han(kho):
    su_kien, _ = tuan_sau(kho, lambda: kho.ghi_su_kien(giai_doan="bi_thay_the"))
    [moc] = su_kien.dong("Mốc sắp tới, 2027-02-01")
    assert "có hiệu lực) hết hạn" in moc
    # Để nguyên như vậy thì tuần sau vẫn thiếu, vẫn nhắc.
    kq = kho.da_chay("2027-01-03")
    assert "lấy sau lần chạy 2026-12-20" in kq.lan_chay.thieu[MA_THIEU]
    assert kq.dong("Mốc sắp tới, 2027-02-01")


def bi_thay_the(kho, *bang_chung):
    ma = ["ev-001", *bang_chung]
    kho.ghi_su_kien(giai_doan="bi_thay_the", bang_chung=ma, can_cu_thoi_ap_dung="ev-003")
    bang_chung_trich(
        kho, "Nghị định này thay thế Nghị định 80/2026/NĐ-CP", id="ev-003", ngay_lay="2027-01-03"
    )


def test_bang_chung_moi_lay_trong_tuan_bi_thieu_thi_khong_doi_lay_lai(kho):
    kho.ghi_su_kien(bang_chung=["ev-001", "ev-002"])
    bang_chung_trich(kho, TRICH, id="ev-002", **BAO)
    kho.da_chay("2026-12-27")

    bi_thay_the(kho, "ev-002", "ev-003")
    (kho.goc / "bangchung/ev-002.yaml").write_text("id: ev-002\n")
    kq = kho.da_chay("2027-01-03")
    assert "thiếu hoặc hỏng: ev-002" in kq.lan_chay.thieu[MA_THIEU]
    assert kq.ket_luan == "CHƯA ĐỦ DỮ LIỆU"

    bang_chung_trich(kho, TRICH, id="ev-002", **BAO)
    kq = kho.da_chay("2027-01-10")
    assert kq.ket_luan == "CÓ THAY ĐỔI" and kq.lan_chay.thieu == {}
    assert kq.dong("giai đoạn từ có hiệu lực sang bị thay thế")
    assert kho.da_chay("2027-01-17").lan_chay.thay_doi == []


def test_bang_chung_moi_lay_trong_lan_chay_do_dang_van_la_moi(kho):
    kho.da_chay("2026-12-27")
    kho.ngay("2027-01-03")
    bi_thay_the(kho, "ev-003")
    assert not kho.chay("tai", "ket-luan").lan_chay.hoan_tat
    kq = kho.da_chay("2027-01-10")
    assert kq.ket_luan == "CÓ THAY ĐỔI" and kq.lan_chay.thieu == {}


@pytest.mark.parametrize("co_tu_lan_dau", [True, False])
def test_su_kien_chua_lan_nao_du_thi_khong_doi_bang_chung_moi(kho, co_tu_lan_dau):
    qua_moc = {"giai_doan": "da_ban_hanh", "ngay_het_han": "", "sau_khi_het_han": ""}
    if co_tu_lan_dau:
        kho.ghi_su_kien(**qua_moc)
    else:
        (kho.goc / f"sukien/{MA}.yaml").unlink()
    kho.da_chay("2026-12-20")
    kho.ghi_su_kien(**qua_moc)
    lc = kho.da_chay(CHU_NHAT).lan_chay
    assert MA_THIEU in lc.thieu and lc.giai_doan == {MA: "da_ban_hanh"}

    kho.ghi_su_kien(**qua_moc | {"giai_doan": "tam_ngung"})
    kq = kho.da_chay("2027-01-03")
    assert kq.lan_chay.thieu == {} and kq.dong("giai đoạn từ đã ban hành sang tạm ngưng")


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


# --- Nhãn đi theo tới kết luận ---

NHAN = "chưa đối chiếu bản gốc"
HAI_BC = {"bang_chung": ["ev-001", "ev-002"]}


def hai_trang_luat(kho):
    bang_chung_trich(kho, TRICH, **LUAT_1)
    bang_chung_trich(kho, TRICH, id="ev-002", **LUAT_2)


def nhan_trong_nhat_ky(kho, ngay):
    return json.loads((kho.goc / f"lanchay/{ngay}.json").read_text("utf-8"))["nhan"]


def test_nhan_in_o_dong_thay_doi_va_duoc_ghi_nhat_ky(kho):
    kho.ghi_su_kien(giai_doan="de_xuat")
    kho.da_chay("2026-12-20")
    assert nhan_trong_nhat_ky(kho, "2026-12-20") == {}
    hai_trang_luat(kho)
    kho.ghi_su_kien(**HAI_BC)
    kho.ghi_su_kien(id="vn-moi", **HAI_BC)
    bang_chung_trich(kho, TRICH, id="ev-003")
    kho.ghi_su_kien(id="vn-ro", bang_chung=["ev-003"])
    kq = kho.da_chay(CHU_NHAT)
    dong = kq.dong("Thay đổi, ")
    assert sorted(dong) == [
        f"Thay đổi, vn-moi ({TEN_GIA}): sự kiện mới, giai đoạn có hiệu lực (lưu ý: {NHAN}).",
        f"Thay đổi, vn-ro ({TEN_GIA}): sự kiện mới, giai đoạn có hiệu lực.",
        f"Thay đổi, {MA} ({TEN_GIA}): giai đoạn từ đề xuất sang có hiệu lực (lưu ý: {NHAN}).",
    ]
    assert nhan_trong_nhat_ky(kho, CHU_NHAT) == {MA: NHAN, "vn-moi": NHAN}


def test_ha_giai_doan_thi_ly_do_nam_o_dong_thay_doi(kho):
    kho.ghi_su_kien(**SAP_CO_HIEU_LUC | {"giai_doan": "de_xuat"})
    kho.da_chay("2026-12-20")
    kho.ghi_su_kien(**SAP_CO_HIEU_LUC | {"giai_doan": "co_hieu_luc"})
    [dong] = kho.da_chay(CHU_NHAT).dong("Thay đổi, ")
    assert dong.endswith("sang đã ban hành (lưu ý: chưa tới ngày hiệu lực).")


def test_su_kien_vang_mat_giu_nhan_cu_cung_giai_doan_cu(kho):
    hai_trang_luat(kho)
    kho.ghi_su_kien(**HAI_BC)
    kho.da_chay("2026-12-20")
    tep = kho.goc / f"sukien/{MA}.yaml"
    noi_dung = tep.read_bytes()
    tep.unlink()
    lc = kho.da_chay(CHU_NHAT).lan_chay
    assert MA_THIEU in lc.thieu
    assert (lc.giai_doan, lc.nhan) == ({MA: "co_hieu_luc"}, {MA: NHAN})

    # Có lại, và nay có bản gốc: nhãn cũ không được bám theo.
    tep.write_bytes(noi_dung)
    bang_chung_trich(kho, TRICH)
    lc = kho.da_chay("2027-01-03").lan_chay
    assert (lc.thieu, lc.giai_doan, lc.nhan) == ({}, {MA: "co_hieu_luc"}, {})


def test_bang_chung_kem_di_thi_giu_ca_nhan_cu(kho):
    hai_trang_luat(kho)
    kho.ghi_su_kien(**HAI_BC)
    _, kq = tuan_sau(kho, lambda: kho.ghi_bang_chung(id="ev-002", **LUAT_2 | HA))
    assert MA_THIEU in kq.lan_chay.thieu
    assert (kq.lan_chay.giai_doan, kq.lan_chay.nhan) == ({MA: "co_hieu_luc"}, {MA: NHAN})


def test_dong_y_bo_su_kien_thi_bo_ca_nhan(kho):
    hai_trang_luat(kho)
    kho.ghi_su_kien(**HAI_BC)
    kho.da_chay("2026-12-20")
    (kho.goc / f"sukien/{MA}.yaml").unlink()
    kho.ghi_app(da_dong_y_bo=[MA_THIEU])
    lc = kho.da_chay(CHU_NHAT).lan_chay
    assert (lc.thieu, lc.giai_doan, lc.nhan) == ({}, {}, {})


def test_tep_doi_sau_su_kien_thi_khong_dung_nhan_da_luu(kho):
    hai_trang_luat(kho)
    kho.ghi_su_kien(**HAI_BC)
    kho.chay("tai", "su-kien")
    assert kho.trang_thai().nhan == {MA: NHAN}
    kho.ghi_su_kien(giai_doan="de_xuat", **HAI_BC)
    kq = kho.lenh("ket-luan")
    assert kq.ma_thoat == 1 and (kq.lan_chay.giai_doan, kq.lan_chay.nhan) == ({}, {})
    kho.lenh("su-kien")
    assert kho.trang_thai().nhan == {}


# --- Dự báo phải ghi trước khi có kết quả, và phải có ngày chấm được ---


def tu_choi(kho, sua):
    kq = kho.du_bao(DU_BAO | sua)
    [dong] = kq.dong("TỪ CHỐI")
    assert kq.ma_thoat == 1 and not (kho.goc / "dubao/dubao.jsonl").exists()
    return dong


def test_ky_da_het_ma_hom_nay_chua_lay_duoc_so_thi_khong_du_bao(kho_co_cpi):
    kho = kho_co_cpi
    kho.ngay("2027-01-03")
    dong = tu_choi(kho, {})
    assert "kỳ 2026-12 đã kết thúc" in dong and "hãy chạy tai trước" in dong

    # Đã chạy tai nhưng trang hỏng thì vẫn chưa biết số đã ra hay chưa.
    trang = kho.mang.trang.pop(NSO)
    kho.lenh("tai")
    assert "hãy chạy tai trước" in tu_choi(kho, {})
    kho.mang.trang[NSO] = trang
    kho.lenh("tai")
    assert kho.du_bao(DU_BAO).ma_thoat == 0


def test_so_da_ra_thi_chay_tai_xong_moi_biet_la_het_du_bao_duoc(kho_co_cpi):
    kho = kho_co_cpi
    kho.ngay("2027-01-10")
    kho.mang.trang |= trang_cpi("3,40", 2026, 12)
    biet_roi = {"ngay_cong_bo": "2027-01-12"}
    assert "hãy chạy tai trước" in tu_choi(kho, biet_roi)
    kho.lenh("tai")
    assert "đã có số của kỳ 2026-12" in tu_choi(kho, biet_roi)


def test_chuoi_lay_qua_ket_noi_thi_nhap_xong_moi_du_bao_ky_da_het(kho):
    # 2027-01-08 là thứ Sáu.
    hom_qua = {"chuoi": "brent", "ky": "2027-01-08", "ngay_cong_bo": "2027-01-10"}
    kho.ngay("2027-01-08")
    kho.ghi_so("brent", ("2027-01-07", 77.5, "2027-01-08", "finhay", "nhan"))
    assert kho.du_bao(DU_BAO | hom_qua | {"id": "trong-ngay"}).ma_thoat == 0
    (kho.goc / "dubao/dubao.jsonl").unlink()
    kho.ngay("2027-01-09")
    assert "hãy chạy tai trước" in tu_choi(kho, hom_qua)
    kho.nhap([brent("2027-01-07", 77.5)])
    assert "brent" in kho.trang_thai().lay_duoc
    assert kho.du_bao(DU_BAO | hom_qua).ma_thoat == 0


@pytest.mark.parametrize(
    "ky, ngay_cong_bo, noi_ve",
    [
        ("2027-06", "2026-12-28", "trước ngày đầu của kỳ"),
        ("2027-06", "2027-05-31", "trước ngày đầu của kỳ"),
        ("2027-06", "2027-06-01", "quá sớm"),
        ("2027-06", "2027-06-22", "quá sớm"),
        ("2027-06", "2027-06-23", ""),
        # Hạn công bố của kỳ 2026-12 là 2027-01-15, tính cả 15 ngày trễ; được thêm 31 ngày.
        ("2026-12", "2027-02-15", ""),
        ("2026-12", "2027-02-16", "quá muộn"),
        ("2026-12", "2028-01-06", "quá muộn"),
    ],
)
def test_ngay_cong_bo_phai_hop_voi_ky(kho_co_cpi, ky, ngay_cong_bo, noi_ve):
    sua = {"ky": ky, "ngay_cong_bo": ngay_cong_bo}
    if noi_ve:
        dong = tu_choi(kho_co_cpi, sua)
        assert noi_ve in dong and ngay_cong_bo in dong and ky in dong
    else:
        assert kho_co_cpi.du_bao(DU_BAO | sua).ma_thoat == 0


@pytest.mark.parametrize("nguong, nhan", [(3, True), (300, False), (-300, False)])
def test_nguong_ngoai_khoang_cua_chuoi_thi_tu_choi(kho_co_cpi, nguong, nhan):
    if nhan:
        assert kho_co_cpi.du_bao(DU_BAO | {"nguong": nguong}).ma_thoat == 0
    else:
        assert "nằm ngoài khoảng" in tu_choi(kho_co_cpi, {"nguong": nguong})


def test_ky_qua_xa_thi_tu_choi(kho_co_cpi):
    assert "hơn hai năm" in tu_choi(kho_co_cpi, {"ky": "2030-06", "ngay_cong_bo": "2030-07-06"})


@pytest.mark.parametrize(
    "sua, noi",
    [
        ({"xac_suat": 0.3, "xac_suat_nen": 0.25}, "app đoán gần hơn"),
        ({"xac_suat": 0.3, "xac_suat_nen": 0.5}, "app đoán xa hơn"),
        ({"xac_suat": 0.3, "xac_suat_nen": 0.3}, "app đoán ngang"),
    ],
)
def test_cham_noi_xay_ra_hay_khong_va_gan_hay_xa_hon_muc_nen(kho_co_cpi, sua, noi):
    kho = kho_co_cpi
    kho.du_bao(DU_BAO | sua)
    kho.ghi_so("vn_cpi_yoy", ("2026-12", 3.5, "2027-01-05", "nso", "nhan"))
    kho.ngay("2027-01-06")
    [dong] = kho.lenh("cham").dong("cpi-2026-12,")
    assert ": XẢY RA." in dong and "App đoán 30%" in dong and noi in dong


@pytest.mark.parametrize("ky, thu", [("2027-01-30", "thứ Bảy"), ("2027-01-31", "Chủ nhật")])
def test_chuoi_theo_ngay_khong_co_so_cuoi_tuan(kho, ky, thu):
    kho.lenh("tai")
    dong = tu_choi(kho, {"chuoi": "us_10y", "ky": ky, "ngay_cong_bo": "2027-02-02"})
    assert ky in dong and thu in dong
    thu_sau = {"chuoi": "us_10y", "ky": "2027-01-29", "ngay_cong_bo": "2027-02-02"}
    assert kho.du_bao(DU_BAO | thu_sau).ma_thoat == 0


def ghi_cac_ky(kho, ma, nguon, *cac_ky):
    kho.ghi_so(ma, *((ky, 4.0, max(ky, CHU_NHAT), nguon, "nhan") for ky in cac_ky))


def du_bao_ngay(kho, chuoi, ky, **them):
    muc = {"id": f"db-{ky}", "chuoi": chuoi, "ky": ky, "ngay_cong_bo": "2027-02-07"}
    return kho.du_bao(DU_BAO | muc | them)


@pytest.mark.parametrize(
    "ky, thu",
    [
        ("2027-01-25", "thứ Hai"),
        ("2027-01-27", "thứ Tư"),
        ("2027-01-28", "thứ Năm"),
        ("2027-01-23", "thứ Bảy"),
        ("2027-01-24", "Chủ nhật"),
    ],
)
def test_chuoi_qua_ket_noi_chi_nhan_du_bao_thu_sau(kho, ky, thu):
    """Mỗi Chủ nhật nguồn chỉ cho lưu số mới nhất, nên kho chỉ có số của thứ Sáu."""
    ghi_cac_ky(kho, "brent", "finhay", "2026-12-24")
    dong = tu_choi(kho, {"chuoi": "brent", "ky": ky, "ngay_cong_bo": "2027-02-07"})
    assert f"kỳ {ky} là {thu}" in dong and "chỉ lưu số của ngày thứ Sáu" in dong
    assert "ngày hợp lệ kế tiếp là 2027-01-29" in dong
    assert du_bao_ngay(kho, "brent", "2027-01-29").ma_thoat == 0


def test_bang_ghi_theo_ngay_goi_thi_chi_nhan_du_bao_chu_nhat(kho):
    kho.ngay("2026-12-28")
    ghi_cac_ky(kho, "brent", "finhay", "2026-12-24")
    kho.ghi_so("brent", (CHU_NHAT, 5.2, "2026-12-28", "finhay", "nhan"))
    sua = {"chuoi": "brent", "ky": "2027-01-29", "ngay_cong_bo": "2027-02-07"}
    dong = tu_choi(kho, sua)
    assert "kỳ 2027-01-29 là thứ Sáu" in dong and "chỉ lưu số của ngày Chủ nhật" in dong
    assert "ngày hợp lệ kế tiếp là 2027-01-31" in dong
    assert du_bao_ngay(kho, "brent", "2027-01-31").ma_thoat == 0


BON_THU_SAU = ("2026-12-04", "2026-12-11", "2026-12-18", "2026-12-25")


@pytest.mark.parametrize(
    "cac_ky, hop_le, khong_hop_le",
    [
        # Một tuần chạy bù thứ Hai thì vẫn là bảng ghi theo ngày gọi.
        (("2026-12-20", "2026-12-28"), "2027-01-31", "2027-01-29"),
        (("2026-11-22", *BON_THU_SAU), "2027-01-31", "2027-01-29"),
        # Chủ nhật đã lùi quá năm kỳ thì không còn cho biết gì.
        (("2026-11-22", "2026-11-27", *BON_THU_SAU), "2027-01-29", "2027-01-31"),
    ],
    ids=["chay_bu_thu_hai", "con_trong_nam_ky", "da_qua_nam_ky"],
)
def test_nam_ky_moi_nhat_cho_biet_bang_ghi_theo_ngay_goi(kho, cac_ky, hop_le, khong_hop_le):
    kho.ngay("2026-12-28")
    kho.ghi_so("brent", *((ky, 77.0, ky, "finhay", "nhan") for ky in cac_ky))
    assert du_bao_ngay(kho, "brent", khong_hop_le).ma_thoat == 1
    assert du_bao_ngay(kho, "brent", hop_le).ma_thoat == 0


def test_so_cho_xac_nhan_cua_chu_nhat_thi_khong_doi_thanh_chu_nhat(kho):
    ghi_cac_ky(kho, "brent", "finhay", "2026-12-24")
    kho.ghi_so("usd_vnd", ("2026-12-24", 26000, "2026-12-24", "finhay", "nhan"))
    kho.ghi_so("usd_vnd", (CHU_NHAT, 39000, CHU_NHAT, "ssi", "cho_xac_nhan"))
    assert du_bao_ngay(kho, "usd_vnd", "2027-01-29", nguong=26000).ma_thoat == 0


@pytest.mark.parametrize("hom_nay", ["2027-01-03", "2027-01-04"])
def test_chu_nhat_da_toi_ma_chua_co_so_thi_phai_tai_truoc(kho, hom_nay):
    """Bảng ghi theo ngày gọi thì ngay Chủ nhật đó đã có số: không còn là dự báo."""
    ghi_cac_ky(kho, "brent", "finhay", CHU_NHAT)
    kho.ngay(hom_nay)
    sua = {"chuoi": "brent", "ky": "2027-01-03", "ngay_cong_bo": "2027-01-05"}
    dong = tu_choi(kho, sua)
    assert "kỳ 2027-01-03 đã kết thúc" in dong and "hãy chạy tai trước" in dong


THU_TU = ("2026-11-25", "2026-12-02", "2026-12-09", "2026-12-16", "2026-12-23")


@pytest.mark.parametrize("ky, thu", [("2027-01-28", "thứ Năm"), ("2027-01-30", "thứ Bảy")])
def test_chuoi_hang_tuan_chi_nhan_du_bao_dung_thu_da_co_trong_kho(kho, ky, thu):
    kho.ghi_mo_ta(mo_ta("us_ls_fed", quyen={"fed": "luu"}, tre_cong_bo_ngay=9))
    ghi_cac_ky(kho, "us_ls_fed", "fed", *THU_TU)
    dong = tu_choi(kho, {"chuoi": "us_ls_fed", "ky": ky, "ngay_cong_bo": "2027-02-07"})
    assert f"kỳ {ky} là {thu}" in dong and "chỉ lưu số của ngày thứ Tư" in dong
    assert "ngày hợp lệ kế tiếp là 2027-02-03" in dong
    assert du_bao_ngay(kho, "us_ls_fed", "2027-01-27").ma_thoat == 0


def test_kho_con_it_so_thi_nhan_du_bao_moi_ngay_lam_viec(kho):
    kho.ghi_mo_ta(mo_ta("us_ls_fed", quyen={"fed": "luu"}, tre_cong_bo_ngay=9))
    ghi_cac_ky(kho, "us_ls_fed", "fed", *THU_TU[1:])
    # Hai nguồn cùng ghi một kỳ thì vẫn chỉ là một kỳ.
    kho.ghi_mo_ta(mo_ta("us_ls_fed", quyen={"fed": "luu", "bls": "luu"}, tre_cong_bo_ngay=9))
    ghi_cac_ky(kho, "us_ls_fed", "bls", THU_TU[-1])
    for ngay in range(25, 30):
        assert du_bao_ngay(kho, "us_ls_fed", f"2027-01-{ngay}").ma_thoat == 0
    kq = du_bao_ngay(kho, "us_ls_fed", "2027-01-30")
    assert kq.ma_thoat == 1 and "ngày hợp lệ kế tiếp là 2027-02-01" in kq.chu


def test_ky_thang_bat_dau_vao_cuoi_tuan_thi_van_du_bao_duoc(kho_co_cpi):
    # 2027-05-01 là thứ Bảy.
    thang_5 = {"ky": "2027-05", "ngay_cong_bo": "2027-06-06"}
    assert kho_co_cpi.du_bao(DU_BAO | thang_5).ma_thoat == 0


def test_cham_noi_khi_da_co_so_ma_chua_toi_ngay_cong_bo(kho_co_cpi):
    kho = kho_co_cpi
    kho.du_bao(DU_BAO)
    kho.ngay("2027-01-03")
    assert not kho.lenh("cham").dong("cpi-2026-12")
    kho.ghi_so("vn_cpi_yoy", ("2026-12", 9.0, "2027-01-03", "nso", "cho_xac_nhan"))
    assert not kho.lenh("cham").dong("cpi-2026-12")
    kho.ghi_so("vn_cpi_yoy", ("2026-12", 3.5, "2027-01-03", "finhay", "nhan"))
    kq = kho.lenh("cham")
    [dong] = kq.dong("cpi-2026-12")
    assert "đã có số được nhận" in dong and "chưa tới ngày công bố" in dong
    assert kq.ma_thoat == 0 and dong_da_cham(kho) == []
    kho.ngay("2027-01-06")
    assert kho.lenh("cham").dong(": XẢY RA.") and len(dong_da_cham(kho)) == 1
    kho.ngay("2027-01-05")
    assert not kho.lenh("cham").dong("cpi-2026-12")


@pytest.fixture
def kho_du_bao_ngay_nghi(kho):
    """Dự báo cho thứ Sáu 1/1/2027, ngày nghỉ lễ nên không có số."""
    for ma, nguon in (("brent", "finhay"), ("us_10y", "treasury")):
        ghi_cac_ky(kho, ma, nguon, "2026-12-24")
        muc = {"id": f"tet-{ma.replace('_', '-')}", "chuoi": ma, "ky": "2027-01-01"}
        assert kho.du_bao(DU_BAO | muc | {"ngay_cong_bo": "2027-01-03"}).ma_thoat == 0
    return kho


def test_ngay_nghi_khong_co_so_thi_cham_noi_khong_cham_duoc(kho_du_bao_ngay_nghi):
    kho = kho_du_bao_ngay_nghi
    kho.ngay("2027-01-03")
    kho.ghi_so("brent", ("2026-12-31", 4.0, "2027-01-03", "finhay", "nhan"))
    assert "chưa có số được nhận" in kho.lenh("cham").dong("tet-brent")[0]

    kho.ngay("2027-01-10")
    kho.ghi_so("brent", ("2027-01-08", 4.0, "2027-01-10", "finhay", "nhan"))
    kq = kho.lenh("cham")
    assert (
        "không chấm được: kho đã có kỳ 2027-01-08 mà không có số của kỳ này, có thể là ngày nghỉ"
        in kq.dong("tet-brent")[0]
    )
    assert kq.ma_thoat == 0 and dong_da_cham(kho) == []


def test_sau_ngay_do_chi_co_so_dang_cho_thi_chua_goi_la_ngay_nghi(kho_du_bao_ngay_nghi):
    kho = kho_du_bao_ngay_nghi
    kho.ngay("2027-01-10")
    kho.ghi_so("brent", ("2027-01-08", 99.0, "2027-01-10", "finhay", "cho_xac_nhan"))
    [dong] = kho.lenh("cham").dong("tet-brent")
    assert "chưa có số được nhận" in dong and "ngày nghỉ" not in dong


def test_du_bao_cu_khong_co_so_thi_gop_vao_mot_dong(kho_du_bao_ngay_nghi):
    kho = kho_du_bao_ngay_nghi
    kho.ghi_so("brent", ("2027-01-08", 4.0, "2027-01-10", "finhay", "nhan"))
    # Công bố 3/1: tới 3/2 là 31 ngày, vẫn báo riêng từng dự báo.
    kho.ngay("2027-02-03")
    kq = kho.lenh("cham")
    assert kq.dong("tet-brent") and kq.dong("tet-us-10y") and not kq.dong("dự báo cũ")

    kho.ngay("2027-02-04")
    kq = kho.lenh("cham")
    assert kq.chu.splitlines()[:-1] == [
        "2 dự báo cũ không chấm được vì kho không có số của ngày đó:"
        " tet-brent kỳ 2027-01-01, tet-us-10y kỳ 2027-01-01."
    ]
    assert dong_cuoi(kq).endswith("Việc tiếp theo: chạy ket-luan.") and kq.ma_thoat == 0

    # Có số đang chờ thì còn việc phải làm, nên báo riêng; có số được nhận thì vẫn chấm.
    kho.ghi_so("us_10y", ("2027-01-01", 9.0, "2027-02-04", "treasury", "cho_xac_nhan"))
    kq = kho.lenh("cham")
    assert "chưa có số được nhận" in kq.dong("tet-us-10y")[0] and kq.dong("1 dự báo cũ")
    kho.ghi_so("us_10y", ("2027-01-01", 4.0, "2027-02-04", "fed", "nhan"))
    assert ": XẢY RA." in kho.lenh("cham").dong("tet-us-10y")[0]


def test_so_toi_muon_thi_van_cham_duoc(kho_du_bao_ngay_nghi):
    kho = kho_du_bao_ngay_nghi
    kho.ngay("2027-01-10")
    kho.ghi_so("us_10y", ("2027-01-08", 4.0, "2027-01-10", "treasury", "nhan"))
    assert "có thể là ngày nghỉ" in kho.lenh("cham").dong("tet-us-10y")[0]
    kho.ghi_so("us_10y", ("2027-01-01", 9.0, "2027-01-10", "treasury", "cho_xac_nhan"))
    assert "chưa có số được nhận" in kho.lenh("cham").dong("tet-us-10y")[0]
    kho.ghi_so("us_10y", ("2027-01-01", 4.0, "2027-01-10", "fed", "nhan"))
    assert ": XẢY RA." in kho.lenh("cham").dong("tet-us-10y")[0]
    assert [d["id"] for d in dong_da_cham(kho)] == ["tet-us-10y"]


def test_ky_thang_chua_co_so_thi_khong_noi_la_ngay_nghi(kho_co_cpi):
    kho = kho_co_cpi
    kho.du_bao(DU_BAO)
    kho.ngay("2027-02-07")
    kho.ghi_so("vn_cpi_yoy", ("2027-01", 3.5, "2027-02-07", "nso", "nhan"))
    [dong] = kho.lenh("cham").dong("cpi-2026-12")
    assert "chưa có số được nhận" in dong and "ngày nghỉ" not in dong


# --- Lời chỉ dẫn nối các bước, và tên đời thường ---


def dong_cuoi(kq):
    return kq.chu.splitlines()[-1]


DAY_LEN = (
    "commit mọi tệp đã đổi (dulieu, sukien, bangchung, dubao, lanchay, kichban, buctranh, bantin;"
    " cauhinh chỉ khi chủ app đã đồng ý) rồi đẩy lên GitHub"
)


def test_loi_chi_dan_tu_su_kien_toi_khi_day_len_github(kho):
    kho.lenh("tai")
    cuoi = dong_cuoi(kho.lenh("su-kien"))
    assert cuoi.endswith("Việc tiếp theo: chạy cham, rồi ket-luan.") and "để thiếu" not in cuoi
    assert dong_cuoi(kho.lenh("cham")).endswith("Việc tiếp theo: chạy ket-luan.")
    cuoi = dong_cuoi(kho.lenh("ket-luan"))
    assert cuoi == f"Việc tiếp theo: {DAY_LEN}."


def test_con_su_kien_thieu_thi_van_co_duong_di_tiep(kho):
    xoa_bang_chung(kho)
    cuoi = dong_cuoi(kho.lenh("su-kien"))
    assert "không sửa được hôm nay thì để thiếu và chạy tiếp" in cuoi
    assert cuoi.endswith("Việc tiếp theo: chạy cham, rồi ket-luan.")


def test_ket_luan_do_dang_thi_nhac_chay_lai_truoc_khi_day_len(kho):
    cuoi = dong_cuoi(kho.lenh("ket-luan"))
    # Chạy lại tai thì kết quả của các bước sau nó cũng mất, nên phải làm lại cả chuỗi.
    assert "từ tai tới ket-luan" in cuoi and DAY_LEN in cuoi
    kho.lenh("tai")
    cuoi = dong_cuoi(kho.lenh("ket-luan"))
    assert "chạy su-kien, rồi chạy lại ket-luan" in cuoi and DAY_LEN in cuoi
    # Không ghi được nhật ký thì không có gì để đẩy.
    kho.chay("tai", "su-kien", "ket-luan")
    kho.lenh("tai")
    kq = kho.lenh("ket-luan")
    assert kq.dong("KHÔNG GHI ĐƯỢC NHẬT KÝ") and not kq.dong("commit")


def test_ket_luan_nhac_du_bao_toi_han_ma_chua_cham(kho_co_cpi):
    kho = kho_co_cpi
    kho.du_bao(DU_BAO, DU_BAO | {"id": "nguoc", "dieu_kien": "<"})
    kho.du_bao(DU_BAO | {"id": "chua-toi", "ngay_cong_bo": "2027-01-20"})
    canh_bao = (
        "Cảnh báo: còn 2 dự báo đã tới ngày công bố, kho đã có số mà chưa chấm;"
        " hãy chạy cham rồi chạy lại ket-luan."
    )
    kho.ngay("2027-01-10")
    assert not kho.chay("tai", "su-kien", "ket-luan").dong("chưa chấm")  # kho chưa có số
    kho.ghi_so("vn_cpi_yoy", ("2026-12", 3.5, "2027-01-10", "nso", "nhan"))
    kq = kho.lenh("ket-luan")
    assert kq.dong("chưa chấm") == [canh_bao] and "chạy lại ket-luan" in dong_cuoi(kq)
    assert kq.ma_thoat == 0 and kq.lan_chay.hoan_tat and kq.ket_luan == LAN_DAU
    kho.lenh("cham")
    assert not kho.lenh("ket-luan").dong("chưa chấm")


def test_so_du_bao_hong_thi_ket_luan_van_ghi_nhat_ky(kho):
    kho.chay("tai", "su-kien")
    (kho.goc / "dubao").mkdir()
    (kho.goc / "dubao/dubao.jsonl").write_text("hỏng\n", "utf-8")
    kq = kho.lenh("ket-luan")
    assert kq.lan_chay.hoan_tat and kq.ket_luan == LAN_DAU
    assert "dubao.jsonl dòng 1" in kq.dong("Cảnh báo: ")[0]


def test_ket_luan_va_cham_in_ten_doi_thuong(kho_co_cpi):
    kho = kho_co_cpi
    kho.du_bao(DU_BAO)
    kho.da_chay("2026-12-20")
    kho.ngay("2027-01-10")
    kho.mang.trang.clear()
    xoa_bang_chung(kho)
    kho.ghi_su_kien(id="vn-moi", ten="Giảm thuế GTGT", bang_chung=[])
    kho.chay("tai", "su-kien")
    kq = kho.lenh("ket-luan")
    trang = APP["trang_quet"]["fed_fomc"]["ten"]
    assert kq.dong("Thiếu, us_10y (Chuỗi us_10y): ")
    assert kq.dong(f"Thiếu, quet:fed_fomc ({trang}): ")
    assert kq.dong(f"Thiếu, {MA_THIEU} ({TEN_GIA}): ")
    assert kq.dong("Thay đổi, vn-moi (Giảm thuế GTGT): sự kiện mới")
    assert kq.dong("Cảnh báo, chuỗi không bắt buộc brent (Chuỗi brent): ")
    assert "vn_cpi_yoy (Chuỗi vn_cpi_yoy) kỳ 2026-12" in kho.lenh("cham").dong("cpi-2026-12")[0]


def test_su_kien_khong_con_tep_thi_chi_in_ma(kho):
    kho.da_chay("2026-12-20")
    (kho.goc / f"sukien/{MA}.yaml").unlink()
    assert kho.da_chay(CHU_NHAT).dong(f"Thiếu, {MA_THIEU}: có ở lần chạy trước")


def test_tep_su_kien_sai_khuon_ma_con_doc_duoc_ten_thi_van_in_ten(kho):
    kho.ghi_su_kien(ten=TEN, giai_doan="la")
    (kho.goc / "sukien/vn-hong.yaml").write_text("ten: [", "utf-8")
    kq = kho.da_chay(CHU_NHAT)
    assert kq.dong(f"Thiếu, {MA_THIEU} ({TEN}): ") and kq.dong("Thiếu, su_kien:vn-hong: ")
