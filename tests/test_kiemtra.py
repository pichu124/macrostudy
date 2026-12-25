import math
from datetime import date

import pytest

from macrostudy.chuoi import Diem, MoTa
from macrostudy.kiemtra import ky_mong_doi, qua_cu, xet


def mo_ta(**sua):
    mac_dinh = {
        "ma": "vn_cpi_yoy",
        "ten": "CPI Việt Nam so với cùng kỳ",
        "don_vi": "%",
        "tan_suat": "thang",
        "kieu": "thay_doi",
        "quyen": {"nso": "luu", "finhay": "chua_ro"},
        "thap": -1000,
        "cao": 1000,
        "buoc_bat_thuong": 1.5,
        "tre_cong_bo_ngay": 8,
    }
    return MoTa(**mac_dinh | sua)


def diem(ky, gia_tri, nguon="nso"):
    return Diem(ky, gia_tri, "2026-12-24", nguon, "nhan")


CPI = mo_ta(thap=-5, cao=30, buoc_bat_thuong=1.5, tan_suat="thang", tre_cong_bo_ngay=8)

def test_sai_don_vi_bi_chan():
    assert xet(CPI, diem("2026-11", 314.0), None, None)[0] == "chan"

def test_giam_manh_ma_that():
    truoc, moi = diem("2026-10", 5.09), diem("2026-11", 3.14, "finhay")
    assert xet(CPI, moi, truoc, None)[0] == "cho_xac_nhan"
    assert xet(CPI, moi, truoc, diem("2026-11", 3.14, "nso"))[0] == "nhan"

def test_hai_nguon_cung_goc_khong_tinh_la_doi_chieu():
    truoc, moi = diem("2026-10", 5.09), diem("2026-11", 3.14, "finhay")
    assert xet(CPI, moi, truoc, diem("2026-11", 3.14, "finhay"))[0] == "cho_xac_nhan"

def test_chua_den_han_thi_khong_phai_thieu():
    assert ky_mong_doi(CPI, date(2026, 12, 27)) == "2026-11"
    assert not qua_cu(CPI, diem("2026-11", 3.14), date(2026, 12, 27))

def test_den_han_ma_chua_co_la_qua_cu():
    assert ky_mong_doi(CPI, date(2027, 1, 9)) == "2026-12"
    assert qua_cu(CPI, diem("2026-11", 3.14), date(2027, 1, 9))

def test_chuoi_ngay_bo_qua_cuoi_tuan():
    NGAY = mo_ta(tan_suat="ngay", tre_cong_bo_ngay=4)
    assert not qua_cu(NGAY, diem("2026-12-24", 5.0), date(2026, 12, 27))


# --- Số vô lý ---


@pytest.mark.parametrize("gia_tri", [math.nan, math.inf, -math.inf, 314.0, 30.01, -5.01])
def test_vo_ly_thi_chan_du_nguon_khac_cung_ghi_the(gia_tri):
    truoc, doi_chieu = diem("2026-10", gia_tri), diem("2026-11", gia_tri, "finhay")
    assert xet(CPI, diem("2026-11", gia_tri), truoc, doi_chieu)[0] == "chan"


@pytest.mark.parametrize("gia_tri", [None, True, "3,14", "3.14", "", [3.14]])
def test_khong_phai_so_thi_chan_chu_khong_nem_loi(gia_tri):
    moi = diem("2026-11", gia_tri)
    for truoc, doi_chieu in ((None, None), (diem("2026-10", 3.0), diem("2026-11", 3.14, "finhay"))):
        ket_qua, ly_do = xet(CPI, moi, truoc, doi_chieu)
        assert ket_qua == "chan"
        assert "kỳ 2026-11 không phải là một con số" in ly_do


@pytest.mark.parametrize("gia_tri", [-5, 30])
def test_dung_bang_can_thi_khong_chan(gia_tri):
    assert xet(CPI, diem("2026-11", gia_tri), None, None)[0] == "nhan"


# --- Bước nhảy và đối chiếu ---


@pytest.mark.parametrize(
    ("cu", "moi", "ket_qua"),
    [
        (3.9, 5.4, "nhan"),  # số thực: 5.4 - 3.9 = 1.5000000000000004
        (5.4, 3.9, "nhan"),
        (3.9, 5.41, "cho_xac_nhan"),
        (5.41, 3.9, "cho_xac_nhan"),
        (0.8, -0.8, "cho_xac_nhan"),
    ],
)
def test_chi_vuot_qua_buoc_moi_la_bat_thuong(cu, moi, ket_qua):
    assert xet(CPI, diem("2026-11", moi), diem("2026-10", cu), None)[0] == ket_qua


