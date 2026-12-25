import io
import json
import unicodedata
import zipfile
from datetime import date, timedelta
from functools import partial
from pathlib import Path

import pytest
import requests

from macrostudy import tai
from macrostudy.chuoi import Diem
from macrostudy.nguon import NGUON, bls, fed, nso, treasury, worldbank
from macrostudy.tai import ThieuNguon


def mau(ten):
    return (Path(__file__).parent / "mau" / ten).read_text(encoding="utf-8")


MAU_TREASURY = mau("treasury.csv")
MAU_H15 = mau("fed_h15.xml")  # số giả
MAU_H10 = mau("fed_h10.xml")  # số giả
MAU_NSO = mau("nso_cpi.html")
MAU_NSO_TRANG_CHU = mau("nso_trang_chu.html")
MAU_NSO_KHONG_THAY = mau("nso_khong_tim_thay.html")
MAU_BLS = mau("bls.json")  # số giả
MAU_WB = mau("worldbank.json")  # số giả

NGAY = "2026-12-24"
HOM_NAY = date(2026, 12, 24)
TIEU_DE_TREASURY = MAU_TREASURY.splitlines()[0]


@pytest.fixture
def lay(gia_lap):
    """`tai.lay` thật, chỉ đường mạng là giả."""
    return partial(tai.lay, phien=gia_lap, cho=0)


def cap(diem):
    return [(d.ky, d.gia_tri) for d in diem]


def test_treasury():   # dòng thật: 12/23/2026 ... 2 Yr 4.86, 10 Yr 5.03
    d = treasury.phan_tich(MAU_TREASURY, "us_10y", "2026-12-24")
    assert (d[0].ky, d[0].gia_tri) == ("2026-12-23", 5.03)

def test_nso_cpi():    # câu thật của tháng 11/2026
    d = nso.phan_tich(MAU_NSO, "vn_cpi_yoy", "2026-12-24")
    assert (d[0].ky, d[0].gia_tri) == ("2026-11", 3.14)
    assert nso.phan_tich(MAU_NSO, "vn_cpi_mom", "2026-12-24")[0].gia_tri == -1.41

def test_nso_doi_cach_viet_thi_bao_thieu():
    with pytest.raises(ThieuNguon, match="không đọc được"):
        nso.phan_tich("Chỉ số giá tiêu dùng tháng này ổn định.", "vn_cpi_yoy", "2026-12-24")

def test_bls_het_luot():
    with pytest.raises(ThieuNguon, match="hết lượt"):
        bls.phan_tich('{"status":"REQUEST_NOT_PROCESSED","message":["daily threshold"],"Results":{}}', "us_cpi_yoy", "2026-12-24")


# --- Chung cho mọi nguồn ---

DUNG = [
    (treasury, MAU_TREASURY, "us_2y", [("2026-12-23", 4.86), ("2026-12-22", 4.85), ("2026-12-21", 4.86)]),
    (treasury, MAU_TREASURY, "us_10y", [("2026-12-23", 5.03), ("2026-12-22", 5.02), ("2026-12-21", 5.02)]),
    (fed, MAU_H15, "us_2y", [("2026-12-22", 2.23), ("2026-12-21", 2.22), ("2026-12-18", 2.21)]),
    (fed, MAU_H15, "us_10y", [("2026-12-22", 3.33), ("2026-12-21", 3.32), ("2026-12-18", 3.31)]),
    (fed, MAU_H15, "us_ls_fed", [("2026-12-16", 1.36), ("2026-12-09", 1.12), ("2026-12-02", 1.11)]),
    (fed, MAU_H10, "usd_index", [("2026-12-18", 111.3333), ("2026-12-17", 111.2222), ("2026-12-16", 111.1111)]),
    (nso, MAU_NSO, "vn_cpi_yoy", [("2026-11", 3.14)]),
    (nso, MAU_NSO, "vn_cpi_mom", [("2026-11", -1.41)]),
    (bls, MAU_BLS, "us_cpi_yoy", [("2026-11", 10.0), ("2026-09", 9.1)]),
    (worldbank, MAU_WB, "vn_gdp_nam", [("2025", 1.25), ("2024", -2.5)]),
]


@pytest.mark.parametrize("nguon, noi_dung, ma, mong_doi", DUNG)
def test_moi_nhat_truoc_va_du_truong(nguon, noi_dung, ma, mong_doi):
    diem = nguon.phan_tich(noi_dung, ma, NGAY)
    ten = nguon.__name__.rpartition(".")[2]
    assert diem == [Diem(ky, so, NGAY, ten, "nhan") for ky, so in mong_doi]


@pytest.mark.parametrize("nguon", NGUON.values(), ids=NGUON)
@pytest.mark.parametrize(
    "noi_dung",
    ["", "<html>Error</html>", "{}", "[]", "null", "\0", MAU_NSO_KHONG_THAY, "x" * 200_000],
    ids=["rong", "html", "object", "danh_sach", "null", "nul", "khong_tim_thay", "mot_dong_dai"],
)
def test_noi_dung_la_thi_bao_thieu(nguon, noi_dung):
    for ma, url in nguon.URL.items():
        with pytest.raises(ThieuNguon, match="không đọc được") as loi:
            nguon.phan_tich(noi_dung, ma, NGAY)
        assert loi.value.nguon == tai.ten_may_chu(url)


@pytest.mark.parametrize("nguon, noi_dung, ma, _", DUNG)
def test_co_ky_sau_ngay_lay_thi_bao_thieu(nguon, noi_dung, ma, _):
    with pytest.raises(ThieuNguon, match="không đọc được.*sau ngày lấy"):
        nguon.phan_tich(noi_dung, ma, "2020-01-01")


HAI_DONG_MOT_KY = [
    (treasury, 'Date,"10 Yr"\n12/23/2026,1.10\n12/22/2026,1.30\n12/23/2026,{}\n', "us_10y", "2026-12-23", "1.10", "1.20"),
    (
        fed,
        '<kf:Series SERIES_NAME="JRXWTFB_N.B"><frb:Obs OBS_STATUS="A" OBS_VALUE="1.10" TIME_PERIOD="2026-12-18" />'
        '<frb:Obs OBS_STATUS="A" OBS_VALUE="{}" TIME_PERIOD="2026-12-18" /></kf:Series>',
        "usd_index", "2026-12-18", "1.10", "1.20",
    ),
    (
        bls,
        '{{"status":"REQUEST_SUCCEEDED","Results":{{"series":[{{"seriesID":"LNS14000000","data":['
        '{{"year":"2026","period":"M11","value":"4.6"}},{{"year":"2026","period":"M11","value":"{}"}}]}}]}}}}',
        "us_that_nghiep", "2026-11", "4.6", "4.7",
    ),
]


