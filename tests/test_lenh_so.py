"""Kiểm thử ở mức lệnh: chọn số giữa nhiều nguồn, lối ra khi số bị giữ lại, trang quét."""

import json
import re
import subprocess
import sys

import pytest
import yaml
from mau_tra_ve import (
    CACH_LAI_SUAT,
    CACH_LAI_SUAT_FINHAY,
    LAI_SUAT_FINHAY,
    LAI_SUAT_SSI,
)
from test_lenh import (
    BAI_CPI,
    CAC_MO_TA,
    CHU_NHAT,
    DOC_TIN_ROI_SU_KIEN,
    DU_BAO,
    GIA_BZ,
    LAN_DAU,
    LAY_BRENT,
    NSO,
    TIN_FED,
    ban_sao_chuong_trinh,
    bo_ba,
    brent,
    ca_tuan,
    chep_dong_y,
    cpi_finhay,
    kho,  # noqa: F401
    kho_brent,  # noqa: F401
    lam_theo_loi_in,
    mo_ta,
    muc_nhap,
    qua,
    trang_cpi,
    trang_fed_trai_phieu,
    trang_treasury,
    ty_gia_finhay,
    ty_gia_ssi,
)

from macrostudy import chuoi, phien
from macrostudy.nguon import bls


def so_dang_dung(kho, ma):
    [m] = [m for m in chuoi.doc_mo_ta(kho.goc / "cauhinh/chuoi").values() if m.ma == ma]
    d = chuoi.moi_nhat(m, kho.goc / "dulieu")
    return d.ky, d.gia_tri, d.nguon


# --- Nhiều nguồn cho cùng một kỳ ---


def tuan_cpi(kho, ngay, nso=None, finhay=None):
    """Một Chủ nhật. `nso` là (số, năm, tháng), None là trang hỏng; `finhay` là (kỳ, số)."""
    kho.ngay(ngay)
    for url in (NSO, BAI_CPI):
        kho.mang.trang.pop(url, None)
    if nso:
        kho.mang.trang |= trang_cpi(*nso)
    tai = kho.lenh("tai")
    nhap = kho.nhap([cpi_finhay(*finhay)]) if finhay else None
    return tai, nhap, kho.chay("su-kien", "ket-luan")


def test_so_du_phong_khong_thay_so_chinh_thuc_cua_cung_ky(kho):
    tuan_cpi(kho, "2026-12-20", nso=("3,10", 2026, 11))
    _, nhap, kq = tuan_cpi(kho, "2026-12-27", finhay=("2026-11", 4.0))
    assert "kỳ 2026-11: finhay ghi 4 còn nso ghi 3,1, dùng số của nso" in nhap.dong("Mục 1")[0]
    # Hai nguồn lệch nhau không phải là thiếu số.
    assert kq.ket_luan == "KHÔNG ĐỔI"
    assert so_dang_dung(kho, "vn_cpi_yoy") == ("2026-11", 3.1, "nso")
    _, _, kq = tuan_cpi(kho, "2027-01-10", nso=("4,90", 2026, 12))
    ly_do = kq.lan_chay.thieu["vn_cpi_yoy"]
    assert "chờ nguồn thứ hai" in ly_do and "so với 3,1 của kỳ 2026-11" in ly_do


def test_so_chinh_thuc_dung_thi_khong_bi_coi_la_bat_thuong_vi_so_du_phong(kho):
    tuan_cpi(kho, "2026-12-20", nso=("3,10", 2026, 11))
    tuan_cpi(kho, "2026-12-27", finhay=("2026-11", 4.0))
    tuan_cpi(kho, "2027-01-03", nso=("3,10", 2026, 11))
    assert so_dang_dung(kho, "vn_cpi_yoy") == ("2026-11", 3.1, "nso")
    _, _, kq = tuan_cpi(kho, "2027-01-10", nso=("2,90", 2026, 12))
    assert kq.ket_luan == "KHÔNG ĐỔI"
    assert bo_ba(kho.doc("vn_cpi_yoy"))[-1] == ("2026-12", 2.9, "nso", "nhan")


def test_nguon_du_phong_ghi_truoc_roi_nguon_chinh_ve(kho):
    tuan_cpi(kho, "2026-11-29", nso=("5,09", 2026, 10))
    tuan_cpi(kho, "2026-12-20", finhay=("2026-11", 5.09))
    assert so_dang_dung(kho, "vn_cpi_yoy") == ("2026-11", 5.09, "finhay")
    tai, _, kq = tuan_cpi(kho, "2026-12-27", nso=("4,60", 2026, 11))
    assert "finhay ghi 5,09 còn nso ghi 4,6, dùng số của nso" in tai.dong("vn_cpi_yoy")[0]
    assert kq.ket_luan == "KHÔNG ĐỔI"
    assert so_dang_dung(kho, "vn_cpi_yoy") == ("2026-11", 4.6, "nso")
    # Số đã nằm trong kho thì tuần sau không nhắc lại.
    tai, _, _ = tuan_cpi(kho, "2027-01-03", nso=("4,60", 2026, 11))
    assert "còn nso ghi" not in tai.chu


def test_hai_nguon_khop_nhau_thi_khong_nhac(kho):
    tuan_cpi(kho, "2026-12-20", nso=("3,10", 2026, 11))
    _, nhap, _ = tuan_cpi(kho, "2026-12-27", finhay=("2026-11", 3.15))
    assert "dùng số của" not in nhap.chu


@pytest.mark.parametrize("dao", [False, True])
def test_hai_nguon_trong_mot_tep_theo_thu_tu_nao_cung_nhu_nhau(kho, dao):
    kho.ghi_app(bat_buoc=["usd_vnd"])
    kho.ghi_so("usd_vnd", ("2026-12-18", 26300, "2026-12-20", "finhay", "nhan"))
    hai = [ty_gia_finhay("2026-12-25", 26000), ty_gia_ssi("2026-12-25", 26700)]
    nhap, kq = ca_tuan(kho, *(hai[::-1] if dao else hai))
    assert "ssi ghi 26700 còn finhay ghi 26000, dùng số của finhay" in nhap.chu
    assert kq.ket_luan == LAN_DAU
    assert so_dang_dung(kho, "usd_vnd") == ("2026-12-25", 26000, "finhay")
    kho.ngay("2027-01-03")
    _, kq = ca_tuan(kho, ty_gia_finhay("2027-01-01", 26600))
    assert "so với 26000 của kỳ 2026-12-25" in kq.lan_chay.thieu["usd_vnd"]


# --- Nguồn thứ hai không bao giờ trả lời ---

BLS_HET_LUOT = json.dumps(
    {"status": "REQUEST_NOT_PROCESSED", "message": ["daily threshold reached"], "Results": {}}
)
THAT_NGHIEP = mo_ta(
    "us_that_nghiep",
    tan_suat="thang",
    quyen={"bls": "luu", "finhay": "chua_ro"},
    buoc_bat_thuong=0.5,
    tre_cong_bo_ngay=10,
    lay_qua={"finhay": qua("x", truong_ky="period", truong="value", loc={"indicator": "that"})},
)
DONG_THAT_NGHIEP = '- {ma: us_that_nghiep, ky: "2026-11", gia_tri: 5.2}'


def that_nghiep(ky, gia_tri):
    tra_ve = {"indicator": "that", "series": [{"period": ky, "value": gia_tri}]}
    return muc_nhap("us_that_nghiep", ky, gia_tri, tra_ve)


@pytest.fixture
def kho_bls(kho):
    """BLS hết lượt mãi, chỉ còn Finhay; tháng 10 ở mức 4,3."""
    kho.ghi_mo_ta(THAT_NGHIEP)
    kho.ghi_app(bat_buoc=["us_that_nghiep"])
    kho.ghi_so("us_that_nghiep", ("2026-10", 4.3, "2026-11-08", "bls", "nhan"))
    kho.mang.trang[bls.URL["us_that_nghiep"]] = BLS_HET_LUOT
    return kho


def test_nguon_thu_hai_im_lang_thi_tu_tuan_sau_co_dong_de_dong_y(kho_bls):
    kho = kho_bls
    nhap, kq = ca_tuan(kho, that_nghiep("2026-11", 5.2))
    ly_do = kq.lan_chay.thieu["us_that_nghiep"]
    assert ly_do.startswith("số bất thường, chờ nguồn thứ hai") and "hết lượt" in ly_do
    assert "da_dong_y_so" not in nhap.chu + kq.chu
    # Chạy lại trong ngày thì vẫn là tuần đầu.
    assert "da_dong_y_so" not in kho.lenh("tai").chu
    for ngay in ("2027-01-03", "2027-01-10"):
        kho.ngay(ngay)
        assert DONG_THAT_NGHIEP in kho.lenh("tai").dong("us_that_nghiep")[0]
        nhap, kq = ca_tuan(kho, that_nghiep("2026-11", 5.2))
        ly_do = kq.lan_chay.thieu["us_that_nghiep"]
        assert ly_do.startswith("số bất thường, chờ nguồn thứ hai") and "hết lượt" in ly_do
        assert DONG_THAT_NGHIEP in ly_do and "cauhinh/app.yaml" in ly_do
        assert kq.dong(DONG_THAT_NGHIEP)[0].startswith("Thiếu, us_that_nghiep")

    assert chep_dong_y(kho, kq.chu) == DONG_THAT_NGHIEP
    assert "lấy từ finhay" in kho.lenh("can-nhap").dong("us_that_nghiep")[0]
    assert ca_tuan(kho, that_nghiep("2026-11", 5.2))[1].ket_luan == "KHÔNG ĐỔI"
    kho.ngay("2027-01-17")
    assert ca_tuan(kho, that_nghiep("2026-12", 5.3))[1].ket_luan == "KHÔNG ĐỔI"


def test_nguon_chinh_cong_bo_so_khac_han_so_du_phong_thi_tuan_sau_co_loi_ra(kho):
    """Số bị giữ nằm đúng ở kỳ mà nguồn dự phòng đã được nhận, không phải ở kỳ mới hơn."""
    kho.ghi_so("vn_cpi_yoy", ("2026-10", 3.0, "2026-11-08", "nso", "nhan"))
    assert tuan_cpi(kho, "2026-12-20", finhay=("2026-11", 3.2))[2].ket_luan == LAN_DAU
    nso = ("5,20", 2026, 11)
    _, _, kq = tuan_cpi(kho, "2026-12-27", nso=nso)
    ly_do = kq.lan_chay.thieu["vn_cpi_yoy"]
    assert "nso ghi 5,2 còn finhay ghi 3,2" in ly_do and "da_dong_y_so" not in ly_do
    _, _, kq = tuan_cpi(kho, "2027-01-03", nso=nso)
    assert "Nếu số đã thật sự sang mức mới thì chủ app" in kq.lan_chay.thieu["vn_cpi_yoy"]
    assert chep_dong_y(kho, kq.chu) == '- {ma: vn_cpi_yoy, ky: "2026-11", gia_tri: 5.2}'
    assert tuan_cpi(kho, "2027-01-03", nso=nso)[2].ket_luan == "KHÔNG ĐỔI"
    assert so_dang_dung(kho, "vn_cpi_yoy") == ("2026-11", 5.2, "nso")


def test_so_dang_cho_lai_doi_thi_van_tinh_cho_tu_lan_dau(kho):
    kho.ghi_so("vn_cpi_yoy", ("2026-10", 3.0, "2026-11-08", "nso", "nhan"))
    assert "da_dong_y_so" not in tuan_cpi(kho, "2026-12-20", nso=("5,20", 2026, 11))[2].chu
    kq = tuan_cpi(kho, "2026-12-27", nso=("5,40", 2026, 11))[2]
    assert chep_dong_y(kho, kq.chu) == '- {ma: vn_cpi_yoy, ky: "2026-11", gia_tri: 5.4}'


