import json
import math
import unicodedata

import pytest
from mau_tra_ve import (
    CACH_CHI_BAO,
    CACH_CHI_SO_SSI,
    CACH_HANG_HOA,
    CACH_LAI_SUAT,
    CACH_LAI_SUAT_FINHAY,
    CACH_LICH_SU_GIA,
    CACH_NGOAI_TE,
    CACH_NGOAI_TE_SSI,
    CHI_BAO,
    CHI_SO_SSI,
    HANG_HOA,
    HOM_NAY,
    LAI_SUAT_FINHAY,
    LAI_SUAT_SSI,
    LICH_SU_GIA,
    NGOAI_TE,
    NGOAI_TE_SSI,
)

from macrostudy.trave import cac_so

D_V = {"truong_ky": "d", "truong": "v"}


# --- Khuôn thật của từng công cụ ---


@pytest.mark.parametrize(
    "tra_ve, cach, tan_suat, so",
    [
        (CHI_BAO, CACH_CHI_BAO, "thang", {"2026-10": {1.11}, "2026-11": {1.23}}),
        (CHI_BAO | {"series": [{"period": "2026-Q3", "value": 7.7}]}, CACH_CHI_BAO, "quy",
         {"2026-Q3": {7.7}}),
        (HANG_HOA, CACH_HANG_HOA, "ngay", {HOM_NAY: {77.5}}),
        (NGOAI_TE, CACH_NGOAI_TE, "ngay", {HOM_NAY: {11222}}),
        (LAI_SUAT_SSI, CACH_LAI_SUAT, "ngay", {HOM_NAY: {9.9}, "2026-12-17": {9.5}}),
        (NGOAI_TE_SSI, CACH_NGOAI_TE_SSI, "ngay", {HOM_NAY: {11111.0}, "2026-12-23": {10999.0}}),
        # Con số thô, chưa nhân he_so.
        (LAI_SUAT_FINHAY, CACH_LAI_SUAT_FINHAY, "ngay", {HOM_NAY: {0.099}}),
        (LICH_SU_GIA, CACH_LICH_SU_GIA, "ngay", {"2026-12-17": {76.2}, "2026-12-18": {77.5}}),
        (CHI_SO_SSI, CACH_CHI_SO_SSI, "ngay", {HOM_NAY: {1222.22}, "2026-12-23": {1200}}),
    ],
    ids=["chi_bao", "chi_bao_quy", "hang_hoa", "ngoai_te", "lai_suat_ssi", "ngoai_te_ssi",
         "lai_suat_finhay", "lich_su_gia", "chi_so_ssi"],
)  # fmt: skip
def test_chi_lay_so_o_dung_cho_da_khai(tra_ve, cach, tan_suat, so):
    assert cac_so(tra_ve, cach, tan_suat) == so


@pytest.mark.parametrize(
    "tra_ve, cach, loc",
    [
        (CHI_BAO, CACH_CHI_BAO, {"indicator": "vn-cpi-mom"}),
        (HANG_HOA, CACH_HANG_HOA, {"symbol": "CL"}),
        (NGOAI_TE, CACH_NGOAI_TE, {"symbol": "EURVND"}),
        (LAI_SUAT_SSI, CACH_LAI_SUAT, {"bank_name": "Ngân hàng C", "interest_term": "12"}),
        (LAI_SUAT_SSI, CACH_LAI_SUAT, {"bank_name": "Ngân hàng A", "interest_term": "24"}),
        (LAI_SUAT_SSI, CACH_LAI_SUAT, {"bank_name": "Ngân hàng A", "ky_han": "12"}),
        (NGOAI_TE_SSI, CACH_NGOAI_TE_SSI, {"currency_name": "VCB_VND-JPY"}),
        (LAI_SUAT_FINHAY, CACH_LAI_SUAT_FINHAY,
         {"bank_name": "Ngân hàng B", "duration_name": "6 Tháng"}),
        (LICH_SU_GIA, CACH_LICH_SU_GIA, {"symbol": "CL"}),
        (CHI_SO_SSI, CACH_CHI_SO_SSI, {"symbol": "HNX"}),
    ],
)  # fmt: skip
def test_khong_co_muc_dung_loc_thi_khong_co_so_nao(tra_ve, cach, loc):
    for tan_suat in ("ngay", "thang"):
        assert cac_so(tra_ve, cach | {"loc": loc}, tan_suat) == {}


