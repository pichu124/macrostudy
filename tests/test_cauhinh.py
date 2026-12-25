"""Kiểm thử 20 mô tả chuỗi số thật ở `cauhinh/chuoi`. Mọi con số trong tệp này là số giả."""

import json
from datetime import date, timedelta
from pathlib import Path

import pytest
from mau_tra_ve import (
    CHI_BAO,
    CHI_SO_SSI,
    LAI_SUAT_FINHAY,
    LAI_SUAT_SSI,
    LICH_SU_CHI_GIA_DONG_CUA,
    LICH_SU_CHI_SO,
    LICH_SU_GIA,
    LICH_SU_LOI_SUAT,
    NGOAI_TE_SSI,
)

from macrostudy.cauhinh import doc_cau_hinh
from macrostudy.chuoi import KHUON_HOM_NAY, Diem, doc_mo_ta
from macrostudy.kiemtra import hop_ly, ky_mong_doi, xet
from macrostudy.nguon import NGUON
from macrostudy.trave import cac_so

CAU_HINH = Path(__file__).resolve().parents[1] / "cauhinh"
CHUOI = doc_mo_ta(CAU_HINH / "chuoi")
BAT_BUOC = doc_cau_hinh(CAU_HINH / "app.yaml").bat_buoc
KET_NOI = {"finhay", "ssi", "dnse"}


def test_du_20_chuoi_va_du_moi_ma_bat_buoc():
    assert set(CHUOI) == {
        "vn_cpi_yoy", "vn_cpi_mom", "vn_loi_suat_10y", "vn_xuat_khau", "vn_ban_le_yoy",
        "vn_gdp_yoy", "vn_pmi", "vn_ls_tien_gui_12t", "usd_vnd", "vnindex", "brent", "vang",
        "us_cpi_yoy", "us_cpi_loi_yoy", "us_that_nghiep", "us_viec_lam", "us_ls_fed", "us_2y",
        "us_10y", "usd_index",
    }  # fmt: skip
    assert set(BAT_BUOC) <= set(CHUOI)


@pytest.mark.parametrize("ma", CHUOI)
def test_quyen_cua_tung_nguon(ma):
    """FRED cấm lưu; Finhay, SSI, DNSE chưa rõ quyền nên mỗi kỳ chỉ được giữ một số."""
    quyen = CHUOI[ma].quyen
    assert "fred" not in quyen
    assert quyen == {n: "chua_ro" if n in KET_NOI else "luu" for n in quyen}


@pytest.mark.parametrize("ma", CHUOI)
def test_nguon_nao_cung_co_cach_lay(ma):
    mo_ta = CHUOI[ma]
    cong_khai = {n for n in mo_ta.quyen if n in NGUON and ma in NGUON[n].URL}
    assert set(mo_ta.quyen) == cong_khai | set(mo_ta.lay_qua)
    assert not cong_khai & set(mo_ta.lay_qua)


@pytest.mark.parametrize("ma", CHUOI)
def test_tep_mang_ten_ma_va_noi_ro_nguong_la_phong_doan(ma):
    assert "phỏng đoán ban đầu" in (CAU_HINH / "chuoi" / f"{ma}.yaml").read_text("utf-8").lower()


def test_chuoi_bat_buoc_chi_co_mot_nguon():
    """Một cú nhảy thật của các chuỗi này phải nhờ chủ app thêm vào `da_dong_y_so`."""
    mot_nguon = {ma: list(CHUOI[ma].quyen) for ma in BAT_BUOC if len(CHUOI[ma].quyen) == 1}
    assert mot_nguon == {
        "vn_xuat_khau": ["finhay"],
        "vn_gdp_yoy": ["finhay"],
        "brent": ["finhay"],
        "us_ls_fed": ["fed"],
        "usd_index": ["fed"],
    }


# --- lay_qua: hỏi đúng thứ cần hỏi, rồi lấy đúng con số ---

NGAY_CHAY = date(2026, 12, 27)  # một Chủ nhật
HAI_TUAN = {"from": "2026-12-13", "to": "2026-12-27"}