@pytest.mark.parametrize("nguon, khuon, ma, ky, cu, moi", HAI_DONG_MOT_KY)
def test_mot_ky_hai_so_khac_nhau_thi_bao_thieu(nguon, khuon, ma, ky, cu, moi):
    with pytest.raises(ThieuNguon, match=f"không đọc được: kỳ {ky} có hai số khác nhau"):
        nguon.phan_tich(khuon.format(moi), ma, NGAY)
    diem = nguon.phan_tich(khuon.format(cu), ma, NGAY)
    assert [d.ky for d in diem].count(ky) == 1


@pytest.mark.parametrize(
    "nguon, noi_dung, ma, ly_do",
    [
        (nso, "<title>Chỉ số sản xuất công nghiệp</title>", "vn_cpi_yoy", "tiêu đề không phải bài CPI"),
        (nso, "<h1>Bài không có tiêu đề trang</h1>", "vn_cpi_yoy", "tiêu đề không phải bài CPI"),
        (bls, '{"status":"REQUEST_FAILED","message":[]}', "us_cpi_yoy", "BLS không xử lý yêu cầu"),
        (worldbank, MAU_WB, "us_gdp_nam", "số của nước hoặc chỉ số khác"),
        (treasury, 'Date,"2 Yr","10 Yr"\n12/23/2026,9.99,1.20,1.10\n', "us_10y", "lệch số ô"),
    ],
)
def test_ly_do_cu_the_den_duoc_nguoi_doc(nguon, noi_dung, ma, ly_do):
    with pytest.raises(ThieuNguon, match=f"không đọc được: .*{ly_do}"):
        nguon.phan_tich(noi_dung, ma, NGAY)


def test_danh_sach_nguon():
    assert NGUON == {
        "treasury": treasury, "fed": fed, "nso": nso, "bls": bls, "worldbank": worldbank,
    }
    assert {ten: set(nguon.URL) for ten, nguon in NGUON.items()} == {
        "treasury": {"us_2y", "us_10y"},
        "fed": {"us_2y", "us_10y", "us_ls_fed", "usd_index"},
        "nso": {"vn_cpi_yoy", "vn_cpi_mom"},
        "bls": {"us_cpi_yoy", "us_cpi_loi_yoy", "us_that_nghiep", "us_viec_lam"},
        "worldbank": {"vn_gdp_nam", "us_gdp_nam", "tg_gdp_nam"},
    }


# --- treasury ---


def test_treasury_tim_cot_theo_ten():
    bang = 'Date,"10 Yr","1.5 Month","2 Yr"\n12/23/2026,1.10,1.50,1.20\n'
    assert cap(treasury.phan_tich(bang, "us_10y", NGAY)) == [("2026-12-23", 1.1)]
    assert cap(treasury.phan_tich(bang, "us_2y", NGAY)) == [("2026-12-23", 1.2)]


def test_treasury_o_trong_thi_bo_dong():
    bang = 'Date,"2 Yr","10 Yr"\n12/23/2026,1.20,\n12/22/2026,,1.10\n'
    assert cap(treasury.phan_tich(bang, "us_10y", NGAY)) == [("2026-12-22", 1.1)]


@pytest.mark.parametrize(
    "bang",
    [
        TIEU_DE_TREASURY,
        'Date,"2 Yr","10 Yr"\n12/23/2026,1.20,\n',
        'Date,"2 Yr","9 Yr"\n12/23/2026,1.20,1.10\n',
        'Date,"2 Yr","10 Yr"\n12/23/2026,1.20\n',
        'Date,"2 Yr","10 Yr"\n12/23/2026,1.20,n/a\n',
        'Date,"2 Yr","10 Yr"\n12/23/2026,1.20,nan\n',
        'Date,"2 Yr","10 Yr"\n23/12/2026,1.20,1.10\n',
    ],
    ids=["chi_tieu_de", "toan_o_trong", "mat_cot", "dong_cut", "khong_phai_so", "nan", "ngay_la"],
)
def test_treasury_khuon_la_thi_bao_thieu(bang):
    with pytest.raises(ThieuNguon, match="không đọc được"):
        treasury.phan_tich(bang, "us_10y", NGAY)


def dia_chi_treasury(nam):
    return (
        "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/"
        f"daily-treasury-rates.csv/{nam}/all?type=daily_treasury_yield_curve"
        f"&field_tdr_date_value={nam}&page&_format=csv"
    )


def test_treasury_lay_diem(gia_lap, lay):
    gia_lap.tra(200, MAU_TREASURY, loai="text/csv")
    assert treasury.lay_diem("us_10y", HOM_NAY, lay)[0] == Diem("2026-12-23", 5.03, NGAY, "treasury", "nhan")
    assert [y.url for y in gia_lap.yeu_cau] == [dia_chi_treasury(2026)]


@pytest.mark.parametrize("ma, than", [(200, TIEU_DE_TREASURY), (200, TIEU_DE_TREASURY + "\r\n"), (404, "")])
def test_treasury_dau_nam_lay_tep_nam_truoc(gia_lap, lay, ma, than):
    gia_lap.tra(ma, than); gia_lap.tra(200, MAU_TREASURY)
    d = treasury.lay_diem("us_10y", date(2027, 1, 3), lay)
    assert d[0] == Diem("2026-12-23", 5.03, "2027-01-03", "treasury", "nhan")
    assert [y.url for y in gia_lap.yeu_cau] == [dia_chi_treasury(2027), dia_chi_treasury(2026)]


@pytest.mark.parametrize(
    "tra, ly_do",
    [
        ([(403, "")], "403"),
        ([(429, "")] * 3, "429"),
        ([(503, "")] * 3, "503"),
        ([requests.ConnectionError()] * 3, "không kết nối được"),
        ([(200, "<html></html>")] * 3, "trang lỗi"),
        ([(200, "<html>10 Yr</html>")], "không đọc được"),
        ([(200, TIEU_DE_TREASURY + "\n04/01/2027,x\n")], "không đọc được"),
    ],
)
def test_treasury_dau_nam_tai_hong_thi_bao_thieu_khong_lay_so_nam_truoc(gia_lap, lay, tra, ly_do):
    for t in tra:
        gia_lap.tra(*t) if isinstance(t, tuple) else gia_lap.tra_loi(t)
    with pytest.raises(ThieuNguon, match=ly_do):
        treasury.lay_diem("us_10y", date(2027, 1, 3), lay)
    assert {y.url for y in gia_lap.yeu_cau} == {dia_chi_treasury(2027)}
    assert gia_lap.so_lan == len(tra)


def test_treasury_dau_nam_da_co_so_thi_dung_tep_nam_nay(gia_lap, lay):
    gia_lap.tra(200, 'Date,"10 Yr"\n01/04/2027,1.10\n')
    assert cap(treasury.lay_diem("us_10y", date(2027, 1, 5), lay)) == [("2027-01-04", 1.1)]


