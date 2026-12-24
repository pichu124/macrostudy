import json
import unicodedata

import pytest
import requests

from macrostudy.tai import ThieuNguon, lay


@pytest.fixture
def da_cho(monkeypatch):
    """Các quãng chờ đã xin, theo thứ tự; không chờ thật."""
    quang = []
    monkeypatch.setattr("time.sleep", quang.append)
    return quang


def test_ma_200_nhung_la_trang_loi(gia_lap):
    for _ in range(3):
        gia_lap.tra(200, "<title>Error</title> This page can't be displayed.")
    with pytest.raises(ThieuNguon, match="trang lỗi"):
        lay("https://data.sbv.gov.vn/", dau_hieu="Tỷ giá", cho=0, phien=gia_lap)

def test_ngat_lan_dau_thi_thu_lai(gia_lap):
    gia_lap.tra_loi(requests.ConnectionError()); gia_lap.tra(200, "Chỉ số giá tiêu dùng")
    assert "giá tiêu dùng" in lay("https://www.nso.gov.vn/x", dau_hieu="Chỉ số giá", cho=0, phien=gia_lap)
    assert gia_lap.so_lan == 2

def test_bi_tu_choi_403_thi_khong_thu_lai(gia_lap):
    gia_lap.tra(403, "Access Denied")
    with pytest.raises(ThieuNguon, match="403"):
        lay("https://x", dau_hieu="a", cho=0, phien=gia_lap)
    assert gia_lap.so_lan == 1

def test_tu_gioi_thieu_dung(gia_lap):
    gia_lap.tra(200, "ok"); lay("https://x", dau_hieu="ok", phien=gia_lap)
    assert gia_lap.tieu_de["User-Agent"] == "macrostudy/1.0"


def test_trang_loi_ma_200_du_so_lan_thi_bao_thieu_va_khong_lo_noi_dung(gia_lap):
    for _ in range(3):
        gia_lap.tra(200, "This page can't be displayed.")
    with pytest.raises(ThieuNguon) as loi:
        lay("https://data.sbv.gov.vn/ty-gia", dau_hieu="Tỷ giá", cho=0, phien=gia_lap)
    assert gia_lap.so_lan == 3
    assert loi.value.nguon == "data.sbv.gov.vn"
    assert "trang lỗi" in loi.value.ly_do and "dài 29 ký tự" in loi.value.ly_do
    assert "displayed" not in str(loi.value)
    assert str(loi.value) == f"data.sbv.gov.vn: {loi.value.ly_do}"


def test_trang_loi_ma_200_lan_sau_dung_thi_nhan(gia_lap, da_cho):
    gia_lap.tra(200, ""); gia_lap.tra(200, "ok")
    assert lay("https://x", dau_hieu="ok", phien=gia_lap) == "ok"
    assert gia_lap.so_lan == 2 and da_cho == [2.0]


@pytest.mark.parametrize("ma", [400, 401, 403, 404, 410])
def test_ma_4xx_thi_bao_thieu_ngay(gia_lap, ma):
    gia_lap.tra(ma, "có dấu hiệu")
    with pytest.raises(ThieuNguon, match=str(ma)) as loi:
        lay("https://x", dau_hieu="dấu hiệu", cho=0, phien=gia_lap)
    assert gia_lap.so_lan == 1
    assert loi.value.ma_http == ma


def test_ma_http_la_cua_lan_thu_cuoi(gia_lap):
    gia_lap.tra(503, ""); gia_lap.tra_loi(requests.ReadTimeout())
    with pytest.raises(ThieuNguon) as loi:
        lay("https://x", dau_hieu="ok", thu=2, cho=0, phien=gia_lap)
    assert loi.value.ma_http is None
    gia_lap.tra(503, "")
    with pytest.raises(ThieuNguon) as loi:
        lay("https://x", dau_hieu="ok", thu=1, cho=0, phien=gia_lap)
    assert loi.value.ma_http == 503
    assert ThieuNguon("x", "y").ma_http is None


@pytest.mark.parametrize("ma", [429, 500, 502, 503])
def test_qua_tai_hoac_may_chu_hong_thi_thu_lai(gia_lap, ma):
    gia_lap.tra(ma, "có dấu hiệu"); gia_lap.tra(200, "có dấu hiệu, lần hai")
    assert lay("https://x", dau_hieu="dấu hiệu", cho=0, phien=gia_lap) == "có dấu hiệu, lần hai"
    assert gia_lap.so_lan == 2


@pytest.mark.parametrize(
    "loi",
    [
        requests.ConnectionError(),
        requests.ConnectTimeout(),
        requests.ReadTimeout(),
        requests.exceptions.ChunkedEncodingError(),
    ],
)
def test_loi_ket_noi_thi_thu_lai(gia_lap, loi):
    gia_lap.tra_loi(loi); gia_lap.tra(200, "ok")
    assert lay("https://x", dau_hieu="ok", cho=0, phien=gia_lap) == "ok"
    assert gia_lap.so_lan == 2