def thay_chu(mau, **thay):
    """Bản sao của mẫu, đổi giá trị chữ của các trường này ở mọi chỗ nó xuất hiện."""
    if isinstance(mau, list):
        return [thay_chu(con, **thay) for con in mau]
    if isinstance(mau, dict):
        return {ten: thay.get(ten, {}).get(gia_tri, gia_tri) if isinstance(gia_tri, str)
                else thay_chu(gia_tri, **thay) for ten, gia_tri in mau.items()}  # fmt: skip
    return mau


def chi_bao(ma, *cac_ky):
    return CHI_BAO | {
        "indicator": ma,
        "series": [{"period": ky, "value": so} for ky, so in zip(cac_ky, (1.23, 1.11))],
    }


def hoi_chi_bao(ma):
    """Tháng mới nhất đứng đầu, đúng như công cụ thật."""
    return (
        "get_macro_indicator", {"indicator": ma, "limit": 6},
        chi_bao(ma, "2026-11", "2026-10"), {"2026-11": 1.23, "2026-10": 1.11},
    )  # fmt: skip


VIETCOMBANK = {"bank_name": {"Ngân hàng A": "Vietcombank"}}
HAI_PHIEN = {"2026-12-17": 76.2, "2026-12-18": 77.5}
# (mã, nguồn) -> (công cụ, tham số gửi đi, công cụ trả về, các số phải đọc được, đúng đơn vị).
HOI_VA_DAP = {
    ("vn_cpi_yoy", "finhay"): hoi_chi_bao("vn-cpi-yoy"),
    ("vn_cpi_mom", "finhay"): hoi_chi_bao("vn-cpi-mom"),
    ("vn_xuat_khau", "finhay"): hoi_chi_bao("vn-exports"),
    ("vn_ban_le_yoy", "finhay"): hoi_chi_bao("vn-retail-sales-yoy"),
    ("vn_pmi", "finhay"): hoi_chi_bao("vn-pmi-manufacturing"),
    ("us_cpi_yoy", "finhay"): hoi_chi_bao("us-cpi-yoy"),
    ("us_cpi_loi_yoy", "finhay"): hoi_chi_bao("us-core-cpi-yoy"),
    ("us_that_nghiep", "finhay"): hoi_chi_bao("us-unemployment"),
    ("us_viec_lam", "finhay"): hoi_chi_bao("us-nfp"),
    ("vn_gdp_yoy", "finhay"): (
        "get_macro_indicator", {"indicator": "vn-gdp-growth-yoy", "limit": 4},
        chi_bao("vn-gdp-growth-yoy", "2026-Q3", "2026-Q2"), {"2026-Q3": 1.23, "2026-Q2": 1.11},
    ),
    ("brent", "finhay"): (
        "get_commodity_history", {"symbol": "BZ"} | HAI_TUAN, LICH_SU_GIA, HAI_PHIEN,
    ),
    ("vang", "finhay"): (
        "get_commodity_history", {"symbol": "XAU"} | HAI_TUAN,
        LICH_SU_CHI_GIA_DONG_CUA | {"symbol": "XAU"}, HAI_PHIEN,
    ),
    ("usd_vnd", "finhay"): (
        "get_forex_history", {"symbol": "USDVND"} | HAI_TUAN,
        LICH_SU_CHI_GIA_DONG_CUA | {"symbol": "USDVND"}, HAI_PHIEN,
    ),
    ("usd_vnd", "ssi"): (
        "marketdata_list_foreign_currency_converter", {"bank": "VCB", "range": "1w"},
        NGOAI_TE_SSI, {"2026-12-24": 11055, "2026-12-23": 10955},
    ),
    ("vnindex", "finhay"): (
        "get_index_history", {"symbol": "VNINDEX"} | HAI_TUAN,
        LICH_SU_CHI_SO, {"2026-12-17": 1200, "2026-12-18": 1222.22},
    ),
    ("vnindex", "ssi"): (
        "marketdata_list_index_daily_data", {"indexCode": "VNINDEX", "range": "3m"},
        CHI_SO_SSI, {"2026-12-24": 1222.22, "2026-12-23": 1200},
    ),
    ("vn_loi_suat_10y", "finhay"): (
        "get_bond_history", {"symbol": "VN10Y"} | HAI_TUAN,
        LICH_SU_LOI_SUAT, {"2026-12-17": 7.65, "2026-12-18": 7.77},
    ),
    # Finhay ghi 0.099, SSI ghi 9.9; chuỗi tính bằng %.
    ("vn_ls_tien_gui_12t", "finhay"): (
        "get_bank_interest_rates", {},
        thay_chu(LAI_SUAT_FINHAY, **VIETCOMBANK), {"2026-12-24": 9.9},
    ),
    ("vn_ls_tien_gui_12t", "ssi"): (
        "marketdata_list_bank_interest_rate", {"bankName": "Vietcombank", "range": "1w"},
        thay_chu(LAI_SUAT_SSI, **VIETCOMBANK), {"2026-12-24": 9.9, "2026-12-17": 9.5},
    ),
}  # fmt: skip