@pytest.mark.parametrize("hom_nay", [date(2027, 1, 6), date(2027, 7, 3)])
def test_treasury_qua_dau_nam_thi_khong_lay_so_nam_truoc(gia_lap, lay, hom_nay):
    gia_lap.tra(403, "")
    with pytest.raises(ThieuNguon, match="403"):
        treasury.lay_diem("us_10y", hom_nay, lay)
    assert gia_lap.so_lan == 1


@pytest.mark.parametrize("ma, than", [(404, ""), (200, TIEU_DE_TREASURY)])
def test_treasury_qua_dau_nam_ma_tep_con_trong_thi_bao_thieu(gia_lap, lay, ma, than):
    gia_lap.tra(ma, than)
    with pytest.raises(ThieuNguon):
        treasury.lay_diem("us_10y", date(2027, 1, 6), lay)
    assert gia_lap.so_lan == 1


# --- fed ---


def goi_nen(xml, ten="H10_data.xml"):
    """Tệp nén như của Fed: có cả tệp mô tả khuôn dạng đứng trước tệp số liệu."""
    tep = io.BytesIO()
    with zipfile.ZipFile(tep, "w", zipfile.ZIP_DEFLATED) as goi:
        goi.writestr("H10_H10.xsd", "<xs:schema />")
        goi.writestr(ten, xml)
        goi.writestr("H10_struct.xml", '<frb:Obs ghi_chu="tệp mô tả" />')
    return tep.getvalue()


def test_fed_lan_dau_tra_trang_rong_thi_thu_lai(gia_lap, lay):
    gia_lap.tra(200, ""); gia_lap.tra(200, goi_nen(MAU_H10))
    assert fed.lay_diem("usd_index", HOM_NAY, lay)[0].gia_tri == 111.3333


@pytest.mark.parametrize("trang_thai", ["ND", "NA", "NC"])
def test_fed_ngay_khong_co_so_thi_bo_dong(trang_thai):
    """Fed ghi -9999 cho ngày nghỉ; đó không phải là một con số."""
    bang = MAU_H10.replace('"A" OBS_VALUE="111.3333"', f'"{trang_thai}" OBS_VALUE="-9999"')
    assert fed.phan_tich(bang, "usd_index", NGAY)[0].ky == "2026-12-17"


def test_fed_chi_lay_muoi_ky_moi_nhat():
    """Tệp có số từ hàng chục năm trước; kho chỉ cần vài tuần gần đây."""
    ky = [(date(2026, 11, 30) + timedelta(days=n)).isoformat() for n in range(15)]
    dong = "".join(f'<frb:Obs OBS_STATUS="A" OBS_VALUE="1.5" TIME_PERIOD="{k}" />' for k in ky)
    bang = f'<kf:Series SERIES_NAME="JRXWTFB_N.B">{dong}</kf:Series>'
    assert [d.ky for d in fed.phan_tich(bang, "usd_index", NGAY)] == ky[:-11:-1]


@pytest.mark.parametrize(
    "cu, moi",
    [
        ("JRXWTFB_N.B", "KHAC"),
        ("</kf:Series>", ""),
        ("OBS_VALUE", "VALUE"),
        ("111.3333", "NC"),
        ("2026-12-18", "18/12/2026"),
    ],
)
def test_fed_khuon_la_thi_bao_thieu(cu, moi):
    with pytest.raises(ThieuNguon, match="không đọc được"):
        fed.phan_tich(MAU_H10.replace(cu, moi), "usd_index", NGAY)


@pytest.mark.parametrize(
    "ma, ban, bang, ky",
    [
        ("us_2y", "h15", MAU_H15, "2026-12-22"),
        ("us_10y", "h15", MAU_H15, "2026-12-22"),
        ("us_ls_fed", "h15", MAU_H15, "2026-12-16"),
        ("usd_index", "h10", MAU_H10, "2026-12-18"),
    ],
)
def test_fed_lay_diem(gia_lap, lay, ma, ban, bang, ky):
    """Địa chỉ mà Fed nói sẽ giữ sau khi bỏ datadownload/Output.aspx vào ngày 31/3/2027."""
    gia_lap.tra(200, goi_nen(bang), loai="application/x-zip-compressed")
    assert fed.lay_diem(ma, HOM_NAY, lay)[0].ky == ky
    assert [y.url for y in gia_lap.yeu_cau] == [
        f"https://www.federalreserve.gov/releases/{ban}/data/FRB_{ban}_xml.zip"
    ]


@pytest.mark.parametrize(
    "goi",
    [b"PK\x03\x04hong", goi_nen(MAU_H10)[:-40], goi_nen(MAU_H10, "khac.xml")],
    ids=["hong", "dut_giua_chung", "khong_co_tep_so_lieu"],
)
def test_fed_goi_nen_hong_thi_bao_thieu(gia_lap, lay, goi):
    gia_lap.tra(200, goi)
    with pytest.raises(ThieuNguon, match="không giải mã được"):
        fed.lay_diem("usd_index", HOM_NAY, lay)


# --- nso ---

CAU_VANG = "<p>Chỉ số giá vàng tháng Mười Một giảm 9,99% so với tháng trước; giảm 8,88% so với cùng kỳ năm trước.</p>"
CAU_BINH_QUAN = "Bình quân mười một tháng năm 2026, CPI tăng 7,77% so với cùng kỳ năm trước."


def bai_cpi(*doan, thang="tháng Mười Một và mười một tháng năm 2026"):
    return (
        f"<title>Chỉ số giá tiêu dùng, chỉ số giá vàng và chỉ số giá đô la Mỹ {thang} &#8211; NSO</title>"
        + "".join(doan)
    )


def test_nso_khong_lay_nham_gia_vang_du_dung_truoc():
    bai = bai_cpi(CAU_VANG, "<p>CPI tháng Mười Một tăng 0,10% so với tháng trước; tăng 3,20% so với cùng kỳ năm trước.</p>")
    assert nso.phan_tich(bai, "vn_cpi_mom", NGAY)[0].gia_tri == 0.1
    assert nso.phan_tich(bai, "vn_cpi_yoy", NGAY)[0].gia_tri == 3.2


@pytest.mark.parametrize(
    "cau",
    [
        "",
        CAU_BINH_QUAN,
        "CPI tháng Mười Một tăng 0,10% so với tháng trước. " + CAU_BINH_QUAN,
        "CPI tháng Mười Một tăng 0,10% so với tháng trước; lạm phát cơ bản tăng 5,55% so với cùng kỳ năm trước.",
        "CPI tháng Mười Một tăng 0,10% so với tháng trước, trong đó nhóm điện tăng 5,55% so với cùng kỳ năm trước.",
        "CPI tháng Mười Một tăng 0,10% so với tháng trước; tăng 2,00% so với tháng 12/2025.",
        "Lạm phát cơ bản tháng Mười Một tăng 5,55% so với cùng kỳ năm trước.",
        "Loại trừ giá lương thực, CPI tháng Mười Một tăng 5,55% so với cùng kỳ năm trước.",
        "CPI tháng Mười tăng 5,55% so với cùng kỳ năm trước.",
        "CPI tháng Mười Một năm 2025 tăng 5,55% so với cùng kỳ năm trước.",
        "CPI tháng Mười Một ổn định so với cùng kỳ năm trước.",
    ],
)
def test_nso_thieu_cau_cpi_thi_bao_thieu_khong_lay_so_khac(cau):
    with pytest.raises(ThieuNguon, match="không đọc được"):
        nso.phan_tich(bai_cpi(f"<p>{cau}</p>", CAU_VANG), "vn_cpi_yoy", NGAY)