@pytest.mark.parametrize(
    "tra_ve, cach, loc, so",
    [
        (LAI_SUAT_SSI, CACH_LAI_SUAT, {"interest_term": "12"}, {9.9, 7.7}),
        (LAI_SUAT_SSI, CACH_LAI_SUAT, {"bank_name": "Ngân hàng B"}, {0.1, 6.6, 7.7}),
        (NGOAI_TE_SSI, CACH_NGOAI_TE_SSI, {}, {11111.0, 22222.0}),
    ],
)
def test_khai_thieu_loc_thi_ra_moi_so_con_lan_nhau(tra_ve, cach, loc, so):
    assert cac_so(tra_ve, cach | {"loc": loc}, "ngay")[HOM_NAY] == so


# --- Kỳ ---


@pytest.mark.parametrize(
    "tan_suat, gia_tri, ky",
    [
        ("ngay", "2026-12-24", "2026-12-24"),
        ("ngay", "2026-12-24T23:59:00Z", "2026-12-24"),
        ("ngay", "2026-12-24 08:00", "2026-12-24"),
        ("ngay", "2026-12-241", None),
        ("ngay", "2026-12-24Z", None),
        ("ngay", "trước 2026-12-24", None),
        ("ngay", " 2026-12-24", None),
        ("ngay", "2026-02-30T00:00", None),
        ("ngay", "2026-12", None),
        ("thang", "2026-11", "2026-11"),
        ("thang", "2026-11-30", "2026-11"),
        ("thang", "2026-11-30T00:00:00", "2026-11"),
        ("thang", "2026-13", None),
        ("thang", "2026-Q3", None),
        ("thang", "2026", None),
        ("quy", "2026-Q3", "2026-Q3"),
        ("quy", "2026-09-30", "2026-Q3"),
        ("quy", "2026-10-01", "2026-Q4"),
        ("quy", "2026-09", None),
        ("nam", "2025", "2025"),
        ("nam", 2025, "2025"),
        ("nam", "2025-06-01", "2025"),
        ("nam", 2025.0, None),
        ("nam", 1798070400, None),
        ("nam", True, None),
        *((tan_suat, 2025, None) for tan_suat in ("ngay", "thang", "quy")),
        *((tan_suat, None, None) for tan_suat in ("ngay", "thang", "quy", "nam")),
        ("ngay", {"d": "2026-12-24"}, None),
        ("ngay", ["2026-12-24"], None),
    ],
)
def test_doc_ky_khi_khong_khai_dang_ngay(tan_suat, gia_tri, ky):
    so = cac_so({"d": gia_tri, "v": 1.5}, D_V, tan_suat)
    assert so == ({ky: {1.5}} if ky else {})


@pytest.mark.parametrize(
    "tan_suat, dang_ngay, gia_tri, ky",
    [
        # Cùng một chữ, hai cách đọc: chỉ theo khuôn đã khai.
        ("ngay", "%d/%m/%Y", "05/12/2026", "2026-12-05"),
        ("ngay", "%m/%d/%Y", "05/12/2026", "2026-05-12"),
        ("ngay", "%m/%d/%Y", "24/12/2026", None),
        ("ngay", "%d/%m/%Y", "24/12/20261", None),
        ("ngay", "%d/%m/%Y", "2026-12-24", None),
        ("ngay", "%Y%m%d", 20261224, None),
        ("ngay", "%d/%m/%Y", None, None),
        ("ngay", "%d %b %Y", "24 Dec 2026 08:00", "2026-12-24"),
        ("ngay", "%Y%m%d", "20261224T080000", "2026-12-24"),
        ("thang", "%d/%m/%Y", "30/11/2026", "2026-11"),
        ("thang", "%m/%Y", "11/2026", "2026-11"),
        ("quy", "%d/%m/%Y", "30/09/2026 00:00", "2026-Q3"),
        ("nam", "%d/%m/%Y", "31/12/2025", "2025"),
    ],
)
def test_doc_ky_theo_dang_ngay_da_khai(tan_suat, dang_ngay, gia_tri, ky):
    so = cac_so({"d": gia_tri, "v": 1.5}, D_V | {"dang_ngay": dang_ngay}, tan_suat)
    assert so == ({ky: {1.5}} if ky else {})


# Ngày 23/12/2026, hoặc một kỳ khác, ở những kiểu viết hay gặp.
NGAY_KIEU_LA = [
    1797984000, 1797984000000, "1797984000", 20261223, "20261223", "202610", "2026M10",
    "23 Dec 2026", "Dec 23, 2026", "Wed, 23 Dec 2026", "23-Dec-26", "Oct 2026", "T10/2026",
    "Thứ Tư, 23/12/2026", "tháng 10 năm 2026", "Quý 3/2026", "23/12/2026", "23/12", "2026/12/23",
    "2026-W52", "2026-12-23+07:00", "hôm qua", "", None, True, {}, [],
    unicodedata.normalize("NFD", "Quý 3/2026"),
]  # fmt: skip