def test_so_binh_thuong_khong_can_doi_chieu():
    truoc, moi = diem("2026-10", 3.0), diem("2026-11", 3.14)
    assert xet(CPI, moi, truoc, None)[0] == "nhan"
    assert xet(CPI, moi, truoc, diem("2026-11", 9.0, "finhay"))[0] == "nhan"


@pytest.mark.parametrize(
    ("a", "b", "khop"),
    [
        (100, 98, True),  # đúng 2% của số lớn hơn
        (100, 97.99, False),
        (-100, -98, True),
        (-100, -97.99, False),
        (100, -100, False),
        (1.0, 1.05, True),  # số thực: 1.05 - 1.0 = 0.050000000000000044
        (1.0, 1.06, False),
        (0.0, 0.05, True),
        (-0.02, 0.03, True),
    ],
)
def test_hai_nguon_khop_den_dau(a, b, khop):
    MUC = mo_ta(kieu="muc")
    truoc = diem("2026-10", 500)
    for x, y in ((a, b), (b, a)):
        ket_qua, _ = xet(MUC, diem("2026-11", x), truoc, diem("2026-11", y, "finhay"))
        assert ket_qua == ("nhan" if khop else "cho_xac_nhan")


@pytest.mark.parametrize(
    ("buoc", "cu", "moi", "so_kia", "ket_qua"),
    [
        (250, 26000, 26500, 26000, "cho_xac_nhan"),
        (250, 26000, 26500, 25990, "cho_xac_nhan"),
        (250, 26000, 26500, 26490, "nhan"),
        (250, 26500, 26000, 26500, "cho_xac_nhan"),
        (250, 26500, 26000, 26510, "cho_xac_nhan"),
        (250, 26500, 26000, 26010, "nhan"),
        # Số nhỏ: mức 0,05 rộng hơn cả bước nhảy.
        (0.02, 0.10, 0.14, 0.10, "cho_xac_nhan"),
        (0.02, 0.10, 0.14, 0.13, "nhan"),
        (0.02, 0.14, 0.10, 0.14, "cho_xac_nhan"),
        (0.02, 0.14, 0.10, 0.11, "nhan"),
        # Đúng giữa hai số thì không nghiêng về bên nào.
        (250, 26000, 26500, 26250, "cho_xac_nhan"),
        (0.02, 0.10, 0.14, 0.12, "cho_xac_nhan"),
        (0.02, 0.14, 0.10, 0.12, "cho_xac_nhan"),
    ],
)
def test_nguon_hai_con_ghi_so_cu_thi_khong_phai_xac_nhan(buoc, cu, moi, so_kia, ket_qua):
    MUC = mo_ta(kieu="muc", cao=100000, buoc_bat_thuong=buoc)
    doi_chieu = diem("2026-11", so_kia, "ssi")
    nhan_duoc, ly_do = xet(MUC, diem("2026-11", moi, "finhay"), diem("2026-10", cu), doi_chieu)
    assert nhan_duoc == ket_qua
    assert ("ssi xác nhận" in ly_do) == (ket_qua == "nhan")
    assert ("hai nguồn lệch nhau" in ly_do) == (ket_qua == "cho_xac_nhan")


@pytest.mark.parametrize("moi, ket_qua", [(32, "cho_xac_nhan"), (0.032, "cho_xac_nhan"), (3.3, "nhan")])
def test_lech_dung_muoi_lan_trong_cung_ky_thi_nguon_hai_khong_xac_nhan_duoc(moi, ket_qua):
    """Hai nguồn cùng sai đơn vị là chuyện thường, nên việc này phải để chủ app quyết."""
    MUC = mo_ta(kieu="muc", cao=100, buoc_bat_thuong=50)
    nguon_hai = diem("2026-11", moi, "finhay")
    assert xet(MUC, diem("2026-11", moi), diem("2026-11", 3.2), nguon_hai)[0] == ket_qua


def test_hai_nguon_lech_nhau_thi_neu_ca_hai_so():
    truoc, moi = diem("2026-10", 5.09), diem("2026-11", 3.14, "finhay")
    ket_qua, ly_do = xet(CPI, moi, truoc, diem("2026-11", 4.2, "nso"))
    assert ket_qua == "cho_xac_nhan"
    assert "hai nguồn lệch nhau: finhay ghi 3,14 còn nso ghi 4,2" in ly_do