def test_so_cho_da_tung_duoc_xac_nhan_thi_lan_sua_moi_van_la_tuan_dau(kho):
    kho.ghi_so(
        "vn_cpi_yoy",
        ("2026-10", 3.0, "2026-11-08", "nso", "nhan"),
        ("2026-11", 5.2, "2026-12-20", "nso", "cho_xac_nhan"),
        ("2026-11", 5.2, "2026-12-27", "nso", "nhan"),
    )
    nso = ("9,00", 2026, 11)
    _, _, kq = tuan_cpi(kho, "2027-01-03", nso=nso)
    assert "chờ nguồn thứ hai" in kq.lan_chay.thieu["vn_cpi_yoy"]
    assert "da_dong_y_so" not in kq.chu
    assert "da_dong_y_so" in tuan_cpi(kho, "2027-01-10", nso=nso)[2].chu


def test_so_cho_cu_da_bi_vuot_qua_thi_so_la_moi_van_la_tuan_dau(kho_bls):
    kho_bls.ghi_so("us_that_nghiep", ("2026-09", 9.0, "2026-10-04", "bls", "cho_xac_nhan"))
    _, kq = ca_tuan(kho_bls, that_nghiep("2026-11", 5.2))
    ly_do = kq.lan_chay.thieu["us_that_nghiep"]
    assert ly_do.startswith("số bất thường, chờ nguồn thứ hai") and "da_dong_y_so" not in ly_do


def test_nguon_sang_ky_moi_thi_dong_de_dong_y_theo_so_moi_nhat(kho_bls):
    ca_tuan(kho_bls, that_nghiep("2026-11", 5.2))
    kho_bls.ngay("2027-01-17")
    _, kq = ca_tuan(kho_bls, that_nghiep("2026-12", 5.3))
    assert chep_dong_y(kho_bls, kq.chu) == '- {ma: us_that_nghiep, ky: "2026-12", gia_tri: 5.3}'
    assert ca_tuan(kho_bls, that_nghiep("2026-12", 5.3))[1].ket_luan == "KHÔNG ĐỔI"


def test_dang_cho_ma_nguon_du_phong_chua_sang_ky_moi_thi_van_neu_du_ly_do(kho_bls):
    ca_tuan(kho_bls, that_nghiep("2026-11", 5.2))
    kho_bls.ngay("2027-01-17")
    _, kq = ca_tuan(kho_bls, that_nghiep("2026-11", 5.2))
    ly_do = kq.lan_chay.thieu["us_that_nghiep"]
    assert ly_do.startswith("số bất thường, chờ nguồn thứ hai") and DONG_THAT_NGHIEP in ly_do
    assert "finhay mới có kỳ 2026-11, cần kỳ 2026-12" in ly_do and "hết lượt" in ly_do


@pytest.mark.parametrize("dao", [False, True])
def test_hai_nguon_lech_nhau_thi_dong_y_mot_so_la_xong(kho, dao):
    """Nguồn kia vẫn ghi số khác, nhưng chủ app đã chọn số cho kỳ đó."""
    kho.ghi_app(bat_buoc=["usd_vnd"])
    kho.ghi_so("usd_vnd", ("2026-12-11", 26000, "2026-12-13", "finhay", "nhan"))
    for ngay, ky in (("2026-12-20", "2026-12-18"), (CHU_NHAT, "2026-12-25")):
        kho.ngay(ngay)
        hai = [ty_gia_finhay(ky, 27000), ty_gia_ssi(ky, 27800)]
        _, kq = ca_tuan(kho, *(hai[::-1] if dao else hai))
        assert "usd_vnd" in kq.lan_chay.thieu
    chep_dong_y(kho, kq.chu)
    assert ca_tuan(kho, *(hai[::-1] if dao else hai))[1].ket_luan == "KHÔNG ĐỔI"


# --- Số đã đồng ý mà nguồn sửa lại ---


def thay_dong_y(kho, chu):
    """Làm như chủ app: thay dòng cũ bằng dòng trong lời báo."""
    [dong] = set(re.findall(r"- \{.*?\}", chu))
    kho.ghi_app(da_dong_y_so=yaml.safe_load(dong))


def test_so_da_dong_y_bi_nguon_sua_thi_bao_thay_dong_cu(kho_brent):
    kho = kho_brent
    _, kq = ca_tuan(kho, brent("2026-12-25", 95.0))
    assert "THAY" not in kq.chu
    chep_dong_y(kho, kq.chu)
    ca_tuan(kho, brent("2026-12-25", 95.0))
    _, kq = ca_tuan(kho, brent("2026-12-25", 96.0))
    ly_do = kq.lan_chay.thieu["brent"]
    assert "THAY dòng cũ" in ly_do and '- {ma: brent, ky: "2026-12-25", gia_tri: 96.0}' in ly_do
    thay_dong_y(kho, kq.chu)
    assert ca_tuan(kho, brent("2026-12-25", 96.0))[1].ket_luan == LAN_DAU


def test_so_da_dong_y_bi_sua_o_chuoi_co_hai_nguon_thi_cung_bao_thay(kho_bls):
    kho = kho_bls
    ca_tuan(kho, that_nghiep("2026-11", 5.2))
    kho.ghi_app(da_dong_y_so=[{"ma": "us_that_nghiep", "ky": "2026-11", "gia_tri": 5.2}])
    ca_tuan(kho, that_nghiep("2026-11", 5.2))
    _, kq = ca_tuan(kho, that_nghiep("2026-11", 5.4))
    ly_do = kq.lan_chay.thieu["us_that_nghiep"]
    assert "THAY dòng cũ" in ly_do
    assert '- {ma: us_that_nghiep, ky: "2026-11", gia_tri: 5.4}' in ly_do


def test_dong_y_hai_so_cho_mot_ky_thi_noi_giu_dong_nao(kho):
    muc = {"ma": "brent", "ky": "2026-12-25", "gia_tri": 95.0}
    kho.ghi_app(da_dong_y_so=[muc, muc | {"gia_tri": 96.0}])
    kq = kho.lenh("tai")
    assert kq.ma_thoat == 1 and "hai lần" in kq.chu and "giữ lại dòng mới nhất" in kq.chu


def test_dong_y_so_o_dung_ky_dang_can_thi_nhap_lai_duoc_ngay(kho_bls):
    """Không chạy lại tai: can-nhap vẫn phải cho hỏi lại nguồn vừa đưa số lạ."""
    kho = kho_bls
    kho.lenh("tai")
    kho.nhap([that_nghiep("2026-11", 5.2)])
    assert "không còn nguồn nào" in kho.lenh("can-nhap").dong("us_that_nghiep")[0]
    kho.ghi_app(da_dong_y_so=[{"ma": "us_that_nghiep", "ky": "2026-11", "gia_tri": 5.2}])
    assert "lấy từ finhay" in kho.lenh("can-nhap").dong("us_that_nghiep")[0]
    kho.nhap([that_nghiep("2026-11", 5.2)])
    assert not kho.lenh("can-nhap").dong("us_that_nghiep")
    assert kho.chay("su-kien", "ket-luan").ket_luan == LAN_DAU


# --- Nguồn chính sửa số của kỳ cũ ---

SO_DA_SUA = '- {ma: us_10y, ky: "2026-12-24", gia_tri: 5.6}'


def tuan_us_10y(kho, ngay, so, fed=None):
    """Một Chủ nhật chỉ theo dõi us_10y; Treasury có các số này."""
    kho.ngay(ngay)
    kho.ghi_app(bat_buoc=["us_10y"])
    if fed:
        kho.mang.trang |= trang_fed_trai_phieu({n: (4.2, g) for n, g in fed.items()})
    kho.mang.trang |= trang_treasury({n: (4.2, g) for n, g in so.items()}, kho.hom_nay.year)
    return kho.chay("tai", "su-kien", "ket-luan")


def test_so_sua_lai_cua_ky_cu_bi_giu_thi_tuan_nao_cung_nhac(kho):
    tuan_us_10y(kho, CHU_NHAT, {"2026-12-23": 4.5, "2026-12-24": 4.5})
    da_sua = {"2026-12-23": 4.5, "2026-12-24": 5.6}
    kq = tuan_us_10y(kho, "2027-01-03", da_sua | {"2027-01-01": 4.6})
    [nhac] = kq.dong("Nhắc, us_10y")
    assert "treasury đã sửa số của kỳ 2026-12-24 từ 4,5 thành 5,6" in nhac
    assert "vẫn dùng 4,5" in nhac and "da_dong_y_so" not in kq.chu
    assert kq.ket_luan == "KHÔNG ĐỔI"
    for ngay in ("2027-01-10", "2027-01-17"):
        kq = tuan_us_10y(kho, ngay, da_sua | {"2027-01-08": 4.6, "2027-01-15": 4.6})
        [nhac] = kq.dong("Nhắc, us_10y")
        assert SO_DA_SUA in nhac and "cauhinh/app.yaml" in nhac and kq.ket_luan == "KHÔNG ĐỔI"

    assert chep_dong_y(kho, kq.chu) == SO_DA_SUA
    kq = kho.chay("tai", "su-kien", "ket-luan")
    assert not kq.dong("Nhắc, us_10y") and kq.ket_luan == "KHÔNG ĐỔI"
    assert ("2026-12-24", 5.6, "treasury", "nhan") in bo_ba(kho.doc("us_10y"))


def test_dong_y_so_sua_lai_cua_ky_cu_thi_buoc_tai_nhan_ngay(kho_brent):
    """Finhay không được ghi lùi kỳ, nên không có cách nào nhập lại số của kỳ cũ."""
    kho = kho_brent
    kho.ghi_so(
        "brent",
        ("2026-12-24", 77.5, "2026-12-24", "finhay", "nhan"),
        ("2026-12-24", 95.0, "2026-12-26", "finhay", "cho_xac_nhan"),
        ("2026-12-25", 77.6, CHU_NHAT, "finhay", "nhan"),
    )
    kho.ngay("2027-01-03")
    kq = kho.lenh("tai")
    assert kq.dong("Nhắc, brent") and len(kho.doc("brent")) == 4
    chep_dong_y(kho, kq.chu)

    kq = kho.lenh("tai")
    [dong] = kq.dong("đã nhận")
    assert "brent: số 95 của kỳ 2026-12-24 từ finhay" in dong and "da_dong_y_so" in dong
    assert not kq.dong("Nhắc, brent") and "thêm 1 dòng" in kq.chu.splitlines()[-1]
    da_nhan = chuoi.Diem("2026-12-24", 95.0, "2027-01-03", "finhay", "nhan")
    assert kho.doc("brent")[4:] == [da_nhan]
    assert so_dang_dung(kho, "brent") == ("2026-12-25", 77.6, "finhay")
    assert not kho.lenh("tai").dong("đã nhận") and len(kho.doc("brent")) == 5

    # Finhay vẫn còn nguyên lượt ghi số mới của hôm nay.
    assert "lấy từ finhay" in kho.lenh("can-nhap").dong("brent")[0]
    assert "đã ghi" in kho.nhap([brent("2027-01-01", 77.7)]).dong("Mục 1")[0]
    assert so_dang_dung(kho, "brent") == ("2027-01-01", 77.7, "finhay")
    assert kho.chay("su-kien", "ket-luan").ket_luan == LAN_DAU


def test_dong_y_so_cu_khi_ky_moi_la_cua_nguon_kia_thi_van_con_luot_ghi(kho):
    kho.ghi_so(
        "usd_vnd",
        ("2026-12-10", 26000, "2026-12-13", "finhay", "nhan"),
        ("2026-12-17", 27000, "2026-12-20", "finhay", "cho_xac_nhan"),
        ("2026-12-24", 26100, CHU_NHAT, "ssi", "nhan"),
    )
    kho.ghi_app(da_dong_y_so=[{"ma": "usd_vnd", "ky": "2026-12-17", "gia_tri": 27000}])
    kho.ngay("2027-01-03")
    kho.lenh("tai")
    assert bo_ba(kho.doc("usd_vnd"))[3:] == [("2026-12-17", 27000, "finhay", "nhan")]
    assert "đã ghi" in kho.nhap([ty_gia_finhay("2027-01-01", 26150)]).dong("Mục 1")[0]
    # Lượt đó cũng chỉ có một.
    kq = kho.nhap([ty_gia_finhay("2027-01-02", 26160)])
    assert "hôm nay đã lấy kỳ 2027-01-01" in kq.dong("KHÔNG GHI")[0]