def dien_ngay(gia_tri):
    def ngay(khop):
        return (NGAY_CHAY - timedelta(days=int(khop[1] or 0))).isoformat()

    return KHUON_HOM_NAY.sub(ngay, gia_tri) if isinstance(gia_tri, str) else gia_tri


def test_moi_lay_qua_deu_co_mau():
    assert {(ma, n) for ma, mo_ta in CHUOI.items() for n in mo_ta.lay_qua} == set(HOI_VA_DAP)


@pytest.mark.parametrize("ma, nguon", HOI_VA_DAP)
def test_lay_qua_hoi_dung_va_lay_dung_so(ma, nguon):
    cong_cu, tham_so, tra_ve, so_dung = HOI_VA_DAP[ma, nguon]
    cach = CHUOI[ma].lay_qua[nguon]
    assert cach["cong_cu"] == cong_cu
    assert {ten: dien_ngay(g) for ten, g in cach["tham_so"].items()} == tham_so
    so_cua = cac_so(json.loads(json.dumps(tra_ve)), cach, CHUOI[ma].tan_suat)
    he_so = cach.get("he_so", 1)
    assert {ky: [so * he_so for so in cac] for ky, cac in so_cua.items()} == {
        ky: [pytest.approx(so)] for ky, so in so_dung.items()
    }


@pytest.mark.parametrize(
    "ma, so",
    [
        ("vn_ls_tien_gui_12t", 0.099),  # phân số thay vì %
        ("vn_xuat_khau", 12345),  # triệu USD thay vì tỷ USD
        ("vn_xuat_khau", 432.1),  # cộng dồn từ đầu năm
        ("usd_vnd", 1.1),
        ("us_viec_lam", 55000),  # viết theo người, hoặc là tổng số việc làm
        ("us_that_nghiep", 0.055),
        ("vn_pmi", 5.5),
        ("us_10y", 55.5),
    ],
)
def test_so_sai_don_vi_bi_chan(ma, so):
    assert not hop_ly(CHUOI[ma], so)


# Kỳ trước, kỳ này đi một bước hay gặp, kỳ này nhảy vô lý. Toàn số bịa.
BUOC = {
    "vn_cpi_yoy": (3.3, 4.4, 9.9),
    "vn_cpi_mom": (0.1, 1.1, 3.3),
    "vn_loi_suat_10y": (3.3, 3.5, 4.4),
    "vn_xuat_khau": (44, 22, 88),  # tháng Tết tụt; cộng dồn hai tháng
    "vn_ban_le_yoy": (9, 14, 22),
    "vn_gdp_yoy": (7.7, 5.5, 1.1),
    "vn_pmi": (55, 50, 44),
    "vn_ls_tien_gui_12t": (5.5, 6.6, 8.8),
    "usd_vnd": (25000, 25500, 27500),
    "vnindex": (1500, 1400, 1111),
    "brent": (77, 88, 111),
    "vang": (4444, 4000, 3333),
    "us_cpi_yoy": (3.3, 4.4, 5.5),
    "us_cpi_loi_yoy": (3.3, 3.6, 4.4),
    "us_that_nghiep": (4.4, 4.6, 5.5),
    "us_viec_lam": (111, -222, 1111),
    "us_ls_fed": (4.4, 3.9, 2.2),
    "us_2y": (4.4, 4.9, 6.6),
    "us_10y": (4.4, 4.8, 5.5),
    "usd_index": (111, 114, 122),
}