@pytest.mark.parametrize(
    "thang, cau, mom, yoy",
    [  # câu thật của tháng 4 và tháng 5/2026
        (
            "tháng Tư và 4 tháng đầu năm 2026",
            "Chỉ số giá tiêu dùng (CPI) tháng Tư tăng 0,84% so với tháng trước chủ yếu do giá gas trong nước tăng "
            "theo giá nhiên liệu thế giới. CPI tháng Tư tăng 3,31% so với tháng 12/2025 và tăng 5,46% so với cùng kỳ năm trước.",
            ("2026-04", 0.84),
            ("2026-04", 5.46),
        ),
        (
            "tháng Năm và 5 tháng đầu năm 2026",
            "Chỉ số giá tiêu dùng (CPI) tháng Năm tăng 0,29% so với tháng trước do giá điện, nước sinh hoạt tăng. "
            "CPI tháng Năm tăng 3,61% so với tháng 12/2025 và tăng 5,60% so với cùng kỳ năm trước.",
            ("2026-05", 0.29),
            ("2026-05", 5.6),
        ),
    ],
)
def test_nso_ly_do_viet_lien_khong_co_dau_phay(thang, cau, mom, yoy):
    bai = bai_cpi(f"<p>{cau}</p>", thang=thang)
    assert cap(nso.phan_tich(bai, "vn_cpi_mom", NGAY)) == [mom]
    assert cap(nso.phan_tich(bai, "vn_cpi_yoy", NGAY)) == [yoy]


@pytest.mark.parametrize("noi", ["do", "chủ yếu do"])
def test_nso_so_trong_phan_ly_do_khong_phai_cpi(noi):
    cau = (
        "<p>CPI tháng Mười Một tăng {} {} giá điện tăng 5,55% so với tháng trước, "
        "giá gas tăng 6,66% so với cùng kỳ năm trước và tăng 7,77% so với tháng trước.</p>"
    )
    bai = bai_cpi(cau.format("0,29% so với tháng trước", noi))
    assert cap(nso.phan_tich(bai, "vn_cpi_mom", NGAY)) == [("2026-11", 0.29)]
    with pytest.raises(ThieuNguon, match="không đọc được"):
        nso.phan_tich(bai, "vn_cpi_yoy", NGAY)
    bai = bai_cpi(cau.format("3,14% so với cùng kỳ năm trước", noi))
    assert cap(nso.phan_tich(bai, "vn_cpi_yoy", NGAY)) == [("2026-11", 3.14)]
    with pytest.raises(ThieuNguon, match="không đọc được"):
        nso.phan_tich(bai, "vn_cpi_mom", NGAY)


@pytest.mark.parametrize(
    "ve_sau",
    [
        " trong khi lạm phát cơ bản tăng 4,19% so với cùng kỳ năm trước.",
        " trong khi lạm phát cơ bản, tăng 4,19% so với cùng kỳ năm trước.",
        " nhưng bình quân mười một tháng tăng 4,44% so với cùng kỳ năm trước.",
        " còn chỉ số giá vàng giảm 8,92% so với cùng kỳ năm trước.",
        " – bình quân mười một tháng tăng 4,44% so với cùng kỳ năm trước.",
        " (bình quân mười một tháng tăng 4,44% so với cùng kỳ năm trước, lạm phát cơ bản tăng 4,19%).",
        " và lạm phát cơ bản tăng 4,19% so với cùng kỳ năm trước.",
        "; tăng 3,33% so với cùng kỳ năm trước ở khu vực thành thị.",
    ],
)
def test_nso_ve_noi_lien_noi_ve_thu_khac_thi_khong_lay(ve_sau):
    bai = bai_cpi(f"<p>CPI tháng Mười Một giảm 1,41% so với tháng trước{ve_sau}</p>")
    with pytest.raises(ThieuNguon, match="không đọc được"):
        nso.phan_tich(bai, "vn_cpi_yoy", NGAY)


@pytest.mark.parametrize("goc", ["tháng 12/2025", "tháng 12 năm 2025", "tháng 12 năm trước"])
def test_nso_doc_tiep_sau_ve_so_voi_thang_12(goc):
    cau = f"CPI tháng Mười Một tăng 2,94% so với {goc} và tăng 3,14% so với cùng kỳ năm trước."
    assert nso.phan_tich(bai_cpi(f"<p>{cau}</p>"), "vn_cpi_yoy", NGAY)[0].gia_tri == 3.14


@pytest.mark.parametrize("goc", ["tháng Mười Hai năm 2025", "tháng Mười Hai năm trước", "cuối năm 2025", "cuối năm trước"])
def test_nso_doc_tiep_sau_ve_so_voi_cuoi_nam_truoc(goc):
    cau = f"CPI tháng Mười Một tăng 2,94% so với {goc} và tăng 3,14% so với cùng kỳ năm trước."
    assert cap(nso.phan_tich(bai_cpi(f"<p>{cau}</p>"), "vn_cpi_yoy", NGAY)) == [("2026-11", 3.14)]
    with pytest.raises(ThieuNguon, match="không đọc được"):
        nso.phan_tich(bai_cpi(f"<p>{cau}</p>"), "vn_cpi_mom", NGAY)


@pytest.mark.parametrize(
    "noi", ["chủ yếu là do", "chủ yếu ở", "chủ yếu là ở", "nguyên nhân do", "nguyên nhân chủ yếu là do", "vì", "chủ yếu vì"]
)
def test_nso_cac_cach_noi_ly_do(noi):
    cau = f"CPI tháng Mười Một tăng 0,29% so với tháng trước {noi} nhóm điện, tăng 5,55% so với cùng kỳ năm trước."
    assert cap(nso.phan_tich(bai_cpi(f"<p>{cau}</p>"), "vn_cpi_mom", NGAY)) == [("2026-11", 0.29)]
    with pytest.raises(ThieuNguon, match="không đọc được"):
        nso.phan_tich(bai_cpi(f"<p>{cau}</p>"), "vn_cpi_yoy", NGAY)