@pytest.mark.parametrize("ngay", NGAY_KIEU_LA, ids=repr)
@pytest.mark.parametrize("tan_suat", ["ngay", "thang", "quy", "nam"])
def test_ngay_viet_kieu_chua_khai_thi_khong_doan(ngay, tan_suat):
    assert cac_so({"d": ngay, "v": 1.5}, D_V, tan_suat) == {}
    # Kể cả khi object bao ngoài mang một ngày đọc được: số trong đó là của ngày lạ kia.
    trong_con = {"d": HOM_NAY, "cu": [{"d": ngay, "v": 1.5}]}
    assert cac_so(trong_con, D_V | {"truong": "cu.v"}, tan_suat) == {}


def test_mot_object_co_hai_ngay_thi_chi_theo_truong_da_khai():
    tra_ve = {"trading_date": "2026-11-02", "updated_at": f"{HOM_NAY}T09:00", "price": 61.2}
    cach = {"truong_ky": "trading_date", "truong": "price"}
    assert cac_so(tra_ve, cach, "ngay") == {"2026-11-02": {61.2}}
    assert cac_so(tra_ve, cach, "thang") == {"2026-11": {61.2}}


def test_ngay_cong_bo_o_thang_sau_khong_doi_ky_cua_so():
    tra_ve = {"period": "2026-10", "updated_at": "2026-11-06", "value": 1.11}
    assert cac_so(tra_ve, CACH_CHI_BAO | {"loc": {}}, "thang") == {"2026-10": {1.11}}


# --- Đường đi tới con số ---


@pytest.mark.parametrize(
    "tra_ve, truong, so",
    [
        ({"d": HOM_NAY, "v": 1.5}, "v", {1.5}),
        ([[{"d": HOM_NAY, "v": 1.5}]], "v", {1.5}),
        ({"x": [{"y": {"d": HOM_NAY, "v": 1.5}}]}, "v", {1.5}),
        ({"d": HOM_NAY, "a": {"b": {"v": 1.5}}}, "a.b.v", {1.5}),
        ({"d": HOM_NAY, "a": [[{"b": [{"v": 1.5}, {"v": 2.5}]}], {"b": {"v": 3.5}}]}, "a.b.v",
         {1.5, 2.5, 3.5}),
        ({"d": HOM_NAY, "a": [{"v": 1.5}, {"v": 1.5}, {"la": 1}]}, "a.v", {1.5}),
        # Số nằm chỗ khác thì không lấy, dù cùng tên hay cùng ngày.
        ({"d": HOM_NAY, "a": {"v": 1.5}}, "v", None),
        ({"d": HOM_NAY, "v": 1.5}, "a.v", None),
        ({"d": HOM_NAY, "a": {"b": {"v": 1.5}}}, "a.v", None),
        ({"d": HOM_NAY, "a": 1.5}, "a.v", None),
        ({"d": HOM_NAY, "v": {"v": 1.5}}, "v", None),
        ({"dau": {"d": HOM_NAY}, "than": {"v": 1.5}}, "v", None),
        ({"v": 1.5, "dau": {"d": HOM_NAY}}, "v", None),
        ({"d": HOM_NAY, "cu": [{"x": "2026-12-23", "v": 1.5}]}, "v", None),
        # Ngày nằm ở tên trường thì không khai được, nên không lấy.
        ({"d": HOM_NAY, "2026-12-23": {"v": 1.5}}, "v", None),
        ({"2026-12-24": {"v": 1.5}}, "v", None),
        ({"d": HOM_NAY}, "v", None),
        ([], "v", None),
        (1.5, "v", None),
        (None, "v", None),
    ],
)  # fmt: skip
def test_truong_la_duong_di_tu_object_mang_ngay(tra_ve, truong, so):
    assert cac_so(tra_ve, D_V | {"truong": truong}, "ngay") == ({HOM_NAY: so} if so else {})


@pytest.mark.parametrize(
    "ngay_con, so",
    [
        ("2026-12-23", {"2026-12-23": {1.5}}),
        (f"{HOM_NAY}T01:00", {HOM_NAY: {1.5}}),
        ("23/12/2026", {}),
    ],
)
def test_so_thuoc_ve_object_mang_ngay_gan_no_nhat(ngay_con, so):
    tra_ve = {"d": HOM_NAY, "cu": {"d": ngay_con, "v": 1.5}}
    for truong in ("v", "cu.v"):
        assert cac_so(tra_ve, D_V | {"truong": truong}, "ngay") == so