def test_so_cu_vua_lay_hom_nay_roi_duoc_dong_y_thi_da_het_luot_hom_nay(kho):
    kho.ghi_so(
        "usd_vnd",
        ("2026-12-25", 26000, "2026-12-26", "ssi", "nhan"),
        ("2026-12-24", 27000, CHU_NHAT, "finhay", "cho_xac_nhan"),
    )
    kho.ghi_app(da_dong_y_so=[{"ma": "usd_vnd", "ky": "2026-12-24", "gia_tri": 27000}])
    kho.lenh("tai")
    assert len(kho.doc("usd_vnd")) == 3
    kq = kho.nhap([ty_gia_finhay("2026-12-25", 26010)])
    assert "hôm nay đã lấy kỳ 2026-12-24" in kq.dong("KHÔNG GHI")[0]


def test_nhap_lai_so_da_dong_y_o_ky_moi_nhat_thi_van_het_luot_hom_nay(kho_brent):
    kho = kho_brent
    kho.ghi_so("brent", ("2026-12-25", 95.0, CHU_NHAT, "finhay", "cho_xac_nhan"))
    kho.ghi_app(da_dong_y_so=[{"ma": "brent", "ky": "2026-12-25", "gia_tri": 95.0}])
    kho.ngay("2026-12-28")
    kho.lenh("tai")
    assert len(kho.doc("brent")) == 2
    assert kho.nhap([brent("2026-12-25", 95.0)]).so_dong_them == 1
    kq = kho.nhap([brent("2026-12-28", 95.5)])
    assert "hôm nay đã lấy kỳ 2026-12-25" in kq.dong("KHÔNG GHI")[0]


def test_dong_y_so_cu_cua_nguon_nay_khong_con_duoc_ghi_thi_noi_ro(kho_brent):
    kho = kho_brent
    kho.ghi_so("brent", ("2026-12-24", 95.0, "2026-12-24", "finhay", "cho_xac_nhan"))
    kho.ghi_so("brent", ("2026-12-25", 77.6, CHU_NHAT, "finhay", "nhan"))
    kho.ghi_app(da_dong_y_so=[{"ma": "brent", "ky": "2026-12-24", "gia_tri": 95.0}])
    kho.ghi_mo_ta(mo_ta("brent", quyen={"finhay": "chi_xem"}))
    kq = kho.lenh("tai")
    [dong] = kq.dong("kỳ 2026-12-24")
    assert "chưa nhận được" in dong and "chi_xem" in dong and len(kho.doc("brent")) == 3


@pytest.mark.parametrize(
    "cac_dong",
    [
        # Số bị giữ là của nguồn đứng sau, còn số đang dùng là của nguồn đứng trước.
        [("2026-12-17", 4.5, "2026-12-20", "treasury", "nhan"),
         ("2026-12-17", 4.5, "2026-12-20", "fed", "nhan"),
         ("2026-12-17", 6.0, "2026-12-21", "fed", "cho_xac_nhan")],
        # Kỳ cũ chưa từng có số nào được nhận từ nguồn này.
        [("2026-12-17", 6.0, "2026-12-20", "treasury", "cho_xac_nhan")],
        # Nguồn đã quay lại số cũ.
        [("2026-12-17", 4.5, "2026-12-20", "treasury", "nhan"),
         ("2026-12-17", 6.0, "2026-12-21", "treasury", "cho_xac_nhan"),
         ("2026-12-17", 4.5, "2026-12-22", "treasury", "nhan")],
    ],
    ids=["nguon_dung_sau", "chua_tung_nhan", "da_quay_lai"],
)  # fmt: skip
def test_so_cho_khac_cua_ky_cu_thi_khong_nhac_la_da_sua(kho, cac_dong):
    kho.ghi_so("us_10y", ("2026-12-16", 4.5, "2026-12-20", "treasury", "nhan"), *cac_dong)
    assert not tuan_us_10y(kho, CHU_NHAT, {"2026-12-24": 4.5}).dong("Nhắc, us_10y")


def test_so_sua_lai_o_ky_moi_nhat_thi_da_tinh_la_thieu_nen_khong_nhac_them(kho):
    tuan_us_10y(kho, CHU_NHAT, {"2026-12-23": 4.5, "2026-12-24": 4.5})
    kho.mang.trang |= trang_treasury({"2026-12-23": (4.2, 4.5), "2026-12-24": (4.2, 5.6)})
    kho.mang.trang |= trang_fed_trai_phieu({"2026-12-23": (4.2, 4.5)})
    kq = kho.chay("tai", "su-kien", "ket-luan")
    assert "chờ nguồn thứ hai" in kq.lan_chay.thieu["us_10y"]
    assert not kq.dong("Nhắc, us_10y")


def test_tep_so_lieu_hong_thi_viec_nhac_khong_lam_dung_buoc_tai(kho):
    (kho.goc / "dulieu").mkdir()
    (kho.goc / "dulieu/us_10y.csv").write_text("hỏng", "utf-8")
    kq = kho.lenh("tai")
    assert "us_10y.csv" in kho.trang_thai().thieu["us_10y"] and "DỪNG" not in kq.chu


# --- can-nhap và nhap ---


def brent_nhieu_ngay(ky, gia_tri, cac_so):
    """Nhập một kỳ, còn công cụ trả nhiều ngày."""
    return muc_nhap("brent", ky, gia_tri, [GIA_BZ | {"date": k, "price": g} for k, g in cac_so])


def test_so_cho_da_bi_vuot_qua_khong_lam_giau_nguon_con_giup_duoc(kho):
    kho.ghi_mo_ta(
        mo_ta("brent", quyen={"finhay": "luu"}, buoc_bat_thuong=10, lay_qua={"finhay": LAY_BRENT})
    )
    kho.ghi_so(
        "brent",
        ("2026-12-04", 77.0, "2026-12-06", "finhay", "nhan"),
        ("2026-12-11", 95.0, "2026-12-13", "finhay", "cho_xac_nhan"),
        ("2026-12-17", 78.0, "2026-12-20", "finhay", "nhan"),
    )
    kho.lenh("tai")
    cac_so = [("2026-12-18", 78.5), ("2026-12-24", 79.0)]
    assert kho.nhap([brent_nhieu_ngay("2026-12-18", 78.5, cac_so)]).ma_thoat == 0
    assert "lấy từ finhay" in kho.lenh("can-nhap").dong("brent")[0]
    kho.nhap([brent_nhieu_ngay("2026-12-24", 79.0, cac_so)])
    assert not kho.lenh("can-nhap").dong("brent")


@pytest.mark.parametrize("gia_tri", [26050, 28500], ids=["duoc_nhan", "so_la"])
def test_so_cho_da_bi_vuot_qua_khong_giu_chuoi_o_muc_thieu(kho, gia_tri):
    """Nếu nhap còn tính số chờ ngày 25 mà can-nhap thì không, phiên cứ hỏi lại finhay mãi."""
    kho.ghi_app(bat_buoc=["usd_vnd"])
    kho.ghi_so(
        "usd_vnd",
        ("2026-12-18", 26000, "2026-12-20", "ssi", "nhan"),
        ("2026-12-25", 27000, "2026-12-25", "ssi", "cho_xac_nhan"),
        ("2026-12-26", 26100, "2026-12-26", "ssi", "nhan"),
    )
    cong_cu = {("usd_vnd", "finhay"): ty_gia_finhay("2026-12-24", gia_tri)}
    so_lan, kq = lam_theo_loi_in(kho, cong_cu)
    assert so_lan["usd_vnd", "finhay"] == 1 and kq.ket_luan == LAN_DAU
    nhap = kho.nhap([cong_cu["usd_vnd", "finhay"]])
    assert ("còn chờ xác nhận" in nhap.dong("Mục 1")[0]) is (gia_tri == 28500)


def test_so_cho_cu_cua_nguon_khac_khong_lam_mat_chuoi_da_lay_duoc(kho):
    """Bước tai đã nhận số của kỳ đó, nhập thêm một số khớp thì chuỗi vẫn là đã lấy."""
    quyen = {"treasury": "luu", "finhay": "chua_ro", "ssi": "chua_ro"}
    lay_qua = {"finhay": LAY_BRENT, "ssi": LAY_BRENT}
    kho.ghi_mo_ta(mo_ta("us_10y", quyen=quyen, cao=20, buoc_bat_thuong=0.5, lay_qua=lay_qua))
    kho.ghi_so("us_10y", ("2026-12-25", 6.0, "2026-12-26", "ssi", "cho_xac_nhan"))
    kho.lenh("tai")
    kho.nhap([brent("2026-12-25", 4.5) | {"chuoi": "us_10y"}])
    assert "us_10y" in kho.trang_thai().lay_duoc


def test_can_nhap_noi_phai_lam_gi_khi_cong_cu_hong(kho):
    kho.lenh("tai")
    cuoi = kho.lenh("can-nhap").chu.splitlines()[-1]
    assert "không gọi được" in cuoi and "không trả số" in cuoi and "để thiếu" in cuoi
    assert "không thử lại quá một lần" in cuoi and cuoi.endswith(f"thì {DOC_TIN_ROI_SU_KIEN}.")


def test_tep_nhap_rong_thi_chi_sang_su_kien(kho):
    kho.lenh("tai")
    kq = kho.nhap([])
    assert kq.ma_thoat == 1 and "nhap.json" in kq.chu and DOC_TIN_ROI_SU_KIEN in kq.chu
    assert "su-kien" not in kho.du_bao().chu


def test_tep_nhap_dung_duong_dan_tuong_doi(kho, monkeypatch):
    monkeypatch.chdir(kho.goc)
    (kho.goc / "tam").mkdir()
    for ten in ("nhap.json", "tam/nhap.json"):
        (kho.goc / ten).write_text(json.dumps([brent("2026-12-24", 77.5)]), "utf-8")
    for ten in ("nhap.json", "tam/../nhap.json"):
        kq = kho.lenh("nhap", ten)
        assert kq.ma_thoat == 1 and "tam/" in kq.chu and kho.doc("brent") == []
    assert kho.lenh("nhap", "tam/nhap.json").ma_thoat == 0 and len(kho.doc("brent")) == 1


def test_nhap_ky_cu_hon_ky_moi_nhat_cong_cu_tra_ve_thi_tu_choi(kho):
    """Nguồn này mỗi ngày chỉ ghi được một kỳ, nên kỳ đó phải là kỳ mới nhất."""
    kho.lenh("tai")
    cac_so = [("2026-12-24", 77.0), ("2026-12-25", 77.5)]
    kq = kho.nhap([brent_nhieu_ngay("2026-12-24", 77.0, cac_so)])
    assert kq.ma_thoat == 1 and kho.doc("brent") == []
    assert "công cụ đã trả kỳ mới hơn, hãy nhập kỳ mới nhất" in kq.dong("TỪ CHỐI")[0]
    assert kho.nhap([brent_nhieu_ngay("2026-12-25", 77.5, cac_so)]).ma_thoat == 0
    assert bo_ba(kho.doc("brent")) == [("2026-12-25", 77.5, "finhay", "nhan")]