@pytest.mark.parametrize(
    "doi_chieu",
    [
        diem("2026-10", 3.14, "nso"),
        diem("2026-11", 3.14, "finhay"),
        diem("2026-11", math.nan, "nso"),
        diem("2026-11", math.inf, "nso"),
        diem("2026-11", None, "nso"),
        diem("2026-11", True, "nso"),
        diem("2026-11", "3.14", "nso"),
    ],
)
def test_doi_chieu_khong_dung_duoc_thi_nhu_chua_co(doi_chieu):
    truoc, moi = diem("2026-10", 5.09), diem("2026-11", 3.14, "finhay")
    assert xet(CPI, moi, truoc, doi_chieu) == xet(CPI, moi, truoc, None)


def test_cong_don_ve_gan_0_dau_nam():
    XK = mo_ta(kieu="cong_don", buoc_bat_thuong=60)
    assert xet(XK, diem("2027-01", 40), diem("2026-12", 470), None)[0] == "nhan"
    assert xet(XK, diem("2026-12", 40), diem("2026-11", 430), None)[0] == "cho_xac_nhan"
    assert xet(XK, diem("2027-01", 1001), diem("2026-12", 470), None)[0] == "chan"


@pytest.mark.parametrize(
    ("moi", "so_kia", "ket_qua", "phai_co"),
    [
        # 38 là số riêng của tháng 3, nguồn trả nhầm thay cho số cộng dồn.
        (38, None, "cho_xac_nhan", "cần nguồn thứ hai xác nhận"),
        (38, 38, "nhan", "finhay xác nhận, ghi 38"),
        (38, 113, "cho_xac_nhan", "hai nguồn lệch nhau: nso ghi 38 còn finhay ghi 113"),
        (74.9, None, "cho_xac_nhan", "cần nguồn thứ hai xác nhận"),
        (74.9, 74.9, "nhan", "finhay xác nhận, ghi 74,9"),
        (74.9, 75, "cho_xac_nhan", "hai nguồn lệch nhau: nso ghi 74,9 còn finhay ghi 75"),
    ],
)
def test_cong_don_giam_trong_nam_thi_can_nguon_thu_hai(moi, so_kia, ket_qua, phai_co):
    XK = mo_ta(kieu="cong_don", buoc_bat_thuong=60)
    truoc = diem("2026-02", 75)
    doi_chieu = None if so_kia is None else diem("2026-03", so_kia, "finhay")
    nhan_duoc, ly_do = xet(XK, diem("2026-03", moi), truoc, doi_chieu)
    assert nhan_duoc == ket_qua
    assert "so với 75 của kỳ 2026-02" in ly_do and "không thể giảm" in ly_do
    assert phai_co in ly_do


@pytest.mark.parametrize(
    ("moi", "ket_qua"), [(75, "nhan"), (135, "nhan"), (135.1, "cho_xac_nhan")]
)
def test_cong_don_khong_giam_thi_xet_nhu_thuong(moi, ket_qua):
    XK = mo_ta(kieu="cong_don", buoc_bat_thuong=60)
    nhan_duoc, ly_do = xet(XK, diem("2026-03", moi), diem("2026-02", 75), None)
    assert nhan_duoc == ket_qua
    assert "mức thường gặp 60" in ly_do and "không thể giảm" not in ly_do


# Tháng 2: năm mới có khi thiếu tháng 1, điểm đầu tiên là tháng sau đó.
@pytest.mark.parametrize("ky", ["2027-01", "2027-02"])
@pytest.mark.parametrize(
    ("moi", "so_kia", "ket_qua", "phai_co"),
    [
        (40, None, "nhan", "tính lại từ đầu năm"),
        (40, 470, "nhan", "tính lại từ đầu năm"),
        (470, None, "cho_xac_nhan", "cần nguồn thứ hai xác nhận"),
        (510, None, "cho_xac_nhan", "cần nguồn thứ hai xác nhận"),
        (470, 40, "cho_xac_nhan", "hai nguồn lệch nhau: nso ghi 470 còn finhay ghi 40"),
        (510, 40, "cho_xac_nhan", "hai nguồn lệch nhau: nso ghi 510 còn finhay ghi 40"),
        # Ở đây nguồn thứ hai chỉ cần khớp, gần số cũ cũng được.
        (470, 470, "nhan", "finhay xác nhận, ghi 470"),
        (475, 470, "nhan", "finhay xác nhận, ghi 470"),
    ],
)
def test_cong_don_sang_nam_moi(ky, moi, so_kia, ket_qua, phai_co):
    XK = mo_ta(kieu="cong_don", buoc_bat_thuong=60)
    doi_chieu = None if so_kia is None else diem(ky, so_kia, "finhay")
    nhan_duoc, ly_do = xet(XK, diem(ky, moi), diem("2026-12", 470), doi_chieu)
    assert nhan_duoc == ket_qua
    assert phai_co in ly_do and "từ đầu năm" in ly_do