@pytest.mark.parametrize(
    "gia_tri", [None, True, [1.5], ["1.5"], {}, math.nan, math.inf, -math.inf, 10**400], ids=repr
)
def test_khong_phai_mot_con_so_thi_bo_qua(gia_tri):
    assert cac_so([{"d": HOM_NAY, "v": gia_tri}], D_V, "ngay") == {}
    ca_hai = [{"d": HOM_NAY, "v": gia_tri}, {"d": HOM_NAY, "v": 2.5}]
    assert cac_so(ca_hai, D_V, "ngay") == {HOM_NAY: {2.5}}


@pytest.mark.parametrize(
    "chu, so",
    [
        ("1222.22", 1222.22),
        ("1.5", 1.5),
        ("-0.35", -0.35),
        ("0", 0),
        ("1200", 1200),
        ("1.50", 1.5),
        ("12345678901234567890", 12345678901234567890),
    ],
)
def test_so_viet_dang_chu_doc_nhu_con_so(chu, so):
    assert cac_so([{"d": HOM_NAY, "v": chu}], D_V, "ngay") == {HOM_NAY: {float(so)}}
    # Cùng một số mà chỗ viết chữ, chỗ viết số thì vẫn chỉ là một số.
    ca_hai = [{"d": HOM_NAY, "v": chu}, {"d": HOM_NAY, "v": so}]
    assert cac_so(ca_hai, D_V, "ngay") == {HOM_NAY: {float(so)}}


@pytest.mark.parametrize(
    "chu",
    ["1,222.22", "1.222,22", "5,4%", "5.4%", " 5", "5 ", "5\n", "1e3", "", "-", "+5", "--5", ".5",
     "5.", "1.2.3", "1_000", "0x10", "nan", "NaN", "inf", "-Infinity", "٥", "５", "năm", "9" * 400],
    ids=lambda chu: repr(chu[:12]),
)  # fmt: skip
def test_chu_viet_kieu_khac_thi_khong_doan_la_so(chu):
    assert cac_so([{"d": HOM_NAY, "v": chu}], D_V, "ngay") == {}
    assert cac_so([{"d": HOM_NAY, "v": chu}, {"d": HOM_NAY, "v": 2.5}], D_V, "ngay") == {
        HOM_NAY: {2.5}
    }


# --- loc ---


@pytest.mark.parametrize(
    "trong_khai, trong_tra_ve, khop",
    [
        ("12", "12", True),
        ("12", 12, False),
        (12, 12, True),
        (12, "12", False),
        (1, True, False),
        (True, 1, False),
        (True, True, True),
        ("USD", "usd", False),
        ("USD", "USD ", False),
        ("USD", None, False),
    ],
)
def test_loc_phai_bang_dung_ca_kieu(trong_khai, trong_tra_ve, khop):
    cach = D_V | {"loc": {"m": trong_khai}}
    tra_ve = {"d": HOM_NAY, "m": trong_tra_ve, "v": 1.5}
    assert cac_so(tra_ve, cach, "ngay") == ({HOM_NAY: {1.5}} if khop else {})


@pytest.mark.parametrize(
    "tra_ve, khop",
    [
        ({"m": "a", "ds": [{"d": HOM_NAY, "x": [{"v": 1.5}]}]}, True),
        ({"ds": [{"d": HOM_NAY, "m": "a", "x": [{"v": 1.5}]}]}, True),
        ({"d": HOM_NAY, "x": [{"m": "a", "v": 1.5}]}, True),
        # Chỗ gần con số nhất thắng, kể cả khi chỗ đó để trống.
        ({"m": "a", "d": HOM_NAY, "x": [{"m": "b", "v": 1.5}]}, False),
        ({"m": "b", "d": HOM_NAY, "x": [{"m": "a", "v": 1.5}]}, True),
        ({"m": "a", "ds": [{"d": HOM_NAY, "m": None, "x": [{"v": 1.5}]}]}, False),
        # Object nằm cạnh thì không phải là object bao ngoài.
        ({"d": HOM_NAY, "x": [{"v": 1.5}], "canh": {"m": "a"}}, False),
        ({"d": HOM_NAY, "x": [{"v": 1.5, "duoi": {"m": "a"}}]}, False),
    ],
)
def test_loc_tra_tu_object_chua_so_len_cac_object_bao_ngoai(tra_ve, khop):
    cach = {"truong_ky": "d", "truong": "x.v", "loc": {"m": "a"}}
    assert cac_so(tra_ve, cach, "ngay") == ({HOM_NAY: {1.5}} if khop else {})


def test_tra_ve_lon_van_doc_duoc():
    dong = [{"d": f"{nam}-12-24", "v": nam, "x": {"y": [1, 2]}} for nam in range(1000, 9000)]
    so = cac_so(json.loads(json.dumps({"data": {"rows": dong}})), D_V, "ngay")
    assert len(so) == 8000 and so["2026-12-24"] == {2026}