def test_ky_moi_hon_chua_ket_thuc_thi_khong_tinh(kho):
    kho.mang.trang.pop(NSO)
    kho.lenh("tai")
    cac_thang = [{"period": "2026-11", "value": 3.1}, {"period": "2026-12", "value": 3.2}]
    tra_ve = {"indicator": "vn-cpi-yoy", "series": cac_thang}
    assert kho.nhap([muc_nhap("vn_cpi_yoy", "2026-11", 3.1, tra_ve)]).ma_thoat == 0
    assert len(kho.doc("vn_cpi_yoy")) == 1


# Chạy bù vào thứ Hai 28/12: công cụ trả cả dòng của hôm nay khi phiên giao dịch chưa hết.
SO_CHUA_CHOT = ("2026-12-28", 74.0)


def test_so_chua_chot_cua_hom_nay_khong_chan_ngay_giao_dich_cuoi(kho):
    kho.ghi_app(bat_buoc=["brent"])
    kho.ngay("2026-12-28")
    kho.lenh("tai")
    [dong] = kho.lenh("can-nhap").dong("brent")
    assert "Kỳ mong đợi: 2026-12-25. Cần nhập kỳ mới nhất trước hôm nay;" in dong
    assert "mới hơn" not in dong
    cac_so = [("2026-12-25", 77.5), SO_CHUA_CHOT]
    assert kho.nhap([brent_nhieu_ngay("2026-12-25", 77.5, cac_so)]).ma_thoat == 0
    assert bo_ba(kho.doc("brent")) == [("2026-12-25", 77.5, "finhay", "nhan")]
    assert kho.chay("su-kien", "ket-luan").ket_luan == LAN_DAU


@pytest.mark.parametrize("sai", [("2026-12-24", 77.0), SO_CHUA_CHOT], ids=["cu", "hom_nay"])
def test_nhap_sai_ky_thi_chi_sang_ky_da_chot_moi_nhat(kho, sai):
    kho.ngay("2026-12-28")
    kho.lenh("tai")
    cac_so = [("2026-12-24", 77.0), ("2026-12-25", 77.5), SO_CHUA_CHOT]
    [dong] = kho.nhap([brent_nhieu_ngay(*sai, cac_so)]).dong("TỪ CHỐI")
    assert dong.endswith("2026-12-25.") and kho.doc("brent") == []
    assert kho.nhap([brent_nhieu_ngay("2026-12-25", 77.5, cac_so)]).ma_thoat == 0


def test_chay_bu_giua_tuan_thi_chi_sang_ngay_moi_nhat_truoc_hom_nay(kho):
    kho.ngay("2026-12-30")
    kho.lenh("tai")
    cac_so = [("2026-12-28", 77.0), ("2026-12-29", 77.5), ("2026-12-30", 74.0)]
    [dong] = kho.nhap([brent_nhieu_ngay("2026-12-30", 74.0, cac_so)]).dong("TỪ CHỐI")
    assert dong.endswith("hãy nhập kỳ 2026-12-29.")


def test_chay_bu_thu_hai_thi_du_bao_cho_thu_sau_van_cham_duoc(kho):
    """Nhận số của thứ Hai thì kho không bao giờ có số của thứ Sáu nữa."""
    kho.ghi_so("brent", ("2026-12-24", 77.0, CHU_NHAT, "finhay", "nhan"))
    muc = {"id": "gia-dau", "chuoi": "brent", "ky": "2027-01-01", "ngay_cong_bo": "2027-01-03"}
    assert kho.du_bao(DU_BAO | muc).ma_thoat == 0
    kho.ngay("2027-01-04")
    kho.lenh("tai")
    cac_so = [("2027-01-01", 77.5), ("2027-01-04", 74.0)]
    [dong] = kho.nhap([brent_nhieu_ngay("2027-01-04", 74.0, cac_so)]).dong("TỪ CHỐI")
    assert "có thể chưa chốt" in dong and dong.endswith("hãy nhập kỳ 2027-01-01.")
    assert kho.nhap([brent_nhieu_ngay("2027-01-01", 77.5, cac_so)]).ma_thoat == 0
    assert bo_ba(kho.doc("brent"))[1:] == [("2027-01-01", 77.5, "finhay", "nhan")]
    assert ": XẢY RA." in kho.lenh("cham").dong("gia-dau")[0]


def test_truoc_hom_nay_chi_co_ky_qua_cu_thi_van_nhan_so_hom_nay(kho):
    kho.ngay("2026-12-28")
    kho.lenh("tai")
    cac_so = [("2026-12-24", 77.0), SO_CHUA_CHOT]
    assert kho.nhap([brent_nhieu_ngay(*SO_CHUA_CHOT, cac_so)]).ma_thoat == 0
    assert bo_ba(kho.doc("brent")) == [(*SO_CHUA_CHOT, "finhay", "nhan")]


def test_so_hom_nay_dang_cho_duoc_dong_y_thi_nhap_lai_duoc(kho_brent):
    """Nguồn đã ghi kỳ hôm nay thì không quay về kỳ trước được nữa."""
    kho = kho_brent
    kho.ngay("2026-12-28")
    _, kq = ca_tuan(kho, brent("2026-12-28", 95.0))
    chep_dong_y(kho, kq.chu)
    cac_so = [("2026-12-25", 94.0), ("2026-12-28", 95.0)]
    nhap, kq = ca_tuan(kho, brent_nhieu_ngay("2026-12-28", 95.0, cac_so))
    assert nhap.ma_thoat == 0 and kq.ket_luan == LAN_DAU


def test_nhap_lai_so_hom_nay_da_ghi_thi_khong_bi_chi_sang_ky_cu(kho):
    kho.ngay("2026-12-28")
    kho.lenh("tai")
    assert kho.nhap([brent_nhieu_ngay(*SO_CHUA_CHOT, [SO_CHUA_CHOT])]).ma_thoat == 0
    kq = kho.nhap([brent_nhieu_ngay(*SO_CHUA_CHOT, [("2026-12-25", 77.5), SO_CHUA_CHOT])])
    assert kq.ma_thoat == 0 and "kho đã có" in kq.dong("Mục 1")[0]
    assert bo_ba(kho.doc("brent")) == [(*SO_CHUA_CHOT, "finhay", "nhan")]


@pytest.mark.parametrize("trang_thai", ["nhan", "cho_xac_nhan"])
def test_khong_chi_sang_ky_cu_hon_ky_nguon_do_da_ghi(kho, trang_thai):
    """Thứ Sáu 8/1 đã ghi hôm Chủ nhật, thứ Hai công cụ lại thiếu dòng của thứ Sáu."""
    sua = {"tre_cong_bo_ngay": 3, "buoc_bat_thuong": 10, "lay_qua": {"finhay": LAY_BRENT}}
    kho.ghi_mo_ta(mo_ta("brent", **sua))
    kho.ghi_so("brent", ("2027-01-08", 77.5, "2027-01-10", "finhay", trang_thai))
    kho.ngay("2027-01-11")
    kho.lenh("tai")
    cac_so = [("2027-01-07", 77.0), ("2027-01-11", 74.0)]
    assert kho.nhap([brent_nhieu_ngay("2027-01-11", 74.0, cac_so)]).ma_thoat == 0
    assert bo_ba(kho.doc("brent"))[-1] == ("2027-01-11", 74.0, "finhay", "nhan")


def test_ky_nguon_kia_da_ghi_thi_van_chi_sang_ky_da_chot(kho):
    """Chỉ kỳ do chính nguồn này ghi mới cản nó ghi lùi."""
    [ty_gia] = [m for m in CAC_MO_TA if m["ma"] == "usd_vnd"]
    kho.ghi_mo_ta(ty_gia | {"tre_cong_bo_ngay": 3})
    kho.ghi_so("usd_vnd", ("2027-01-08", 26000, "2027-01-10", "ssi", "nhan"))
    kho.ngay("2027-01-11")
    kho.lenh("tai")
    cac_ngay = [
        {"symbol": "USDVND", "date": ngay, "price": so}
        for ngay, so in (("2027-01-07", 26010), ("2027-01-11", 26020))
    ]
    kq = kho.nhap([muc_nhap("usd_vnd", "2027-01-11", 26020, cac_ngay)])
    assert kq.dong("TỪ CHỐI")[0].endswith("hãy nhập kỳ 2027-01-07.")
    assert kho.nhap([muc_nhap("usd_vnd", "2027-01-07", 26010, cac_ngay)]).ma_thoat == 0


def test_ngoai_so_chua_chot_chi_co_ky_qua_cu_thi_bao_nguon_qua_cu(kho):
    kho.ngay("2026-12-28")
    kho.lenh("tai")
    kq = kho.nhap([brent_nhieu_ngay("2026-12-23", 77.0, [("2026-12-23", 77.0), SO_CHUA_CHOT])])
    assert "KHÔNG GHI" in kq.chu and kho.doc("brent") == []
    assert "finhay mới có kỳ 2026-12-23, cần kỳ 2026-12-25" in kho.trang_thai().thieu["brent"]


def test_ky_cu_hon_nhung_xac_nhan_so_dang_cho_thi_van_nhan(kho):
    kho.ghi_so("usd_vnd", ("2026-12-18", 26000, "2026-12-20", "finhay", "nhan"))
    kho.ghi_so("usd_vnd", ("2026-12-24", 27000, "2026-12-24", "finhay", "cho_xac_nhan"))
    cac_ngay = [
        {"currency_name": "USD", "sell": so, "trading_date": ngay}
        for so, ngay in ((27010, "24/12/2026"), (27020, "25/12/2026"))
    ]
    kho.lenh("tai")
    kq = kho.nhap([muc_nhap("usd_vnd", "2026-12-24", 27010, cac_ngay, "ssi")])
    assert kq.ma_thoat == 0 and "usd_vnd" in kho.trang_thai().lay_duoc
    assert bo_ba(kho.doc("usd_vnd"))[-1] == ("2026-12-24", 27000, "finhay", "nhan")


def test_nguon_duoc_luu_lich_su_thi_nhap_ky_nao_cung_duoc(kho):
    kho.ghi_mo_ta(mo_ta("brent", quyen={"finhay": "luu"}, lay_qua={"finhay": LAY_BRENT}))
    cac_so = [("2026-12-24", 77.0), ("2026-12-25", 77.5)]
    assert kho.nhap([brent_nhieu_ngay("2026-12-24", 77.0, cac_so)]).ma_thoat == 0


def test_ca_hai_ky_deu_qua_cu_thi_loi_bao_neu_ky_moi_nhat(kho):
    kho.lenh("tai")
    kq = kho.nhap([brent_nhieu_ngay("2026-12-10", 77.0, [("2026-12-10", 77), ("2026-12-16", 78)])])
    assert "finhay mới có kỳ 2026-12-16" in kq.dong("Mục 1")[0] and kho.doc("brent") == []
    assert "đã hỏi finhay, mới có kỳ 2026-12-16" in kho.lenh("can-nhap").dong("brent")[0]


# --- Kỳ mới nhất có số vô lý ---


@pytest.fixture
def kho_chi_so(kho):
    """Chuỗi brent bắt buộc, chỉ số từ 100 đến 3000 mới là hợp lý."""
    kho.ghi_mo_ta(
        mo_ta("brent", thap=100, cao=3000, buoc_bat_thuong=100, lay_qua={"finhay": LAY_BRENT})
    )
    kho.ghi_app(bat_buoc=["brent"])
    kho.lenh("tai")
    return kho


NGAY_NGHI_GHI_0 = [("2026-12-23", 0), ("2026-12-24", 1215), ("2026-12-25", 0)]


def test_ky_moi_nhat_co_so_vo_ly_thi_nhan_ky_truoc_va_noi_ro(kho_chi_so):
    kho = kho_chi_so
    kq = kho.nhap([brent_nhieu_ngay("2026-12-24", 1215, NGAY_NGHI_GHI_0)])
    [dong] = kq.dong("Mục 1")
    assert "bỏ qua kỳ 2026-12-25 vì số 0 nằm ngoài khoảng hợp lý" in dong
    # Số vô lý của một ngày cũ hơn thì không cản gì, không cần nhắc.
    assert "2026-12-23" not in dong
    assert bo_ba(kho.doc("brent")) == [("2026-12-24", 1215, "finhay", "nhan")]
    assert kho.chay("su-kien", "ket-luan").ket_luan == LAN_DAU