@pytest.mark.parametrize("ngat", ["<br>", "<br/>", "<BR />", "<br class='x'>\n", "<!-- ngắt -->"])
def test_nso_xuong_dong_giua_cau_khong_phai_het_cau(ngat):
    cau = f"<p>Nếu loại trừ lương thực, thực phẩm và năng lượng,{ngat}CPI tháng Mười Một tăng 5,55% so với cùng kỳ năm trước.</p>"
    with pytest.raises(ThieuNguon, match="không đọc được"):
        nso.phan_tich(bai_cpi(cau), "vn_cpi_yoy", NGAY)
    dung = f"<p>CPI tháng Mười Một{ngat} tăng 3,14%{ngat} so với cùng kỳ năm trước.{ngat} CPI bình quân tăng 4,44%.</p>"
    assert cap(nso.phan_tich(bai_cpi(cau, dung), "vn_cpi_yoy", NGAY)) == [("2026-11", 3.14)]


def test_nso_hai_so_khac_nhau_thi_bao_thieu():
    cau = "<p>CPI tháng Mười Một tăng {}% so với cùng kỳ năm trước.</p>"
    with pytest.raises(ThieuNguon, match="không đọc được"):
        nso.phan_tich(bai_cpi(cau.format("3,14"), cau.format("3,41")), "vn_cpi_yoy", NGAY)
    assert nso.phan_tich(bai_cpi(cau.format("3,14"), cau.format("3,14")), "vn_cpi_yoy", NGAY)


@pytest.mark.parametrize(
    "thang, ky",
    [
        ("tháng Một năm 2026", "2026-01"),
        ("tháng Ba, quý I năm 2026", "2026-03"),
        ("tháng Tư và bốn tháng năm 2026", "2026-04"),
        ("tháng Năm và năm tháng đầu năm 2026", "2026-05"),
        ("tháng Năm năm 2026", "2026-05"),
        ("tháng Bảy và bảy tháng năm 2026", "2026-07"),
        ("tháng Mười và mười tháng năm 2026", "2026-10"),
        ("tháng Mười Một và mười một tháng năm 2026", "2026-11"),
        ("tháng mười một và 11 tháng năm 2026", "2026-11"),
        ("tháng Mười Hai và năm 2025", "2025-12"),
        ("tháng 02 năm 2026", "2026-02"),
        ("tháng 2/2026", "2026-02"),
        ("tháng 10 và 10 tháng năm 2026", "2026-10"),
        ("tháng 12, quý IV và năm 2025", "2025-12"),
        ("tháng Sáu, quý II và 6 tháng đầu năm 2026", "2026-06"),
    ],
)
def test_nso_ky_lay_tu_tieu_de(thang, ky):
    chu = thang.split(" và ")[0].split(",")[0].split(" năm ")[0]
    bai = bai_cpi(f"<p>CPI {chu} tăng 1,25% so với cùng kỳ năm trước.</p>", thang=thang)
    assert cap(nso.phan_tich(bai, "vn_cpi_yoy", NGAY)) == [(ky, 1.25)]


@pytest.mark.parametrize(
    "thang",
    [
        "mười một tháng năm 2026",
        "11 tháng năm 2026 so với năm 2025",
        "tháng 13 năm 2026",
        "tháng Mười Một",
        "tháng Mười Một năm 2026 của Mỹ",
        "tháng Mười Một năm 2026 tỉnh Lâm Đồng",
        "tháng Mười Một năm 2026 - tỉnh Lâm Đồng",
        "tháng Mười Một và mười một tháng năm 2026 – Cục Thống kê tỉnh Lâm Đồng",
        "tháng Mười Một giảm nhẹ, mục tiêu năm 2027 khả thi",
        "tháng Mười Một giảm nhẹ, mục tiêu năm 2027",
        "tháng Mười Một ổn định sau 11 tháng năm 2026",
    ],
)
def test_nso_tieu_de_khong_ro_thang_thi_bao_thieu(thang):
    bai = bai_cpi("<p>CPI tháng Năm tăng 1,25% so với cùng kỳ năm trước.</p>", thang=thang)
    with pytest.raises(ThieuNguon, match="không đọc được"):
        nso.phan_tich(bai, "vn_cpi_yoy", NGAY)


def test_nso_doc_duoc_dau_go_roi_khoang_trang_la_va_the_html():
    bai = MAU_NSO.replace("tháng Mười Một giảm 1,41%", "tháng&nbsp;<b>Mười\n Một</b> giảm <span>1,41</span>%")
    assert nso.phan_tich(unicodedata.normalize("NFD", bai), "vn_cpi_mom", NGAY)[0].gia_tri == -1.41


def test_nso_cung_ky_ghi_bang_so_nam():
    cau = "<p>CPI tháng Mười Một tăng 3,20% so với cùng kỳ năm {}.</p>"
    assert nso.phan_tich(bai_cpi(cau.format(2025)), "vn_cpi_yoy", NGAY)[0].gia_tri == 3.2
    with pytest.raises(ThieuNguon, match="không đọc được"):
        nso.phan_tich(bai_cpi(cau.format(2024)), "vn_cpi_yoy", NGAY)


@pytest.mark.parametrize(
    "duoi", ["", ".", " – General Statistics Office of Vietnam", " &#8211; NSO", " - Cục Thống kê", " | Tổng cục Thống kê", " – Cơ quan Thống kê Quốc gia"]
)
def test_nso_tieu_de_co_ten_trang_o_cuoi(duoi):
    bai = f"<title>CPI tháng Mười Một năm 2026{duoi}</title><p>CPI tháng Mười Một tăng 1,25% so với cùng kỳ năm trước.</p>"
    assert cap(nso.phan_tich(bai, "vn_cpi_yoy", NGAY)) == [("2026-11", 1.25)]


BAI_THANG_11 = (
    "https://www.nso.gov.vn/tin-tuc-thong-ke/2026/12/chi-so-gia-tieu-dung-chi-so-gia-vang-"
    "va-chi-so-gia-do-la-my-thang-muoi-mot-va-muoi-mot-thang-nam-2026/"
)


def the_a(href, thang):
    return f'<li><a data-href="/khac" href="{href}">Chỉ số giá tiêu dùng, chỉ số giá vàng {thang}</a></li>'


def test_nso_tim_bai_tren_trang_chu_that():
    assert nso.tim_bai(MAU_NSO_TRANG_CHU) == BAI_THANG_11


def test_nso_tim_bai_moi_nhat_khong_phai_bai_dau_tien():
    trang = (
        the_a("/thang-9", "tháng Chín và chín tháng năm 2026")
        + the_a("/thang-12-nam-ngoai", "tháng Mười Hai và năm 2025")
        + the_a("/thang-11?a=1&amp;b=2", "tháng Mười Một và mười một tháng năm 2026")
        + the_a("/thang-10", "tháng Mười và mười tháng năm 2026")
    )
    assert nso.tim_bai(trang) == "https://www.nso.gov.vn/thang-11?a=1&b=2"