@pytest.mark.parametrize("ma", CHUOI)
def test_buoc_thuong_gap_duoc_nhan_con_nhay_vo_ly_thi_cho(ma):
    truoc, thuong, vo_ly = (Diem("2026-10", so, "2026-12-27", "nso", "nhan") for so in BUOC[ma])
    assert xet(CHUOI[ma], thuong, truoc, None)[0] == "nhan"
    assert xet(CHUOI[ma], vo_ly, truoc, None)[0] == "cho_xac_nhan"


def test_khong_chuoi_nao_la_so_cong_don():
    """Khai nhầm là cộng dồn thì mọi lần số giảm trong năm đều bị giữ lại."""
    assert {ma for ma, mo_ta in CHUOI.items() if mo_ta.kieu == "cong_don"} == set()


# --- tre_cong_bo_ngay: chưa ra thì không đòi, ra rồi thì đòi ngay Chủ nhật đó ---


@pytest.mark.parametrize(
    "cac_ma, ky_truoc, ky, chu_nhat",
    [
        (cac_ma, ky_truoc, ky, chu_nhat)
        for cac_ma, lich in [
            # Cục Thống kê công bố ngày 3 hằng tháng.
            (("vn_cpi_yoy", "vn_cpi_mom", "vn_xuat_khau", "vn_ban_le_yoy", "vn_pmi"),
             ["2027-01-10", "2027-02-07", "2027-03-07"]),
            # Việc làm ra thứ Sáu đầu tháng, trừ khi thứ Sáu đó quá sớm.
            (("us_that_nghiep", "us_viec_lam"), ["2027-01-10", "2027-02-07", "2027-03-07"]),
            (("us_cpi_yoy", "us_cpi_loi_yoy"), ["2027-01-17", "2027-02-14", "2027-03-14"]),
        ]
        for ky_truoc, ky, chu_nhat in zip(
            ["2026-11", "2026-12", "2027-01"], ["2026-12", "2027-01", "2027-02"], lich
        )
    ]
    + [(("vn_gdp_yoy",), "2026-Q3", "2026-Q4", "2027-01-10")],
)  # fmt: skip
def test_chu_nhat_dau_tien_doi_so_cua_ky(cac_ma, ky_truoc, ky, chu_nhat):
    ngay = date.fromisoformat(chu_nhat)
    for ma in cac_ma:
        assert ky_mong_doi(CHUOI[ma], ngay - timedelta(days=7)) == ky_truoc, ma
        assert ky_mong_doi(CHUOI[ma], ngay) == ky, ma


@pytest.mark.parametrize(
    "cac_ma, chu_nhat, ky",
    [
        # Thứ Sáu nghỉ lễ thì số thứ Năm vẫn đủ mới; cả thứ Năm lẫn thứ Sáu nghỉ cũng vậy.
        (("usd_vnd", "vnindex", "brent", "vang", "us_2y", "us_10y", "vn_loi_suat_10y",
          "vn_ls_tien_gui_12t"), "2026-12-27", "2026-12-23"),
        # Số tuần của Fed mang ngày thứ Tư, ra thứ Năm; tuần Giáng sinh lùi sang thứ Hai. Nhận
        # số của 16/12, không nhận số của 9/12.
        (("us_ls_fed",), "2026-12-27", "2026-12-15"),
        # Bảng tỷ giá của Fed ra thứ Hai, có số tới thứ Sáu trước đó, hoặc thứ Năm nếu nghỉ lễ.
        (("usd_index",), "2027-01-03", "2026-12-23"),
        # Chạy bù sáng thứ Hai ở Việt Nam thì Fed chưa ra bảng của ngày đó.
        (("us_ls_fed",), "2026-12-28", "2026-12-16"),
        (("usd_index",), "2027-01-04", "2026-12-24"),
        (("usd_index",), "2027-01-11", "2026-12-31"),
        # Bảng thứ Hai 21/12 có số tới 18/12; chỉ còn số 11/12 của bảng trước thì là thiếu.
        (("usd_index",), "2026-12-27", "2026-12-16"),
    ],
)  # fmt: skip
def test_ky_cu_nhat_con_duoc_nhan(cac_ma, chu_nhat, ky):
    for ma in cac_ma:
        assert ky_mong_doi(CHUOI[ma], date.fromisoformat(chu_nhat)) == ky, ma