def test_ky_moi_nhat_co_ca_so_hop_ly_lan_vo_ly_thi_khong_bo_qua(kho_chi_so):
    """Bỏ qua thì chủ app không biết là cần khai thêm loc."""
    cac_so = [("2026-12-24", 1215), ("2026-12-25", 0), ("2026-12-25", 1220)]
    kq = kho_chi_so.nhap([brent_nhieu_ngay("2026-12-24", 1215, cac_so)])
    assert "hãy nhập kỳ mới nhất là 2026-12-25" in kq.dong("TỪ CHỐI")[0]


def test_nhap_so_vo_ly_o_ky_moi_nhat_thi_chi_sang_ky_dung_duoc(kho_chi_so):
    kho = kho_chi_so
    kq = kho.nhap([brent_nhieu_ngay("2026-12-25", 0, NGAY_NGHI_GHI_0)])
    [dong] = kq.dong("TỪ CHỐI")
    assert "số vô lý" in dong and "hãy nhập kỳ 2026-12-24" in dong
    kho.nhap([brent_nhieu_ngay("2026-12-24", 1215, NGAY_NGHI_GHI_0)])
    assert kho.chay("su-kien", "ket-luan").ket_luan == LAN_DAU


def test_so_vo_ly_ma_chi_con_so_hom_nay_thi_chi_sang_hom_nay(kho_chi_so):
    kho = kho_chi_so
    kho.ngay("2026-12-28")
    kho.lenh("tai")
    cac_so = [("2026-12-24", 1210), ("2026-12-25", 0), ("2026-12-28", 1215)]
    kq = kho.nhap([brent_nhieu_ngay("2026-12-25", 0, cac_so)])
    assert "hãy nhập kỳ 2026-12-28" in kq.dong("TỪ CHỐI")[0]
    assert kho.nhap([brent_nhieu_ngay("2026-12-28", 1215, cac_so)]).ma_thoat == 0


def test_so_vo_ly_ma_khong_con_ky_nao_du_moi_thi_khong_chi_sang_ky_cu(kho_chi_so):
    cac_so = [("2026-12-10", 1215), ("2026-12-25", 0)]
    kq = kho_chi_so.nhap([brent_nhieu_ngay("2026-12-25", 0, cac_so)])
    assert "số vô lý" in kq.chu and "2026-12-10" not in kq.chu


def test_ngoai_so_vo_ly_chi_con_ky_qua_cu_thi_ly_do_neu_ca_hai(kho_chi_so):
    kho = kho_chi_so
    cac_so = [("2026-12-10", 1215), ("2026-12-25", 0)]
    assert "KHÔNG GHI" in kho.nhap([brent_nhieu_ngay("2026-12-10", 1215, cac_so)]).chu
    ly_do = kho.chay("su-kien", "ket-luan").lan_chay.thieu["brent"]
    assert "finhay mới có kỳ 2026-12-10, cần kỳ 2026-12-24" in ly_do
    assert "bỏ qua kỳ 2026-12-25 vì số 0 nằm ngoài khoảng hợp lý" in ly_do


def test_so_vo_ly_tinh_theo_so_da_quy_doi(kho):
    lay = LAY_BRENT | {"he_so": 100}
    kho.ghi_mo_ta(mo_ta("brent", thap=1, cao=20, lay_qua={"finhay": lay}))
    kho.lenh("tai")
    cac_so = [("2026-12-24", 0.054), ("2026-12-25", 0.9)]
    kq = kho.nhap([brent_nhieu_ngay("2026-12-24", 0.054, cac_so)])
    assert "bỏ qua kỳ 2026-12-25 vì số 90 nằm ngoài" in kq.dong("Mục 1")[0]
    assert [d.gia_tri for d in kho.doc("brent")] == [5.4]


# --- Dòng cuối tuần của chuỗi theo ngày ---


def doi_ngay(tra_ve, doi):
    """Bản sao của mẫu trả về, với các ngày đã đổi."""
    chu = json.dumps(tra_ve, ensure_ascii=False)
    for cu, moi in doi.items():
        chu = chu.replace(cu, moi)
    return chu


@pytest.mark.parametrize(
    "nguon, cach, tra_ve, so_tho",
    [
        ("finhay", CACH_LAI_SUAT_FINHAY,
         doi_ngay(LAI_SUAT_FINHAY, {"24/12/2026": "27/12/2026"}), 0.099),
        ("ssi", CACH_LAI_SUAT,
         doi_ngay(LAI_SUAT_SSI, {"12/24/2026": "12/27/2026", "12/17/2026": "12/20/2026"}), 9.9),
    ],
    ids=["finhay", "ssi"],
)  # fmt: skip
def test_bang_lai_suat_chi_co_ngay_chu_nhat_thi_van_nhan(kho, nguon, cach, tra_ve, so_tho):
    kho.ghi_mo_ta(mo_ta("ls", quyen={nguon: "chua_ro"}, cao=20, lay_qua={nguon: qua("x", **cach)}))
    kho.ghi_app(bat_buoc=["ls"])
    nhap, kq = ca_tuan(kho, muc_nhap("ls", CHU_NHAT, so_tho, tra_ve, nguon))
    assert nhap.ma_thoat == 0 and kq.ket_luan == LAN_DAU
    assert bo_ba(kho.doc("ls")) == [(CHU_NHAT, 9.9, nguon, "nhan")]


@pytest.mark.parametrize(
    "trong_tuan, chi_sang",
    [
        ([("2026-12-24", 77.0), ("2026-12-25", 77.5)], "2026-12-25"),
        # Thứ Sáu nghỉ lễ: chỉ sang ngày có thật trong câu trả lời.
        ([("2026-12-23", 76.5), ("2026-12-24", 77.0)], "2026-12-24"),
        # Thứ Sáu có số vô lý thì dòng Chủ nhật cũng không được thế chỗ.
        ([("2026-12-24", 77.0), ("2026-12-25", 9999)], "2026-12-24"),
    ],
    ids=["du", "nghi_le", "thu_sau_vo_ly"],
)
@pytest.mark.parametrize("cuoi_tuan", ["2026-12-26", CHU_NHAT])
def test_lich_su_gia_co_dong_cuoi_tuan_thi_lay_ngay_trong_tuan(
    kho, trong_tuan, chi_sang, cuoi_tuan
):
    kho.lenh("tai")
    cac_so = [*trong_tuan, (cuoi_tuan, 74.0)]
    [dong] = kho.nhap([brent_nhieu_ngay(cuoi_tuan, 74.0, cac_so)]).dong("TỪ CHỐI")
    assert f"kỳ {cuoi_tuan} là cuối tuần" in dong and dong.endswith(f"hãy nhập kỳ {chi_sang}.")
    gia = dict(trong_tuan)[chi_sang]
    assert kho.nhap([brent_nhieu_ngay(chi_sang, gia, cac_so)]).ma_thoat == 0
    assert bo_ba(kho.doc("brent")) == [(chi_sang, gia, "finhay", "nhan")]


def test_nhap_dong_cuoi_tuan_vao_thu_hai_thi_chi_sang_thu_sau_da_chot(kho):
    kho.ngay("2026-12-28")
    kho.lenh("tai")
    cac_so = [("2026-12-25", 77.0), (CHU_NHAT, 74.0), ("2026-12-28", 77.5)]
    [dong] = kho.nhap([brent_nhieu_ngay(CHU_NHAT, 74.0, cac_so)]).dong("TỪ CHỐI")
    assert dong.endswith("hãy nhập kỳ 2026-12-25.")


def test_nhap_dong_cuoi_tuan_ma_truoc_do_chi_co_ky_qua_cu_thi_chi_sang_hom_nay(kho):
    """Chỉ sang kỳ quá cũ là mất số của hôm nay: kỳ đó không được ghi, và phiên thôi hỏi."""
    kho.ngay("2026-12-28")
    kho.lenh("tai")
    cac_so = [("2026-12-22", 77.0), (CHU_NHAT, 74.0), ("2026-12-28", 77.5)]
    [dong] = kho.nhap([brent_nhieu_ngay(CHU_NHAT, 74.0, cac_so)]).dong("TỪ CHỐI")
    assert dong.endswith("hãy nhập kỳ 2026-12-28.")
    assert kho.nhap([brent_nhieu_ngay("2026-12-28", 77.5, cac_so)]).ma_thoat == 0


def test_ngay_trong_tuan_deu_co_so_vo_ly_thi_van_khong_dung_dong_chu_nhat(kho):
    kho.lenh("tai")
    cac_so = [("2026-12-25", 9999), (CHU_NHAT, 74.0)]
    kq = kho.nhap([brent_nhieu_ngay(CHU_NHAT, 74.0, cac_so)])
    assert "hãy nhập kỳ 2026-12-25" in kq.dong("TỪ CHỐI")[0] and kho.doc("brent") == []


def test_ngay_trong_tuan_da_qua_cu_thi_khong_chan_so_chu_nhat(kho):
    """Bảng lãi suất ghi theo ngày gọi, còn sót một dòng của tuần trước nữa."""
    kho.lenh("tai")
    cac_so = [("2026-12-17", 74.0), (CHU_NHAT, 74.5)]
    assert kho.nhap([brent_nhieu_ngay(CHU_NHAT, 74.5, cac_so)]).ma_thoat == 0
    assert bo_ba(kho.doc("brent")) == [(CHU_NHAT, 74.5, "finhay", "nhan")]


def test_ngay_trong_tuan_con_o_phia_truoc_thi_khong_chan_so_chu_nhat(kho):
    kho.lenh("tai")
    cac_so = [(CHU_NHAT, 74.0), ("2026-12-28", 74.0)]
    assert kho.nhap([brent_nhieu_ngay(CHU_NHAT, 74.0, cac_so)]).ma_thoat == 0


@pytest.mark.parametrize(
    "cac_ky, duoc_ghi",
    [
        (["2026-12-24", "2026-12-26"], ["2026-12-24"]),
        (["2026-12-20", "2026-12-26"], None),
        (["2026-12-17", "2026-12-26"], None),
    ],
    ids=["co_ngay_trong_tuan", "chi_co_cuoi_tuan", "ngay_trong_tuan_qua_cu"],
)
def test_nguon_cong_khai_co_dong_cuoi_tuan_cung_theo_luat_do(kho, cac_ky, duoc_ghi):
    kho.mang.trang |= trang_treasury({ky: (4.2, 4.5) for ky in cac_ky})
    kho.lenh("tai")
    assert [d.ky for d in kho.doc("us_10y")] == (duoc_ghi or cac_ky)


# --- Thứ tự các mục trong tệp nhập ---


@pytest.mark.parametrize(
    "hai",
    [
        [ty_gia_finhay("2026-12-24", 26450), ty_gia_ssi("2026-12-25", 26900)],
        [ty_gia_finhay("2026-12-25", 27000), ty_gia_ssi("2026-12-25", 27010)],
        [ty_gia_ssi("2026-12-24", 26450), ty_gia_finhay("2026-12-25", 26900)],
    ],
    ids=["ky_cu_giup_ky_moi", "cung_ky", "nguon_phu_co_ky_cu"],
)
def test_thu_tu_muc_trong_tep_khong_doi_ket_qua(kho, hai, tmp_path):
    kho.ghi_so("usd_vnd", ("2026-12-18", 26000, "2026-12-20", "finhay", "nhan"))
    tep = kho.goc / "dulieu/usd_vnd.csv"
    truoc, ket_qua = tep.read_bytes(), []
    for cac_muc in (hai, hai[::-1]):
        tep.write_bytes(truoc)
        kho.lenh("tai")
        kq = kho.nhap(cac_muc)
        for thu_tu, muc in enumerate(cac_muc, 1):
            [dong] = kq.dong(f"Mục {thu_tu}")
            assert f"của kỳ {muc['ky']} từ {muc['nguon']}" in dong
        ket_qua.append((bo_ba(kho.doc("usd_vnd")), kho.trang_thai().thieu.get("usd_vnd")))
    assert ket_qua[0] == ket_qua[1]
    assert so_dang_dung(kho, "usd_vnd")[0] == "2026-12-25"