TIEU_DE_THANG_12 = "Chỉ số giá tiêu dùng, chỉ số giá vàng và chỉ số giá đô la Mỹ tháng Mười Hai và năm 2026"


@pytest.mark.parametrize(
    "href, chu",
    [
        (  # khung lớn đầu trang: tên bài khác, rồi đoạn trích có nhắc CPI
            "/bai-top/bao-cao",
            "Báo cáo tình hình kinh tế - xã hội tháng Mười Một và 11 tháng năm 2026 "
            "Chỉ số giá tiêu dùng tháng Mười Một giảm 1,41% so với tháng trước. (03/12/2026)",
        ),
        (
            "/bai-top/bao-cao",
            "Báo cáo tình hình kinh tế - xã hội tháng Mười Hai và năm 2026 "
            "Chỉ số giá tiêu dùng tháng Mười Hai tăng 0,10% so với tháng trước. (06/01/2027)",
        ),
        (
            "/bai-top/bao-cao",
            "Báo cáo tình hình kinh tế - xã hội Chỉ số giá tiêu dùng tháng Mười Hai và 12 tháng năm 2026 được kiểm soát.",
        ),
        ("/bai-top/bao-cao", "Tình hình kinh tế xã hội: chỉ số giá tiêu dùng tháng Mười Hai năm 2026 được kiểm soát"),
        ("/bai-top/bao-cao", "CPI tháng Mười Hai tăng 3,10% so với cùng kỳ năm 2025"),
        ("/bai-top/bao-cao", "CPI tháng Mười Hai tăng nhẹ (06/01/2027)"),
        ("/quoc-te/cpi-my", "Chỉ số giá tiêu dùng của Mỹ tháng Mười Hai năm 2026"),
        ("/quoc-te/cpi-my", "Chỉ số giá tiêu dùng Mỹ tháng Mười Hai năm 2026"),
        ("https://bao-nao-do.vn/cpi", "CPI tháng 12/2026 giảm mạnh"),
        ("https://www.nso.gov.vn.bao-nao-do.vn/cpi", TIEU_DE_THANG_12),
        ("/wp-content/uploads/2027/01/CPI-thang-12.docx", TIEU_DE_THANG_12),
        ("/wp-content/uploads/2027/01/CPI-thang-12.xlsx?ver=1", TIEU_DE_THANG_12),
    ],
)
def test_nso_tim_bai_bo_qua_duong_dan_khong_phai_bai_cpi(href, chu):
    trang = f'<a href="{href}">{chu}</a>'
    assert nso.tim_bai(trang + MAU_NSO_TRANG_CHU) == BAI_THANG_11
    with pytest.raises(ThieuNguon, match="bài CPI"):
        nso.tim_bai(trang)


@pytest.mark.parametrize(
    "chu",
    [
        TIEU_DE_THANG_12,
        "Chỉ số giá tiêu dùng (CPI), chỉ số giá vàng và chỉ số giá đô la Mỹ tháng Mười Hai và 12 tháng năm 2026",
        "CPI, chỉ số giá vàng và đô la Mỹ tháng 12 năm 2026",
        "Chỉ số giá tiêu dùng, giá vàng và đô la Mỹ tháng Mười Hai và năm 2026",
        "Chỉ số giá tiêu dùng, chỉ số giá vàng và chỉ số giá USD tháng Mười Hai và năm 2026",
        "Chỉ số giá tiêu dùng, chỉ số giá vàng và USD tháng Mười Hai và năm 2026",
        "Chỉ số giá tiêu dùng, chỉ số giá vàng và chỉ số giá đô-la Mỹ tháng Mười Hai và năm 2026",
        "Chỉ số giá tiêu dùng, chỉ số giá vàng và chỉ số giá đôla Mỹ tháng Mười Hai và năm 2026",
        "Chỉ số giá tiêu dùng, chỉ số giá vàng và chỉ số đô la Mỹ tháng Mười Hai, quý IV và năm 2026",
        "Chỉ số giá tiêu dùng, chỉ số giá vàng<br>và chỉ số giá đô la Mỹ tháng Mười Hai và năm 2026",
        "<h3>Chỉ số giá tiêu dùng, chỉ số giá vàng</h3>\n<p>và chỉ số giá đô la Mỹ tháng Mười Hai và năm 2026</p>",
        "</p><section><span>Mới</span><h3>CPI tháng 12/2026</h3><p>Ngày đăng: 06/01/2027</p></section>",
        "\n <h3>CPI tháng 12/2026</h3> CPI tháng 12 tăng 0,10% so với tháng trước. (06/01/2027)",
    ],
)
def test_nso_tim_bai_nhan_cac_cach_viet_tieu_de(chu):
    dia_chi = "https://nso.gov.vn/thang-12/?ver=1.2"
    trang = f'<a href="{dia_chi}">{chu}</a>'
    assert nso.tim_bai(MAU_NSO_TRANG_CHU + trang) == dia_chi


@pytest.mark.parametrize(
    "chu",
    [
        "Chỉ số giá tiêu dùng cả nước tháng Mười Hai và năm 2026",
        "Chỉ số giá tiêu dùng của Việt Nam tháng Mười Hai năm 2026",
        "Chỉ số giá tiêu dùng, chỉ số giá vàng, chỉ số giá đô la Mỹ và Lạm phát cơ bản tháng Mười Hai năm 2026",
        "Chỉ số giá tiêu dùng, chỉ số giá vàng và chỉ số giá đô la Mỹ tháng Mười Hai và cả năm 2026",
        "Chỉ số giá tiêu dùng, chỉ số giá vàng và chỉ số giá đô la Mỹ tháng 12, QIV và năm 2026",
        "Chỉ số giá tiêu dùng, chỉ số giá vàng và chỉ số giá đô la Mỹ tháng 12-2026",
        "Chỉ số giá tiêu dùng, chỉ số giá vàng và chỉ số giá đô la Mỹ tháng Mười Hai",
        "Chỉ số giá tiêu dùng tháng Mười Hai năm 2026 tăng 0,10%",
        "CPI tháng 12/2026: Giá thực phẩm tăng",
        "Thông cáo báo chí chỉ số giá tiêu dùng tháng Mười Hai năm 2026",
        "CHỈ SỐ GIÁ TIÊU DÙNG CẢ NƯỚC THÁNG MƯỜI HAI NĂM 2026",
        "Chỉ Số Giá Tiêu Dùng Cả Nước Tháng Mười Hai Và Cả Năm 2026",
        "Chỉ số giá tiêu dùng, Chỉ số giá Vàng và Chỉ số giá Đô la Mỹ tháng Mười Hai và cả năm 2026",
        "Chỉ số giá tiêu dùng, chỉ số giá vàng và chỉ số giá đồng Đôla Mỹ tháng Mười Hai và năm 2026",
        "Chỉ số giá tiêu dùng, chỉ số giá vàng và chỉ số giá đô la Hoa Kỳ (USD) tháng Mười Hai và năm 2026",
        "Chỉ số giá tiêu dùng cả nước tháng Một năm 2027",
        "<h3>Chỉ số giá tiêu dùng cả nước</h3><p>Tháng Mười Hai năm 2026</p>",
        "</p><h3>Chỉ số giá tiêu dùng cả nước tháng Mười Hai năm 2026</h3><p>Ngày đăng: 06/01/2027</p>",
    ],
)
def test_nso_tim_bai_co_bai_moi_hon_viet_kieu_la_thi_bao_thieu(chu):
    trang = f'<a href="/thang-12/">{chu}</a>'
    for ca_trang in (trang + MAU_NSO_TRANG_CHU, MAU_NSO_TRANG_CHU + trang):
        with pytest.raises(ThieuNguon, match="tiêu đề viết kiểu lạ") as loi:
            nso.tim_bai(ca_trang)
        assert loi.value.nguon == "www.nso.gov.vn"
    # Đã đọc được bài của chính kỳ đó thì đường dẫn kia không che mất gì.
    bai_moi = '<a href="/bai/">CPI tháng 1/2027</a>'
    assert nso.tim_bai(trang + bai_moi) == "https://www.nso.gov.vn/bai/"