def test_chi_cong_don_moi_co_luat_rieng():
    MUC = mo_ta(kieu="muc", buoc_bat_thuong=60)
    assert xet(MUC, diem("2026-03", 74.9), diem("2026-02", 75), None)[0] == "nhan"
    assert xet(MUC, diem("2027-01", 470), diem("2026-12", 470), None)[0] == "nhan"


def test_chuoi_khong_cong_don_van_xet_buoc_nhay_qua_nam():
    assert xet(CPI, diem("2027-01", 1.0), diem("2026-12", 5.0), None)[0] == "cho_xac_nhan"


# --- Lý do ---


@pytest.mark.parametrize(
    ("moi", "truoc", "doi_chieu", "phai_co"),
    [
        (diem("2026-11", 314.5), None, None, ["2026-11", "314,5", "-5", "30", "%"]),
        (diem("2026-11", math.nan), None, None, ["2026-11", "không phải là một con số"]),
        (diem("2026-11", 3.0), None, None, ["2026-11 là 3, "]),
        (diem("2026-11", 3.14), diem("2026-10", 3.0), None, ["3,14", "2026-10", "0,14", "1,5"]),
        (diem("2026-11", 3.14), diem("2026-10", 5.09), None, ["5,09", "3,14", "1,95", "1,5"]),
        (
            diem("2026-11", 3.14),
            diem("2026-10", 5.09),
            diem("2026-11", 3.15, "finhay"),
            ["3,14", "1,95", "finhay", "3,15"],
        ),
    ],
)
def test_ly_do_co_so_lieu_cu_the(moi, truoc, doi_chieu, phai_co):
    _, ly_do = xet(CPI, moi, truoc, doi_chieu)
    assert [chu for chu in phai_co if chu not in ly_do] == []
    assert "." not in ly_do and "nan" not in ly_do


def test_so_rat_lon_hay_rat_nho_khong_viet_kieu_mu():
    RONG = mo_ta(thap=0, cao=1e20, buoc_bat_thuong=1e-8)
    _, ly_do = xet(RONG, diem("2026-11", 3e16), diem("2026-10", 1e-7), None)
    assert "là 30000000000000000, " in ly_do and "so với 0,0000001 " in ly_do


def test_so_trong_ly_do_lam_tron_4_chu_so():
    truoc, moi = diem("2026-10", 5.718281828459045), diem("2026-11", 3.141592653589793)
    assert "là 314,1235, nằm ngoài" in xet(CPI, diem("2026-11", 314.123456), None, None)[1]
    assert "là 3,1416, nằm trong" in xet(CPI, moi, None, None)[1]
    assert "là 3,1416, lệch 2,5767 so với 5,7183 của" in xet(CPI, moi, truoc, None)[1]
    khong_doi = diem("2026-10", moi.gia_tri)
    assert "là 3,1416, lệch 0 so với 3,1416 của" in xet(CPI, moi, khong_doi, None)[1]
    ly_do = xet(CPI, moi, truoc, diem("2026-11", 4.123456789, "finhay"))[1]
    assert "nso ghi 3,1416 còn finhay ghi 4,1235" in ly_do
    # Hai nguồn chỉ khác số chữ số lẻ thì không cần in đủ.
    ly_do = xet(CPI, moi, truoc, diem("2026-11", 3.1415927, "finhay"))[1]
    assert "là 3,1416, " in ly_do and ly_do.endswith("finhay xác nhận, ghi 3,1416")


@pytest.mark.parametrize("gia_tri", [-0.0, -0.00001])
def test_khong_viet_am_0(gia_tri):
    assert xet(CPI, diem("2026-11", gia_tri), None, None)[1].startswith("Kỳ 2026-11 là 0, ")