# --- Các kỳ cũ trong câu trả lời so với kho ---


def kho_hai_nguon(kho, *cac_dong, **sua):
    """Chuỗi "thu" theo ngày, lấy được qua finhay hoặc ssi, cùng một khuôn câu trả lời."""
    kho.ghi_mo_ta(
        mo_ta("thu", quyen={"finhay": "chua_ro", "ssi": "chua_ro"}, cao=20000,
              lay_qua={"finhay": LAY_BRENT, "ssi": LAY_BRENT}, **sua)
    )  # fmt: skip
    kho.ghi_so("thu", *cac_dong)


def thu(cac_so, nguon="finhay"):
    """Câu trả lời có các kỳ trong `cac_so`; nhập kỳ mới nhất."""
    ky = max(cac_so)
    tra_ve = [GIA_BZ | {"date": k, "price": g} for k, g in cac_so.items()]
    return muc_nhap("thu", ky, cac_so[ky], tra_ve, nguon)


@pytest.mark.parametrize(
    "nguon, so_cu, so_moi, nhan",
    [
        ("finhay", 4.7, 4.6, True),
        ("finhay", 4.9, 4.6, True),
        ("finhay", 5.3, 4.6, False),
        ("ssi", 4.8, 4.6, False),  # cùng một nơi thì số đã chốt không đổi
        ("finhay", 1500, 1480, True),
        ("finhay", 1500, 1300, False),
        ("finhay", 47, 4.7, False),
    ],
)
def test_hai_noi_chep_cung_mot_bang_duoc_lech_vai_bac(kho, nguon, so_cu, so_moi, nhan):
    kho_hai_nguon(kho, ("2026-12-18", so_cu, "2026-12-20", nguon, "nhan"), buoc_bat_thuong=250)
    kq = kho.nhap([thu({"2026-12-18": so_moi, "2026-12-25": so_moi}, "ssi")])
    assert bool(kq.dong("TỪ CHỐI")) is not nhan and (len(kho.doc("thu")) == 2) is nhan


@pytest.mark.parametrize(
    "cac_so, trang_thai",
    [
        ({"2026-12-18": 1234.5, "2026-12-25": 1240}, "nhan"),
        ({"2026-12-25": 1240}, "cho_xac_nhan"),  # không cho thấy kỳ trước đã đúng lại
    ],
)
def test_nguon_da_tra_dung_don_vi_tro_lai_thi_khong_phai_cho(kho, cac_so, trang_thai):
    kho_hai_nguon(
        kho,
        ("2026-12-18", 1234.5, "2026-12-20", "finhay", "nhan"),
        ("2026-12-18", 123.45, "2026-12-20", "ssi", "cho_xac_nhan"),
        buoc_bat_thuong=250,
    )
    kho.nhap([thu(cac_so, "ssi")])
    assert bo_ba(kho.doc("thu"))[2:] == [("2026-12-25", 1240, "ssi", trang_thai)]


DANG_CHAY = {f"2026-12-{n}": 70 + n / 10 for n in (14, 15, 16, 17, 18)}


def dung_tu(ngay, gia_tri=71.8):
    return {f"2026-12-{n}": gia_tri for n in range(ngay, 26) if n not in (19, 20)}


@pytest.mark.parametrize(
    "cac_so, nhan",
    [
        (DANG_CHAY | dung_tu(21), False),  # cả tuần 21 tới 25 vẫn là giá của thứ Sáu 18
        (DANG_CHAY | dung_tu(21, 72), False),
        (DANG_CHAY | dung_tu(23) | {"2026-12-21": 72, "2026-12-22": 72.5}, True),
        (DANG_CHAY | dung_tu(21) | {"2026-12-25": 71.9}, True),
        # Trước đó cũng hiếm khi đổi, như lãi suất tiền gửi, thì đứng yên là thường.
        (dict.fromkeys(DANG_CHAY, 71.8) | dung_tu(21), True),
        ({"2026-12-14": 71, "2026-12-15": 71.5} | dung_tu(16), True),
        (dung_tu(21), True),  # chưa có gì để biết giá này hay đổi
    ],
)
def test_gia_van_chay_ma_ca_tuan_dung_im_thi_tu_choi(kho, cac_so, nhan):
    kho_hai_nguon(kho, buoc_bat_thuong=20)
    kq = kho.nhap([thu(cac_so)])
    assert (len(kho.doc("thu")) == 1) is nhan
    if not nhan:
        [dong] = kq.dong("TỪ CHỐI")
        assert "5 ngày" in dong or "6 ngày" in dong
        assert "đứng yên" in dong and "da_dong_y_so" in dong


def test_cau_tra_loi_dung_im_ca_thi_xem_cac_ky_trong_kho(kho):
    cac_ky = ("2026-11-20", "2026-11-27", "2026-12-04", "2026-12-11")
    cu = [(k, 70 + i, k, "finhay", "nhan") for i, k in enumerate(cac_ky)]
    kho_hai_nguon(kho, *cu, buoc_bat_thuong=20)
    [dong] = kho.nhap([thu(dung_tu(21, 73))]).dong("TỪ CHỐI")
    assert "5 ngày từ 2026-12-21 tới 2026-12-25 đều ghi 73" in dong
    kho.ghi_app(da_dong_y_so=[{"ma": "thu", "ky": "2026-12-25", "gia_tri": 73}])
    assert kho.nhap([thu(dung_tu(21, 73))]).ma_thoat == 0 and len(kho.doc("thu")) == 5


NGAY_CU = [f"2026-12-{n}" for n in (14, 15, 16, 17, 18)]


def test_trang_cong_khai_ghi_so_cua_nam_khac_thi_doc_trang_sau(kho):
    tuan_us_10y(kho, "2026-12-20", {n: 4.5 + i / 100 for i, n in enumerate(NGAY_CU)})
    nam_ngoai = {n: 4.9 + i / 100 for i, n in enumerate([*NGAY_CU, "2026-12-23", "2026-12-24"])}
    kq = tuan_us_10y(kho, CHU_NHAT, nam_ngoai)
    [dong] = kq.dong("us_10y: đã lấy")
    assert "từ fed" in dong and "treasury ghi kỳ 2026-12-18 là 4,94 còn kho có 4,54" in dong
    assert so_dang_dung(kho, "us_10y") == ("2026-12-25", 4.5, "fed")
    assert not [d for d in kho.doc("us_10y") if d.gia_tri >= 4.9]


def test_ca_hai_trang_cong_khai_ghi_so_cua_nam_khac_thi_thieu(kho):
    tuan_us_10y(kho, "2026-12-20", dict.fromkeys(NGAY_CU, 5.5))
    nam_ngoai = dict.fromkeys([*NGAY_CU, "2026-12-24"], 4.9)
    kq = tuan_us_10y(kho, CHU_NHAT, nam_ngoai, nam_ngoai)
    assert "năm khác" in kq.lan_chay.thieu["us_10y"] and "da_dong_y_so" in kq.chu
    assert so_dang_dung(kho, "us_10y") == ("2026-12-18", 5.5, "treasury")
    dong_y = [{"ma": "us_10y", "ky": "2026-12-24", "gia_tri": 4.9}]
    kho.ghi_app(bat_buoc=["us_10y"], da_dong_y_so=dong_y)
    assert kho.chay("tai", "su-kien", "ket-luan").lan_chay.thieu == {}


# --- Số chờ của chính hôm nay ---


def ssi_hai_ngay(ky, cac_so):
    """SSI trả nhiều ngày; `cac_so` là {kỳ: số}."""
    cac_dong = [json.loads(ty_gia_ssi(k, g)["tra_ve"])["data"]["rates"][0]
                for k, g in cac_so.items()]  # fmt: skip
    return muc_nhap("usd_vnd", ky, cac_so[ky], cac_dong, "ssi")


def kho_cho_so_thu_hai(kho):
    """Chạy bù thứ Hai 28/12, Finhay vừa đưa số lạ của chính hôm đó."""
    kho.ghi_app(bat_buoc=["usd_vnd"])
    kho.ghi_so("usd_vnd", ("2026-12-18", 26000, "2026-12-20", "finhay", "nhan"))
    kho.ngay("2026-12-28")
    kho.lenh("tai")
    kho.nhap([ty_gia_finhay("2026-12-28", 27000)])
    assert "usd_vnd" in kho.trang_thai().thieu


def test_dang_cho_so_cua_hom_nay_thi_nguon_kia_phai_dua_so_hom_nay(kho):
    kho_cho_so_thu_hai(kho)
    cac_so = {"2026-12-25": 26100, "2026-12-28": 27010}
    [dong] = kho.nhap([ssi_hai_ngay("2026-12-25", cac_so)]).dong("TỪ CHỐI")
    assert "đang chờ" in dong and dong.endswith("hãy nhập kỳ 2026-12-28.")
    assert kho.nhap([ssi_hai_ngay("2026-12-28", cac_so)]).ma_thoat == 0
    assert kho.chay("su-kien", "ket-luan").ket_luan == LAN_DAU


def test_so_hom_nay_cua_nguon_kia_khac_so_dang_cho_thi_van_duoc_nhap(kho):
    kho_cho_so_thu_hai(kho)
    assert kho.nhap([ssi_hai_ngay("2026-12-28", {"2026-12-28": 26100})]).ma_thoat == 0
    assert so_dang_dung(kho, "usd_vnd") == ("2026-12-28", 26100, "ssi")


def test_dang_cho_so_hom_nay_thi_van_nhan_so_hom_nay_du_co_ca_thu_sau(kho):
    kho_cho_so_thu_hai(kho)
    [dong] = kho.lenh("can-nhap").dong("lấy từ ssi")
    assert "Cần nhập kỳ 2026-12-28 để đối chiếu số đang chờ;" in dong
    cac_so = {"2026-12-25": 26050, "2026-12-28": 26100}
    assert kho.nhap([ssi_hai_ngay("2026-12-28", cac_so)]).ma_thoat == 0
    assert so_dang_dung(kho, "usd_vnd") == ("2026-12-28", 26100, "ssi")


def test_so_cho_hom_nay_la_cua_chinh_nguon_nay_thi_khong_bao_nhap_lai_no(kho):
    kho_cho_so_thu_hai(kho)
    cu = ty_gia_finhay("2026-12-25", 26100)
    hai_ngay = [json.loads(m["tra_ve"]) for m in (cu, ty_gia_finhay("2026-12-28", 27000))]
    [dong] = kho.nhap([cu | {"tra_ve": json.dumps(hai_ngay)}]).dong("Mục 1")
    assert "đã có kỳ 2026-12-28 nên không ghi lùi" in dong


@pytest.mark.parametrize("so_hom_nay", [None, 1.0], ids=["khong_co", "vo_ly"])
def test_nguon_kia_khong_co_so_hom_nay_dung_duoc_thi_van_nhan_ky_truoc(kho, so_hom_nay):
    kho_cho_so_thu_hai(kho)
    cac_so = {"2026-12-25": 26100} | ({"2026-12-28": so_hom_nay} if so_hom_nay else {})
    assert kho.nhap([ssi_hai_ngay("2026-12-25", cac_so)]).ma_thoat == 0
    assert so_dang_dung(kho, "usd_vnd") == ("2026-12-25", 26100, "ssi")