@pytest.mark.parametrize(
    "chu",
    [
        "Chỉ số giá tiêu dùng tháng Mười Hai năm 2026 của Mỹ",
        "Chỉ số giá tiêu dùng tháng Mười Hai năm 2026 tỉnh Lâm Đồng",
        "Chỉ số giá tiêu dùng, chỉ số giá vàng và chỉ số giá đô la Mỹ tháng Mười Hai năm 2026 tỉnh Lâm Đồng",
        "Chỉ số giá tiêu dùng, chỉ số giá vàng và chỉ số giá đô la Mỹ Lâm Đồng tháng Mười Hai năm 2026",
        "Chỉ số giá tiêu dùng tháng 12/2026 - Cục Thống kê Hà Nội",
        "CPI TP. Hồ Chí Minh tháng 12/2026",
        "CPI Trung Quốc tháng 12/2026 giảm",
        "CPI Huế tháng 12/2026",
        "CPI TPHCM tháng 12/2026",
        "CPI Đà Nẵng tháng Mười Hai",
        "Chỉ số giá tiêu dùng, chỉ số giá vàng và chỉ số giá USD thành phố Đà Nẵng tháng 12 và năm 2026",
        "Nhật Bản: CPI tháng 12/2026 tăng",
        "Canada: CPI tháng 12/2026 tăng",
        "Mỹ công bố CPI tháng 12/2026",
        "Chỉ số giá tiêu dùng khu vực đồng euro tháng Mười Hai năm 2026",
        "Chỉ số giá tiêu dùng thế giới tháng Mười Hai năm 2026",
    ],
)
def test_nso_tim_bai_cpi_noi_khac_khong_can_tro(chu):
    trang = f'<a href="/noi-khac/">{chu}</a>'
    assert nso.tim_bai(trang + MAU_NSO_TRANG_CHU) == BAI_THANG_11
    with pytest.raises(ThieuNguon, match="không tìm thấy bài CPI"):
        nso.tim_bai(trang)


@pytest.mark.parametrize(
    "chu",
    [
        "Chỉ số giá tiêu dùng cả nước tháng Mười năm 2026",
        "Chỉ số giá tiêu dùng cả nước tháng Mười Một năm 2026",
        "Chỉ số giá tiêu dùng cả nước tháng Mười Hai năm 2025",
        "Chỉ số giá tiêu dùng cả nước tháng Mười Hai và cả năm 2025",
        "Chỉ số giá tiêu dùng cả nước tháng Mười",
        "CPI tháng Mười Một giảm nhẹ, mục tiêu năm 2027 khả thi",
        "CPI tháng Mười Một ổn định, mục tiêu năm 2027 khả thi",
        "Chỉ số giá tiêu dùng là gì?",
    ],
)
def test_nso_tim_bai_tieu_de_la_ma_khong_moi_hon_thi_khong_can_tro(chu):
    assert nso.tim_bai(f'<a href="/khac/">{chu}</a>' + MAU_NSO_TRANG_CHU) == BAI_THANG_11


def test_nso_tim_bai_dia_chi_hong_thi_bao_thieu():
    trang = f'<a href="https://[hong/">{TIEU_DE_THANG_12}</a>'
    with pytest.raises(ThieuNguon, match="địa chỉ bài CPI"):
        nso.tim_bai(trang + MAU_NSO_TRANG_CHU)
    assert nso.tim_bai('<a href="https://[hong/">Việc làm</a>' + MAU_NSO_TRANG_CHU) == BAI_THANG_11


def test_nso_bai_ve_cpi_nuoc_khac_thi_bao_thieu():
    bai = (
        "<title>Chỉ số giá tiêu dùng của Mỹ tháng Mười Một năm 2026</title>"
        "<p>CPI tháng Mười Một tăng 2,70% so với cùng kỳ năm trước.</p>"
    )
    with pytest.raises(ThieuNguon, match="không đọc được"):
        nso.phan_tich(bai, "vn_cpi_yoy", NGAY)


@pytest.mark.parametrize(
    "trang",
    [
        "",
        MAU_NSO_KHONG_THAY,
        '<a href="/cpi-vi/">CPI, chỉ số giá vàng và đô la Mỹ</a>',
        '<a href="/iip">Chỉ số sản xuất công nghiệp tháng Mười Một năm 2026</a>',
    ],
)
def test_nso_trang_chu_khong_co_bai_thi_bao_thieu(trang):
    with pytest.raises(ThieuNguon, match="bài CPI") as loi:
        nso.tim_bai(trang)
    assert loi.value.nguon == "www.nso.gov.vn"


def test_nso_lay_diem(gia_lap, lay):
    gia_lap.tra(200, MAU_NSO_TRANG_CHU); gia_lap.tra(200, MAU_NSO)
    assert nso.lay_diem("vn_cpi_yoy", HOM_NAY, lay) == [Diem("2026-11", 3.14, NGAY, "nso", "nhan")]
    assert [y.url for y in gia_lap.yeu_cau] == ["https://www.nso.gov.vn/", BAI_THANG_11]


def test_nso_bai_thanh_trang_khong_tim_thay_la_trang_loi(gia_lap, lay):
    gia_lap.tra(200, MAU_NSO_TRANG_CHU)
    for _ in range(3):
        gia_lap.tra(200, MAU_NSO_KHONG_THAY)
    with pytest.raises(ThieuNguon, match="trang lỗi"):
        nso.lay_diem("vn_cpi_yoy", HOM_NAY, lay)


# --- bls ---


