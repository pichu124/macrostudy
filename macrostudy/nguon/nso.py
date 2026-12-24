"""Cục Thống kê: CPI trong bài công bố hằng tháng."""

import html
import re
import unicodedata
from collections.abc import Iterator
from datetime import date
from pathlib import PurePosixPath
from urllib.parse import urljoin, urlsplit

from macrostudy import tai
from macrostudy.chuoi import Diem
from macrostudy.nguon._chung import lap_diem

_TRANG_CHU = "https://www.nso.gov.vn/"
_MAY_CHU = ("www.nso.gov.vn", "nso.gov.vn")
_DAU_HIEU = "Chỉ số giá tiêu dùng"
URL: dict[str, str] = {"vn_cpi_yoy": _TRANG_CHU, "vn_cpi_mom": _TRANG_CHU}

_TEN_THANG = (
    "một", "hai", "ba", "tư", "năm", "sáu", "bảy", "tám", "chín", "mười", "mười một", "mười hai",
)  # fmt: skip
# Đảo thứ tự để thử "Mười Một" trước "Mười". "mười một tháng năm 2026" không nói về tháng Năm.
_THANG = rf"tháng (?!năm \d)((?>{'|'.join(reversed(_TEN_THANG))}|1[0-2]|0?[1-9]))\b"
_CPI = r"(?:chỉ số giá tiêu dùng(?: \(CPI\))?|CPI)"
# Có % hay gạch chéo chen giữa tháng và năm thì đó là đoạn trích hoặc ngày đăng.
_TIEU_DE = re.compile(
    rf"{_CPI}(?:(?:,|,? và) (?:chỉ số giá )?(?:vàng|đô la Mỹ))* {_THANG}"
    r"[^%/]*?(?:\bnăm |/)(\d{4})\b",
    re.I,
)
_CHU_NGU = re.compile(rf"{_CPI} {_THANG}(?:(?: năm |/)(\d{{4}}))?", re.I)
_MENH_DE = re.compile(
    r"[,;]?(?: và)? (tăng|giảm) (\d+(?:,\d+)?)% so với "
    r"(tháng trước|cùng kỳ năm (?:trước|\d{4})|tháng \d\d?(?:/| năm )(?:trước|\d{4}))"
    r"(?=[,;.]| và | do | chủ yếu do |$)",
    re.I,
)


def phan_tich(noi_dung: str, ma: str, ngay_lay: str) -> list[Diem]:
    return lap_diem("nso", URL[ma], _doc(noi_dung, ma), ngay_lay)


def _doc(noi_dung: str, ma: str) -> Iterator[tuple[str, float]]:
    tieu_de = re.search(r"<title[^>]*>(.*?)</title>", noi_dung, re.S | re.I)
    ky = _ky_cua_bai(tieu_de[1])
    if ky is None:
        raise ValueError("tiêu đề không phải bài CPI của một tháng")
    nam, thang = ky
    so_voi = {
        "vn_cpi_mom": ("tháng trước",),
        "vn_cpi_yoy": ("cùng kỳ năm trước", f"cùng kỳ năm {nam - 1}"),
    }[ma]
    [gia_tri] = {
        so
        for cau in _cac_cau(noi_dung)
        for goc, so in _muc_tang_cpi(cau, nam, thang)
        if goc in so_voi
    }
    yield f"{nam}-{thang:02}", gia_tri


def _muc_tang_cpi(cau: str, nam: int, thang: int) -> Iterator[tuple[str, float]]:
    """Các cặp (so với gì, tăng bao nhiêu) khi câu mở đầu bằng CPI của đúng tháng đó.

    Chỉ đọc các vế liền nhau ngay sau chủ ngữ. Bài còn có vàng, đô la, lạm phát cơ bản
    và bình quân nhiều tháng, viết y hệt; gặp chữ lạ thì dừng chứ không tìm tiếp.
    """
    chu_ngu = _CHU_NGU.match(cau)
    if not chu_ngu or _so_thang(chu_ngu[1]) != thang or chu_ngu[2] not in (None, str(nam)):
        return
    cho = chu_ngu.end()
    while ve := _MENH_DE.match(cau, cho):
        so = float(ve[2].replace(",", "."))
        yield ve[3].lower(), -so if ve[1].lower() == "giảm" else so
        cho = ve.end()


def _ky_cua_bai(tieu_de: str) -> tuple[int, int] | None:
    """(năm, tháng) của bài CPI; None khi tiêu đề là của bài khác."""
    khop = _TIEU_DE.match(" ".join(_chu(tieu_de).split()))
    return (int(khop[2]), _so_thang(khop[1])) if khop else None


def _so_thang(chu: str) -> int:
    return int(chu) if chu.isdigit() else _TEN_THANG.index(chu.lower()) + 1


def _cac_cau(trang: str) -> list[str]:
    return [cau.strip() for cau in re.split(r"\n|(?<=\.) ", _chu(trang))]


def _chu(trang: str) -> str:
    """Phần chữ của trang, chuẩn NFC, mỗi khối một dòng."""
    trang = re.sub(r"<(script|style)\b.*?</\1>|<!--.*?-->", "\n", trang, flags=re.S | re.I)
    trang = re.sub(r"\s+", " ", trang)
    trang = re.sub(r"</?(?:a|b|em|font|i|span|strong|sub|sup|u)\b[^>]*>", "", trang, flags=re.I)
    trang = re.sub(r"<[^>]*>", "\n", trang)
    trang = unicodedata.normalize("NFC", html.unescape(trang))
    return re.sub(r"[^\S\n]+", " ", trang)


def tim_bai(trang_chu: str) -> str:
    """Địa chỉ bài CPI có kỳ mới nhất trong các đường dẫn của trang chủ."""
    bai = []
    for dia_chi, chu in re.findall(
        r"<a\b[^>]*?\shref=[\"']([^\"']+)[\"'][^>]*>(.*?)</a>", trang_chu, re.S | re.I
    ):
        if ky := _ky_cua_bai(chu):
            url = urljoin(_TRANG_CHU, html.unescape(dia_chi))
            # Bài viết không có đuôi tệp; .docx, .xlsx, .pdf là tệp đính kèm.
            if tai.ten_may_chu(url) in _MAY_CHU and not PurePosixPath(urlsplit(url).path).suffix:
                bai.append((ky, url))
    if not bai:
        raise tai.ThieuNguon(tai.ten_may_chu(_TRANG_CHU), "không tìm thấy bài CPI trên trang chủ")
    return max(bai, key=lambda b: b[0])[1]


def lay_diem(ma: str, hom_nay: date, lay=tai.lay) -> list[Diem]:
    bai = tim_bai(lay(URL[ma], dau_hieu=_DAU_HIEU))
    return phan_tich(lay(bai, dau_hieu=_DAU_HIEU), ma, hom_nay.isoformat())