# --- Lý do từ chối theo tới kết luận ---


def test_khai_chua_du_thi_ket_luan_noi_ro_chu_khong_noi_la_chua_nhan_so_nao(kho):
    kho.ghi_app(bat_buoc=["brent"])
    kho.lenh("tai")
    hai_so = brent_nhieu_ngay("2026-12-25", 77.5, [("2026-12-25", 77.5), ("2026-12-25", 88.25)])
    for _ in range(2):
        kho.nhap([hai_so])
    kq = kho.chay("su-kien", "ket-luan")
    ly_do = kq.lan_chay.thieu["brent"]
    assert ly_do.startswith("chưa nhận số nào qua kết nối finhay; ")
    assert ly_do.count("có 2 số khác nhau cho kỳ 2026-12-25") == 1 and "cần thêm loc" in ly_do
    assert "88" not in kq.chu
    assert "có 2 số khác nhau" in kq.dong("Thiếu, brent")[0]


def test_so_vo_ly_khong_xoa_ly_do_cua_nguon_kia(kho):
    kho.mang.trang.pop(NSO)
    kho.lenh("tai")
    kho.nhap([cpi_finhay("2026-11", 314)])
    ly_do = kho.trang_thai().thieu["vn_cpi_yoy"]
    assert "503" in ly_do and "số vô lý" in ly_do and "314" in ly_do


@pytest.mark.parametrize(
    "ssi, noi_ve",
    [
        (ty_gia_ssi("2026-12-25", 28000), "số bất thường"),
        (ty_gia_ssi("2026-12-10", 26000), "ssi mới có kỳ 2026-12-10"),
    ],
    ids=["dang_cho", "qua_cu"],
)
def test_ly_do_tu_choi_cua_nguon_nay_con_nguyen_khi_nguon_kia_tra_loi(kho, ssi, noi_ve):
    """Nếu mất thì chủ app cứ chờ nguồn thứ hai, trong khi chính cách khai của nó mới sai."""
    kho.ghi_so("usd_vnd", ("2026-12-09", 26000, "2026-12-13", "finhay", "nhan"))
    kho.lenh("tai")
    kho.nhap([ty_gia_finhay("2026-12-25", 27000) | {"gia_tri": 5.0}])
    kho.nhap([brent("2026-12-25", 77.5) | {"gia_tri": 6.0}])
    kho.nhap([ssi])
    ly_do = kho.trang_thai().thieu["usd_vnd"]
    assert "brent" not in ly_do
    assert noi_ve in ly_do and "không thấy số 5 của kỳ 2026-12-25" in ly_do
    # Finhay trả lời đúng rồi thì lần gõ nhầm không còn là lý do.
    kho.nhap([ty_gia_finhay("2026-12-11", 26000)])
    assert "không thấy số 5" not in kho.trang_thai().thieu["usd_vnd"]


def test_bi_tu_choi_ma_chuoi_da_lay_duoc_thi_khong_thanh_thieu(kho):
    kho.lenh("tai")
    kho.nhap([brent("2026-12-24", 77.5)])
    assert kho.nhap([brent("2026-12-24", 77.5) | {"gia_tri": 1.0}]).ma_thoat == 1
    assert "brent" in kho.trang_thai().lay_duoc and "brent" not in kho.trang_thai().thieu


def cpi_khai_thieu_loc():
    """Câu trả lời của Finhay có hai số cho cùng tháng 11."""
    noi_dung = json.loads(cpi_finhay("2026-11", 3.1)["tra_ve"])
    noi_dung["series"].append({"period": "2026-11", "value": 8.25})
    return cpi_finhay("2026-11", 3.1) | {"tra_ve": json.dumps(noi_dung)}


def test_nguon_cong_khai_chi_co_so_cu_thi_ly_do_tu_choi_van_toi_ket_luan(kho):
    """Trang mở được nên chuỗi tính là đã lấy, nhưng số quá cũ thì kết luận vẫn báo thiếu."""
    kho.mang.trang |= trang_cpi(thang=9)
    kho.lenh("tai")
    assert "vn_cpi_yoy" in kho.trang_thai().lay_duoc
    kho.nhap([cpi_khai_thieu_loc()])
    noi_ro = "có 2 số khác nhau cho kỳ 2026-11"
    assert noi_ro in kho.lenh("can-nhap").dong("vn_cpi_yoy: ")[0]
    kq = kho.chay("su-kien", "ket-luan")
    ly_do = kq.lan_chay.thieu["vn_cpi_yoy"]
    assert ly_do.startswith("số quá cũ, đang có kỳ 2026-09, ")
    assert ly_do.count(noi_ro) == 1 and "cần thêm loc" in ly_do and "8,25" not in ly_do
    assert noi_ro in kq.dong("Thiếu, vn_cpi_yoy")[0]
    # Nhập đúng rồi thì hết thiếu, không còn nhắc lần bị từ chối.
    kho.nhap([cpi_finhay("2026-11", 3.1)])
    assert "vn_cpi_yoy" not in kho.chay("su-kien", "ket-luan").lan_chay.thieu


def test_nguon_kia_ghi_so_cu_thi_ly_do_tu_choi_van_toi_ket_luan(kho):
    """Nguồn được lưu lịch sử thì kỳ cũ cũng được ghi, và chuỗi tính là đã lấy."""
    quyen = {"finhay": "chua_ro", "ssi": "luu"}
    [ty_gia] = [m for m in CAC_MO_TA if m["ma"] == "usd_vnd"]
    kho.ghi_mo_ta(ty_gia | {"quyen": quyen})
    kho.ghi_app(bat_buoc=["usd_vnd"])
    kho.lenh("tai")
    kho.nhap([ty_gia_finhay("2026-12-25", 26000) | {"gia_tri": 5.0}])
    kho.nhap([ty_gia_ssi("2026-12-10", 26000)])
    assert "usd_vnd" in kho.trang_thai().lay_duoc
    ly_do = kho.chay("su-kien", "ket-luan").lan_chay.thieu["usd_vnd"]
    assert "đang có kỳ 2026-12-10" in ly_do and "không thấy số 5 của kỳ 2026-12-25" in ly_do


def test_mot_ly_do_thi_ket_luan_chi_noi_mot_lan(kho):
    """Tệp số liệu hỏng sau bước tai: vừa là lý do từ chối, vừa là lý do chuỗi còn thiếu."""
    kho.lenh("tai")
    (kho.goc / "dulieu/vn_cpi_yoy.csv").write_text("hỏng", "utf-8")
    assert kho.nhap([cpi_finhay("2026-11", 3.1)]).ma_thoat == 1
    kq = kho.chay("su-kien", "ket-luan")
    assert kq.lan_chay.thieu["vn_cpi_yoy"].count("vn_cpi_yoy.csv") == 1


def test_ly_do_tu_choi_khong_luu_chu_co_the_chep_tu_cong_cu(kho):
    dau = "NGUYEN-VAN-9f3a"
    kho.lenh("tai")
    dung = brent("2026-12-24", 77.5)
    for sai in (dung | {"ky": dau}, dung | {dau: 1}, dung | {"tra_ve": dau}):
        assert kho.nhap([sai]).ma_thoat == 1
    kq = kho.chay("su-kien", "ket-luan")
    assert "JSON" in kq.dong("brent")[0] and dau not in kq.chu
    assert not [t for t in kho.cac_tep() if t.is_file() and dau in t.read_text("utf-8")]


def test_thieu_lan_chay_thi_danh_sach_buoc_co_ca_viec_doc_trang_chinh_sach(kho):
    kq = kho.lenh("kiem-lan-chay")
    assert kq.ma_thoat == 1 and kq.chu.count("su-kien") == 1
    vi_tri = [kq.chu.index(b) for b in ("tai", "nhap", DOC_TIN_ROI_SU_KIEN, "cham", "ket-luan")]
    assert vi_tri == sorted(vi_tri)


# --- Đầu ra đã đóng từ đầu ---


@pytest.mark.parametrize(
    "rieng_tu, hong, ma_thoat", [(True, False, 0), (True, True, 1), (False, False, 2)]
)
def test_dau_ra_da_dong_tu_dau_thi_van_lam_het_viec(
    kho, tmp_path, monkeypatch, rieng_tu, hong, ma_thoat
):
    """Như `python -m macrostudy su-kien >&-`."""
    ban_sao_chuong_trinh(kho, tmp_path, monkeypatch, rieng_tu)
    if hong:
        kho.ghi_su_kien(ten="")
    chay = [sys.executable, "-m", "macrostudy", "su-kien"]
    kq = subprocess.run(
        ["sh", "-c", 'exec "$@" >&-', "sh", *chay], cwd=kho.goc, stderr=subprocess.PIPE
    )
    assert (kq.returncode, kq.stderr) == (ma_thoat, b"")
    if rieng_tu:
        dang_chay = json.loads((kho.goc / "tam/dang-chay.json").read_text("utf-8"))
        assert dang_chay["buoc"] == ["su-kien"]
    else:
        assert kho.tep_moi() == []


# --- Trang quét: danh sách phải lùi đủ xa, tệp để lại phải đọc được ---

FED = "quet:fed_fomc"


def tin(*cac_ngay):
    cac_muc = "".join(f"<item><pubDate>Mon, {n} 14:00:00 GMT</pubDate></item>" for n in cac_ngay)
    return f"<rss>{cac_muc}</rss>"


def tuan_quet(kho, ngay, *cac_ngay):
    """Một Chủ nhật, danh sách có tin của các ngày này; không ngày nào là trang không mở được."""
    kho.ngay(ngay)
    kho.mang.trang.pop(TIN_FED, None)
    if cac_ngay:
        kho.mang.trang[TIN_FED] = tin(*cac_ngay)
    kq = kho.chay("tai", "su-kien", "ket-luan")
    assert kq.lan_chay.hoan_tat
    return kq.lan_chay.thieu.get(FED, "")


def chi_lui_toi(ngay, can):
    return (
        f"trang chỉ lùi tới ngày {ngay}, cần lùi tới {can}; hãy mở các trang sau của danh sách,"
        " xem văn bản trong khoảng đó"
    )


def test_lan_chay_dau_tien_phai_lui_hai_tuan(kho):
    chua_du = chi_lui_toi("2026-12-14", "2026-12-13")
    assert tuan_quet(kho, "2026-12-27", "26 Dec 2026", "14 Dec 2026") == chua_du
    assert (kho.goc / "tam/quet/fed_fomc.txt").read_text("utf-8") == kho.mang.trang[TIN_FED]
    # Chạy lại trong ngày thì vẫn cần lùi như vậy, vì lần sáng nay không tính là lần trước.
    assert tuan_quet(kho, "2026-12-27", "26 Dec 2026", "14 Dec 2026") == chua_du
    assert tuan_quet(kho, "2026-12-27", "26 Dec 2026", "13 Dec 2026") == ""


def test_trang_chua_lui_du_thi_noi_ngay_o_buoc_tai_ma_khong_phai_loi(kho):
    kho.mang.trang[TIN_FED] = tin("26 Dec 2026")
    kq = kho.lenh("tai")
    assert kq.ma_thoat == 0
    [dong] = kq.dong(FED)
    assert "tam/quet/fed_fomc.txt" in dong and "trang chỉ lùi tới ngày 2026-12-26" in dong
    assert FED in kho.trang_thai().thieu and FED not in kho.trang_thai().lay_duoc


def test_lan_sau_phai_lui_qua_lan_truoc_bay_ngay(kho):
    assert tuan_quet(kho, "2026-12-20", "01 Dec 2026") == ""
    assert tuan_quet(kho, "2026-12-27", "14 Dec 2026") == chi_lui_toi("2026-12-14", "2026-12-13")
    # Khoảng hở đã được báo một lần, nên tuần sau tính lại từ lần vừa rồi.
    assert tuan_quet(kho, "2027-01-03", "20 Dec 2026") == ""
    # Bỏ hai Chủ nhật thì phải lùi xa hơn.
    assert tuan_quet(kho, "2027-01-24", "28 Dec 2026") == chi_lui_toi("2026-12-28", "2026-12-27")