def tra_bls(ma_chuoi, so, **khac):
    data = [
        {"year": ky[:4], "period": ky[5:], "value": gia_tri, "footnotes": [{}]}
        for ky, gia_tri in so.items()
    ]
    chuoi = [{"seriesID": ma_chuoi, "data": data}]
    return json.dumps(
        {"status": "REQUEST_SUCCEEDED", "message": [], "Results": {"series": chuoi}} | khac
    )


def test_bls_cpi_loi_doc_dung_chuoi():
    so = {"2026-M11": "103.0", "2025-M11": "100.0"}
    assert cap(bls.phan_tich(tra_bls("CUUR0000SA0L1E", so), "us_cpi_loi_yoy", NGAY)) == [("2026-11", 3.0)]
    with pytest.raises(ThieuNguon, match="không đọc được"):
        bls.phan_tich(tra_bls("CUUR0000SA0", so), "us_cpi_loi_yoy", NGAY)


@pytest.mark.parametrize("moi, tang", [("100.25", 0.3), ("100.24", 0.2), ("99.75", -0.3), ("102.94", 2.9)])
def test_bls_muc_tang_lam_tron_mot_chu_so(moi, tang):
    tra = tra_bls("CUUR0000SA0", {"2026-M11": moi, "2025-M11": "100"})
    assert cap(bls.phan_tich(tra, "us_cpi_yoy", NGAY)) == [("2026-11", tang)]


def test_bls_that_nghiep_giu_nguyen():
    tra = tra_bls("LNS14000000", {"2026-M11": "4.6", "2026-M10": "-", "2026-M09": "4.4"})
    assert cap(bls.phan_tich(tra, "us_that_nghiep", NGAY)) == [("2026-11", 4.6), ("2026-09", 4.4)]


def test_bls_viec_lam_la_chenh_lech_hai_thang_lien_nhau():
    so = {"2026-M02": "1100", "2026-M01": "1150", "2025-M13": "999", "2025-M12": "1120", "2025-M11": "1000"}
    diem = bls.phan_tich(tra_bls("CES0000000001", so), "us_viec_lam", NGAY)
    assert cap(diem) == [("2026-02", -50.0), ("2026-01", 30.0), ("2025-12", 120.0)]


def test_bls_viec_lam_thieu_thang_giua_thi_khong_noi_qua():
    so = {"2026-M11": "1300", "2026-M10": "1200", "2026-M09": "-", "2026-M08": "1100", "2026-M07": "1000"}
    diem = bls.phan_tich(tra_bls("CES0000000001", so), "us_viec_lam", NGAY)
    assert cap(diem) == [("2026-11", 100.0), ("2026-08", 100.0)]


@pytest.mark.parametrize(
    "tra",
    [
        tra_bls("CUUR0000SA0", {}),
        tra_bls("CUUR0000SA0", {"2026-M11": "101"}),
        tra_bls("CUUR0000SA0", {"2026-M11": "101", "2025-M11": "0"}),
        tra_bls("CUUR0000SA0", {"2026-M11": "abc", "2025-M11": "100"}),
        tra_bls("CUUR0000SA0", {"2026-M11": "NaN", "2025-M11": "100"}),
        tra_bls("CUUR0000SA0", {"2026-Q01": "101", "2025-Q01": "100"}),
        tra_bls("CUUR0000SA0", {"2026-M11": "101", "2025-M11": "100"}, status="REQUEST_FAILED"),
        tra_bls("CUUR0000SA0", {}, Results={}),
        tra_bls("CUUR0000SA0", {}, Results=None),
    ],
)
def test_bls_khuon_la_thi_bao_thieu(tra):
    with pytest.raises(ThieuNguon, match="không đọc được"):
        bls.phan_tich(tra, "us_cpi_yoy", NGAY)


@pytest.mark.parametrize(
    "ma, ma_chuoi",
    [
        ("us_cpi_yoy", "CUUR0000SA0"),
        ("us_cpi_loi_yoy", "CUUR0000SA0L1E"),
        ("us_that_nghiep", "LNS14000000"),
        ("us_viec_lam", "CES0000000001"),
    ],
)
def test_bls_lay_diem(gia_lap, lay, ma, ma_chuoi):
    so = {"2026-M12": "102", "2026-M11": "101", "2025-M12": "100"}
    gia_lap.tra(200, tra_bls(ma_chuoi, so), loai="application/json")
    assert bls.lay_diem(ma, date(2027, 1, 17), lay)[0].ky == "2026-12"
    [yeu_cau] = gia_lap.yeu_cau
    assert (yeu_cau.method, yeu_cau.url) == ("POST", "https://api.bls.gov/publicAPI/v2/timeseries/data/")
    gui = json.loads(yeu_cau.body)
    assert gui["seriesid"] == [ma_chuoi]
    assert int(gui["startyear"]) <= 2025 and int(gui["endyear"]) == 2027


def test_bls_het_luot_qua_lay_diem(gia_lap, lay):
    gia_lap.tra(200, json.dumps({
        "status": "REQUEST_NOT_PROCESSED",
        "responseTime": 0,
        "message": ["Request could not be serviced, as the daily threshold for total number of requests allocated to the user with registration key  has been reached."],
        "Results": {},
    }))
    with pytest.raises(ThieuNguon, match="hết lượt") as loi:
        bls.lay_diem("us_cpi_yoy", HOM_NAY, lay)
    assert loi.value.nguon == "api.bls.gov"


# --- worldbank ---


def test_worldbank_sai_nuoc_thi_bao_thieu():
    with pytest.raises(ThieuNguon, match="không đọc được"):
        worldbank.phan_tich(MAU_WB, "us_gdp_nam", NGAY)


@pytest.mark.parametrize(
    "tra",
    [
        '[{"message":[{"id":"120","key":"Invalid value","value":"x"}]}]',
        '[{"page":0,"pages":0,"total":0},null]',
        MAU_WB.replace("1.25", '"cao"'),
        MAU_WB.replace("1.25", "NaN"),
        MAU_WB.replace("1.25", "null").replace("-2.5", "null"),
        MAU_WB.replace('"2025"', '"2025Q1"'),
    ],
)
def test_worldbank_khuon_la_thi_bao_thieu(tra):
    with pytest.raises(ThieuNguon, match="không đọc được"):
        worldbank.phan_tich(tra, "vn_gdp_nam", NGAY)


@pytest.mark.parametrize("ma, nuoc", [("vn_gdp_nam", "VNM"), ("us_gdp_nam", "USA"), ("tg_gdp_nam", "WLD")])
def test_worldbank_lay_diem(gia_lap, lay, ma, nuoc):
    gia_lap.tra(200, MAU_WB.replace("VNM", nuoc), loai="application/json;charset=utf-8")
    assert worldbank.lay_diem(ma, HOM_NAY, lay)[0].ky == "2025"
    assert [y.url for y in gia_lap.yeu_cau] == [
        f"https://api.worldbank.org/v2/country/{nuoc}/indicator/NY.GDP.MKTP.KD.ZG?format=json&per_page=10"
    ]