def test_het_so_lan_thu_thi_neu_ly_do_lan_cuoi(gia_lap, da_cho):
    gia_lap.tra(503, ""); gia_lap.tra_loi(requests.ReadTimeout()); gia_lap.tra(502, "")
    with pytest.raises(ThieuNguon) as loi:
        lay("https://x/y", dau_hieu="ok", phien=gia_lap)
    assert gia_lap.so_lan == 3
    assert "502" in loi.value.ly_do and "503" not in loi.value.ly_do
    assert da_cho == [2.0, 2.0]


def test_het_so_lan_thu_vi_mat_mang_thi_giu_loi_goc(gia_lap):
    goc = requests.ConnectionError("chi tiết kỹ thuật")
    gia_lap.tra(503, ""); gia_lap.tra_loi(goc)
    with pytest.raises(ThieuNguon, match="không kết nối được") as loi:
        lay("https://x", dau_hieu="ok", thu=2, cho=0, phien=gia_lap)
    assert loi.value.__cause__ is goc
    assert "503" not in loi.value.ly_do


def test_duoc_ngay_thi_khong_cho(gia_lap, da_cho):
    gia_lap.tra(200, "ok")
    lay("https://x", dau_hieu="ok", phien=gia_lap)
    assert da_cho == []


def test_loi_requests_khac_thi_bao_thieu_ngay(gia_lap):
    gia_lap.tra_loi(requests.TooManyRedirects())
    with pytest.raises(ThieuNguon, match="TooManyRedirects"):
        lay("https://x", dau_hieu="ok", cho=0, phien=gia_lap)
    assert gia_lap.so_lan == 1


@pytest.mark.parametrize("url", ["khong-phai-dia-chi", "https://[hong"])
def test_dia_chi_sai_cung_la_thieu_nguon(url):
    with pytest.raises(ThieuNguon) as loi:
        lay(url, dau_hieu="ok", cho=0)
    assert loi.value.nguon == url


@pytest.mark.parametrize("dich", ["https://[hong", "http://\u0660.vn/"])
def test_dia_chi_chuyen_huong_hong_thi_bao_thieu(gia_lap, dich):
    gia_lap.may_chu.cho_san.append((302, b"", {"Location": dich}))
    with pytest.raises(ThieuNguon, match="không tải được") as loi:
        lay("https://x", dau_hieu="ok", cho=0, phien=gia_lap)
    assert (loi.value.nguon, gia_lap.so_lan) == ("x", 1)


@pytest.mark.parametrize("bang_ma", ["idna", "undefined", "utf\x008"])
def test_bang_ma_la_thi_bao_thieu(gia_lap, bang_ma):
    gia_lap.tra(200, "ok", loai=f"text/html; charset={bang_ma}")
    with pytest.raises(ThieuNguon, match="không giải mã được"):
        lay("https://x", dau_hieu="ok", cho=0, phien=gia_lap)


def test_bang_ma_la_khong_che_mat_ma_loi(gia_lap):
    gia_lap.tra(503, "", loai="text/html; charset=idna"); gia_lap.tra(403, "", loai="text/html; charset=idna")
    with pytest.raises(ThieuNguon, match="403"):
        lay("https://x", dau_hieu="ok", cho=0, phien=gia_lap)
    assert gia_lap.so_lan == 2


def test_khong_khai_charset_thi_doc_utf8(gia_lap):
    for loai in ("text/html", "application/octet-stream", None):
        gia_lap.tra(200, "Tỷ giá trung tâm", loai=loai)
        assert lay("https://x", dau_hieu="Tỷ giá", phien=gia_lap) == "Tỷ giá trung tâm"


def test_co_khai_charset_thi_theo_do(gia_lap):
    gia_lap.tra(200, "café".encode("latin-1"), loai="text/html; Charset=ISO-8859-1")
    assert lay("https://x", dau_hieu="café", phien=gia_lap) == "café"


def test_dau_go_roi_van_nhan_ra_dau_hieu(gia_lap):
    gia_lap.tra(200, unicodedata.normalize("NFD", "Chỉ số giá tiêu dùng"))
    assert lay("https://x", dau_hieu="giá tiêu dùng", phien=gia_lap)


def test_luon_co_thoi_han(gia_lap):
    gia_lap.tra(200, "ok"); gia_lap.tra(200, "ok")
    lay("https://x", dau_hieu="ok", phien=gia_lap)
    lay("https://x", dau_hieu="ok", json_gui={}, phien=gia_lap)
    assert all(thoi_han and thoi_han > 0 for thoi_han in gia_lap.thoi_han)


def test_khong_co_json_thi_get(gia_lap):
    gia_lap.tra(200, "ok")
    lay("https://x", dau_hieu="ok", phien=gia_lap)
    [yeu_cau] = gia_lap.yeu_cau
    assert (yeu_cau.method, yeu_cau.body) == ("GET", None)


@pytest.mark.parametrize("json_gui", [{"seriesid": ["A"]}, {}])
def test_co_json_thi_post(gia_lap, json_gui):
    gia_lap.tra(200, "ok")
    lay("https://x", dau_hieu="ok", json_gui=json_gui, phien=gia_lap)
    [sau] = gia_lap.yeu_cau
    assert (sau.method, json.loads(sau.body)) == ("POST", json_gui)
    assert sau.headers["Content-Type"] == "application/json"
    assert sau.headers["User-Agent"] == "macrostudy/1.0"