@pytest.mark.parametrize(
    ("sua", "moi", "truoc", "so_kia", "phai_co"),
    [
        ({"cao": 30}, 30.00001, None, None, "là 30,00001, nằm ngoài khoảng hợp lý"),
        ({}, 2.50001, 1, None, "lệch 1,50001 so với 1 của kỳ 2026-10, quá mức thường gặp 1,5;"),
        ({"kieu": "cong_don"}, 74.99999, 75, None, "là 74,99999, giảm 0,00001 so với 75 của"),
        ({"buoc_bat_thuong": 1e-6}, 5e-6, 1e-6, 1e-6, "nso ghi 0,000005 còn finhay ghi 0,000001"),
        ({"buoc_bat_thuong": 1e-6}, 5e-6, 1e-6, 4.9e-6, "finhay xác nhận, ghi 0,0000049"),
    ],
)
def test_lam_tron_ma_trong_giong_nhau_thi_in_du(sua, moi, truoc, so_kia, phai_co):
    truoc = None if truoc is None else diem("2026-10", truoc)
    doi_chieu = None if so_kia is None else diem("2026-11", so_kia, "finhay")
    assert phai_co in xet(mo_ta(**sua), diem("2026-11", moi), truoc, doi_chieu)[1]


# --- Đến hạn và quá cũ ---


@pytest.mark.parametrize(
    ("tan_suat", "tre", "hom_nay", "ky"),
    [
        # Đúng ngày hạn thì chưa tính, qua ngày hạn mới tính.
        ("thang", 8, date(2027, 1, 8), "2026-11"),
        ("thang", 8, date(2027, 1, 9), "2026-12"),
        ("thang", 0, date(2026, 11, 30), "2026-10"),
        ("thang", 0, date(2026, 12, 1), "2026-11"),
        ("thang", 40, date(2027, 1, 9), "2026-10"),
        ("thang", 40, date(2027, 1, 10), "2026-11"),
        ("thang", 1, date(2028, 3, 1), "2028-01"),
        ("thang", 1, date(2028, 3, 2), "2028-02"),
        ("quy", 7, date(2026, 10, 7), "2026-Q2"),
        ("quy", 7, date(2026, 10, 8), "2026-Q3"),
        ("quy", 7, date(2027, 1, 7), "2026-Q3"),
        ("quy", 7, date(2027, 1, 8), "2026-Q4"),
        ("quy", 7, date(2027, 4, 8), "2027-Q1"),
        ("quy", 7, date(2027, 7, 8), "2027-Q2"),
        ("nam", 200, date(2026, 7, 19), "2024"),
        ("nam", 200, date(2026, 7, 20), "2025"),
        ("nam", 0, date(2027, 1, 1), "2026"),
        # 21/12/2026 là thứ Hai.
        ("ngay", 0, date(2026, 12, 21), "2026-12-18"),
        ("ngay", 0, date(2026, 12, 22), "2026-12-21"),
        ("ngay", 0, date(2026, 12, 26), "2026-12-25"),
        ("ngay", 0, date(2026, 12, 27), "2026-12-25"),
        ("ngay", 0, date(2026, 12, 28), "2026-12-25"),
        ("ngay", 4, date(2026, 12, 27), "2026-12-22"),
        ("ngay", 4, date(2026, 12, 25), "2026-12-18"),
        ("ngay", 1, date(2027, 1, 3), "2027-01-01"),
    ],
)
def test_ky_mong_doi(tan_suat, tre, hom_nay, ky):
    assert ky_mong_doi(mo_ta(tan_suat=tan_suat, tre_cong_bo_ngay=tre), hom_nay) == ky


@pytest.mark.parametrize(
    ("tan_suat", "cu_hon", "mong_doi", "moi_hon"),
    [
        ("ngay", "2026-12-21", "2026-12-22", "2026-12-26"),
        ("thang", "2025-12", "2026-11", "2026-12"),
        ("quy", "2026-Q2", "2026-Q3", "2026-Q4"),
        ("nam", "2024", "2025", "2026"),
    ],
)
def test_qua_cu_khi_ky_dang_co_cu_hon_ky_mong_doi(tan_suat, cu_hon, mong_doi, moi_hon):
    mt, hom_nay = mo_ta(tan_suat=tan_suat, tre_cong_bo_ngay=4), date(2026, 12, 27)
    assert ky_mong_doi(mt, hom_nay) == mong_doi
    assert qua_cu(mt, diem(cu_hon, 1.0), hom_nay)
    assert not qua_cu(mt, diem(mong_doi, 1.0), hom_nay)
    assert not qua_cu(mt, diem(moi_hon, 1.0), hom_nay)
    assert qua_cu(mt, None, hom_nay)


@pytest.mark.parametrize("ky", ["2026-Q1", "2026-12-24", "2026"])
def test_ky_sai_tan_suat_khong_duoc_coi_la_con_moi(ky):
    assert qua_cu(CPI, diem(ky, 3.14), date(2026, 12, 27))