def test_trang_khong_mo_duoc_thi_lan_sau_lui_toi_lan_da_mo(kho):
    assert tuan_quet(kho, "2026-12-06", "01 Nov 2026") == ""
    assert "503" in tuan_quet(kho, "2026-12-13")
    assert "503" in tuan_quet(kho, "2026-12-20")
    assert tuan_quet(kho, "2026-12-27", "30 Nov 2026") == chi_lui_toi("2026-11-30", "2026-11-29")


def test_trang_chua_bao_gio_mo_duoc_thi_lui_hai_tuan_truoc_lan_dau_phai_mo(kho):
    for ngay in ("2026-12-06", "2026-12-13", "2026-12-20"):
        assert "503" in tuan_quet(kho, ngay)
    assert tuan_quet(kho, "2026-12-27", "23 Nov 2026") == chi_lui_toi("2026-11-23", "2026-11-22")
    assert tuan_quet(kho, "2026-12-27", "22 Nov 2026") == ""


def test_trang_them_giua_chung_ma_chua_mo_duoc_thi_tinh_tu_lan_dau_phai_mo(kho):
    trang = kho.app["trang_quet"]["fed_fomc"]
    kho.ghi_app(trang_quet={"trang_cu": trang})
    kho.da_chay("2026-12-06")
    kho.ghi_app(trang_quet={"trang_cu": trang, "fed_fomc": trang})
    for ngay in ("2026-12-13", "2026-12-20"):
        assert "503" in tuan_quet(kho, ngay)
    assert tuan_quet(kho, "2026-12-27", "30 Nov 2026") == chi_lui_toi("2026-11-30", "2026-11-29")


def test_trang_moi_them_thi_lui_toi_lan_chay_truoc(kho):
    kho.ghi_app(trang_quet={"trang_cu": kho.app["trang_quet"]["fed_fomc"]})
    # Có hai lần hoàn tất thì tính từ lần gần nhất.
    kho.da_chay("2026-11-22")
    kho.da_chay("2026-12-06")
    kho.ghi_app(trang_quet={"fed_fomc": kho.app["trang_quet"]["trang_cu"]})
    assert tuan_quet(kho, "2026-12-27", "30 Nov 2026") == chi_lui_toi("2026-11-30", "2026-11-29")
    assert tuan_quet(kho, "2026-12-27", "29 Nov 2026") == ""


@pytest.mark.parametrize(
    "noi_dung",
    [
        "<rss><item><pubDate>2026-12-20</pubDate></item></rss>",
        tin("99 Dec 2026"),
        tin("04 Jan 2027"),
    ],
    ids=["khuon_khac", "ngay_khong_co_that", "chi_co_ngay_xa_sau_hom_nay"],
)
def test_khong_doc_duoc_ngay_nao_thi_bao_trang_doi_khuon(kho, noi_dung):
    kho.mang.trang[TIN_FED] = noi_dung
    assert kho.lenh("tai").ma_thoat == 0
    ly_do = kho.trang_thai().thieu[FED]
    assert "không đọc được ngày nào" in ly_do and "đã đổi khuôn" in ly_do
    assert (kho.goc / "tam/quet/fed_fomc.txt").read_text("utf-8") == noi_dung


def test_nhat_ky_ghi_rieng_cac_trang_da_mo(kho):
    """Lần sau lùi tới đâu là theo trường này, không theo câu chữ của lời báo thiếu."""

    def da_mo(ngay, *cac_ngay):
        tuan_quet(kho, ngay, *cac_ngay)
        return phien.doc_lan_chay(kho.goc / f"lanchay/{ngay}.json").trang_da_mo

    assert da_mo("2026-12-06", "01 Nov 2026") == [FED]
    assert da_mo("2026-12-13", "10 Dec 2026") == [FED]  # chưa lùi đủ
    assert da_mo("2026-12-20", "99 Dec 2026") == []  # trang đổi khuôn
    assert da_mo("2026-12-27") == []  # không mở được
    assert tuan_quet(kho, "2027-01-03", "07 Dec 2026") == chi_lui_toi("2026-12-07", "2026-12-06")


def test_ngay_go_nham_o_xa_khong_lam_hong_viec_kiem(kho):
    assert tuan_quet(kho, "2026-12-27", "20 Dec 2062", "13 Dec 2026") == ""
    # Văn bản được đăng trước ngày ghi trên đó vài hôm thì ngày đó vẫn là ngày thật.
    ly_do = tuan_quet(kho, "2026-12-27", "20 Dec 2062", "03 Jan 2027")
    assert ly_do == chi_lui_toi("2027-01-03", "2026-12-13")


def test_nhat_ky_cu_hong_thi_dung_truoc_khi_tai_va_ghi(kho):
    kho.da_chay("2026-12-20")
    (kho.goc / "lanchay/2026-12-20.json").write_text("hỏng", "utf-8")
    kho.ngay(CHU_NHAT)
    kho.mang.goi.clear()
    kq = kho.lenh("tai")
    assert kq.ma_thoat == 1 and "2026-12-20.json" in kq.chu
    assert kho.mang.goi == [] and kq.so_dong_them == 0 and kho.trang_thai().buoc == []


def test_trang_html_de_lai_dang_chu(kho):
    trang = {
        "ten": "Danh sách thử",
        "url": "https://vidu.gov.vn/ds?loai=2",
        "dau_hieu": "docid=",
        "mau_ngay": r'issue-v2">\s*(\d\d/\d\d/\d{4})',
        "dang_ngay": "%d/%m/%Y",
    }
    kho.ghi_app(trang_quet={"vb": trang})
    kho.mang.trang[trang["url"]] = (
        "\n\n<!DOCTYPE html>\n<html><script>var a = 1;</script><table><tr><td>\n"
        '<a href="/?docid=1&amp;loai=2"><span>1/2026/NĐ-CP</span>\n'
        '<span class="issue-v2">\n01/12/2026</span></a></td><td>Về việc thử</td></tr></table></html>'
    )
    kho.lenh("tai")
    assert "quet:vb" in kho.trang_thai().lay_duoc
    assert (kho.goc / "tam/quet/vb.txt").read_text("utf-8") == (
        "1/2026/NĐ-CP 01/12/2026 [https://vidu.gov.vn/?docid=1&loai=2]\nVề việc thử\n"
    )


# --- Lối ra khi dữ liệu cũ bị sửa ---

US_10Y = "dulieu/us_10y.csv"


@pytest.fixture
def kho_da_commit(kho):
    kho.ghi_so("us_10y", ("2026-12-18", 4.5, "2026-12-20", "treasury", "nhan"))
    kho.commit()
    return kho


def sua_so(kho, cu, moi):
    tep = kho.goc / US_10Y
    tep.write_text(tep.read_text("utf-8").replace(cu, moi), "utf-8")


def dong_y_sua(kho, chu):
    """Làm như chủ app: chép nguyên các dòng trong lời báo vào app.yaml."""
    cac_dong = re.findall(r'^ +- "\w+"$', chu, re.MULTILINE)
    tep = kho.goc / "cauhinh/app.yaml"
    truoc = tep.read_text("utf-8")
    assert cac_dong and "da_dong_y_sua: []\n" in truoc
    moi = "\n".join(["da_dong_y_sua:", *cac_dong, ""])
    tep.write_text(truoc.replace("da_dong_y_sua: []\n", moi), "utf-8")
    return re.findall(r'"(\w+)"', "\n".join(cac_dong))


def test_sua_chua_commit_thi_lam_theo_loi_bao_la_qua(kho_da_commit):
    kho = kho_da_commit
    truoc = (kho.goc / US_10Y).read_bytes()
    sua_so(kho, "4.5", "4.4")
    kho.git("add", "-A")
    kq = kho.lenh("an-toan")
    assert kq.ma_thoat == 1 and "da_dong_y_sua" not in kq.chu
    [lenh] = re.findall(r"git checkout HEAD -- \S+", kq.chu)
    kho.git(*lenh.split()[1:])
    assert (kho.goc / US_10Y).read_bytes() == truoc
    assert kho.lenh("an-toan").ma_thoat == 0


def test_sua_da_commit_thi_chu_app_chep_dong_in_san_la_qua(kho_da_commit):
    kho = kho_da_commit
    sua_so(kho, "4.5", "4.4")
    mot = kho.commit()
    sua_so(kho, "4.4", "4.3")
    hai = kho.commit()
    kq = kho.lenh("an-toan")
    assert kq.ma_thoat == 1 and "git checkout" not in kq.chu and "unshallow" not in kq.chu
    assert "chủ app" in kq.chu and "cauhinh/app.yaml" in kq.chu
    assert "không amend, rebase hay squash" in kq.chu
    assert sorted(dong_y_sua(kho, kq.chu)) == sorted([mot, hai])
    assert kho.lenh("an-toan").ma_thoat == 0


def test_mot_commit_sua_hai_tep_chi_in_mot_dong_de_chep(kho_da_commit):
    kho = kho_da_commit
    kho.ghi_so("us_2y", ("2026-12-18", 4.5, "2026-12-20", "treasury", "nhan"))
    kho.commit()
    for ten in ("us_10y", "us_2y"):
        (kho.goc / f"dulieu/{ten}.csv").write_text("")
    ma = kho.commit()
    kq = kho.lenh("an-toan")
    assert len(kq.dong(f"commit {ma} ")) == 2
    assert dong_y_sua(kho, kq.chu) == [ma]


def test_lan_sua_nam_o_commit_gop_thi_chep_dong_in_san_la_qua(kho_da_commit):
    kho = kho_da_commit
    kho.git("checkout", "-q", "-b", "phu")
    sua_so(kho, "4.5", "4.4")
    mot = kho.commit()
    kho.git("checkout", "-q", "main")
    (kho.goc / "CLAUDE.md").write_text("x")
    kho.commit()
    kho.git("merge", "-q", "--no-ff", "--no-commit", "phu")
    sua_so(kho, "4.4", "4.3")
    gop = kho.commit()
    kq = kho.lenh("an-toan")
    assert sorted(dong_y_sua(kho, kq.chu)) == sorted([mot, gop])
    assert kho.lenh("an-toan").ma_thoat == 0


def test_vua_sua_da_commit_vua_sua_chua_commit_thi_noi_ca_hai_loi_ra(kho_da_commit):
    kho = kho_da_commit
    sua_so(kho, "4.5", "4.4")
    ma = kho.commit()
    sua_so(kho, "4.4", "4.3")
    kq = kho.lenh("an-toan")
    assert f"git checkout HEAD -- {US_10Y}" in kq.chu
    assert dong_y_sua(kho, kq.chu) == [ma]
    assert kho.lenh("an-toan").ma_thoat == 1
    kho.git("checkout", "HEAD", "--", US_10Y)
    assert kho.lenh("an-toan").ma_thoat == 0


def test_ban_sao_nong_thi_noi_chi_kiem_duoc_commit_gan_day(kho_da_commit, tmp_path):
    kho = kho_da_commit
    assert "còn nguyên" in kho.lenh("an-toan").chu
    kho.commit()
    goc, kho.goc = kho.goc, tmp_path / "nong"
    subprocess.run(["git", "clone", "-q", "--depth", "1", goc.as_uri(), kho.goc], check=True)
    kq = kho.lenh("an-toan")
    assert kq.ma_thoat == 0 and "riêng tư" in kq.chu
    assert "các commit gần đây" in kq.chu and "git fetch --unshallow" in kq.chu
    assert "còn nguyên" not in kq.chu
    kho.git("fetch", "-q", "--unshallow")
    kq = kho.lenh("an-toan")
    assert "còn nguyên" in kq.chu and "unshallow" not in kq.chu
