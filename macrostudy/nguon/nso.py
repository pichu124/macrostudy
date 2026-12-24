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
from macrostudy.nguon._chung import KhongDocDuoc, lap_diem

_TRANG_CHU = "https://www.nso.gov.vn/"
_MAY_CHU = ("www.nso.gov.vn", "nso.gov.vn")
_DAU_HIEU = "Chỉ số giá tiêu dùng"
URL: dict[str, str] = {"vn_cpi_yoy": _TRANG_CHU, "vn_cpi_mom": _TRANG_CHU}

_TEN_THANG = (
    "một", "hai", "ba", "tư", "năm", "sáu", "bảy", "tám", "chín", "mười", "mười một", "mười hai",
)  # fmt: skip
# Đảo thứ tự để thử "Mười Một" trước "Mười". "mười một tháng năm 2026" không nói về tháng Năm.
_SO_THANG = rf"(?>{'|'.join(reversed(_TEN_THANG))}|1[0-2]|0?[1-9])\b"
_THANG = rf"tháng (?!năm \d)({_SO_THANG})"
_CPI = r"(?:chỉ số giá tiêu dùng(?: \(CPI\))?|CPI)"
_DO_LA = r"(?:(?:đô\W{0,3}la|USD)(?: Mỹ| Hoa Kỳ)?)"
# Giữa tháng và năm, và sau năm, chỉ nhận những dạng đã thấy: chữ lạ ở đó là câu tin, là CPI
# của nước hay tỉnh khác, hoặc năm của một việc khác.
_NAM = (
    rf"(?:/|(?:, quý (?:[IV]+|[1-4]))?(?: và(?: (?:{_SO_THANG}|bốn) tháng(?: đầu)?)?)? năm )"
    r"(\d{4})\b"
)
_TEN_TRANG = (
    r"(?:(?:General|National) Statistics Office(?: of Vietnam)?|NSO"
    r"|(?:Tổng )?cục Thống kê|Cơ quan Thống kê Quốc gia)"
)
_TIEU_DE = re.compile(
    rf"{_CPI}(?:(?:,|,? và) (?:chỉ số )?(?:giá )?(?:vàng|{_DO_LA}))* {_THANG}{_NAM}"
    rf"(?: [-–|] {_TEN_TRANG})?\W*",
    re.I,
)
_CHU_NGU = re.compile(rf"{_CPI} {_THANG}(?:(?: năm |/)(\d{{4}}))?", re.I)
_MENH_DE = re.compile(
    r"[,;]?(?: và)? (tăng|giảm) (\d+(?:,\d+)?)% so với "
    r"(tháng trước|cùng kỳ năm (?:trước|\d{4})"
    rf"|(?:tháng {_SO_THANG}(?:/| năm )|cuối năm )(?:trước|\d{{4}}))"
    r"(?=[,;.]| và |$"
    r"| (?:nguyên nhân )?(?:(?:chủ yếu|chính) )?(?:là )?(?:do|vì) | chủ yếu (?:là )?ở )",
    re.I,
)

# Dùng để nhận ra CPI của nước hay tỉnh khác: bỏ các từ quen đi mà còn tên riêng.
_TU_QUEN = re.compile(
    rf"{_CPI}|{_DO_LA}|{_THANG}|{_TEN_TRANG}"
    r"|\b(?:Việt Nam|cả nước|lạm phát|chỉ số|giá|vàng|và|cả|năm|quý|Q?[IV]+)\b",
    re.I,
)
_NOI_KHAC = re.compile(
    r"\b(?:Mỹ|TP\w*|EU|tỉnh|thành phố|địa phương|khu vực|các nước|thế giới|toàn cầu)\b", re.I
)


def phan_tich(noi_dung: str, ma: str, ngay_lay: str) -> list[Diem]:
    return lap_diem("nso", URL[ma], _doc(noi_dung, ma), ngay_lay)


def _doc(noi_dung: str, ma: str) -> Iterator[tuple[str, float]]:
    tieu_de = re.search(r"<title[^>]*>(.*?)</title>", noi_dung, re.S | re.I)
    ky = tieu_de and _ky_cua_bai(tieu_de[1])
    if not ky:
        raise KhongDocDuoc("tiêu đề không phải bài CPI của một tháng")
    nam, thang = ky
    so_voi = {
        "vn_cpi_mom": ("tháng trước",),
        "vn_cpi_yoy": ("cùng kỳ năm trước", f"cùng kỳ năm {nam - 1}"),
    }[ma]
    for cau in _cac_cau(noi_dung):
        for goc, so in _muc_tang_cpi(cau, nam, thang):
            if goc in so_voi:
                yield f"{nam}-{thang:02}", so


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
    """(năm, tháng) khi có dòng đúng là tiêu đề bài CPI; None khi là bài khác."""
    for dong in _cac_dong_va_noi_lai(tieu_de):
        if khop := _TIEU_DE.fullmatch(dong):
            return int(khop[2]), _so_thang(khop[1])
    return None


def _so_thang(chu: str) -> int:
    return int(chu) if chu.isdigit() else _TEN_THANG.index(chu.lower()) + 1


def _cac_cau(trang: str) -> list[str]:
    return [cau.strip() for dong in _cac_dong(trang) for cau in re.split(r"(?<=\.) ", dong)]


def _cac_dong(trang: str) -> list[str]:
    """Phần chữ của trang, chuẩn NFC, mỗi khối một dòng. <br> không phải là hết khối."""
    trang = re.sub(
        r"<(script|style)\b.*?</\1>|<!--.*?-->|<br\b[^>]*>", " ", trang, flags=re.S | re.I
    )
    trang = re.sub(r"\s+", " ", trang)
    trang = re.sub(r"</?(?:a|b|em|font|i|span|strong|sub|sup|u)\b[^>]*>", "", trang, flags=re.I)
    trang = re.sub(r"<[^>]*>", "\n", trang)
    trang = unicodedata.normalize("NFC", html.unescape(trang))
    return [" ".join(dong.split()) for dong in trang.split("\n")]


def _cac_dong_va_noi_lai(trang: str) -> list[str]:
    """Thêm một dòng nối tất cả, vì một tiêu đề có thể bị chia ra nhiều khối."""
    cac_dong = [dong for dong in _cac_dong(trang) if dong]
    return [*cac_dong, " ".join(cac_dong)]


def tim_bai(trang_chu: str) -> str:
    """Địa chỉ bài CPI có kỳ mới nhất trong các đường dẫn của trang chủ."""
    may_chu = tai.ten_may_chu(_TRANG_CHU)
    bai, dong_la = [], []
    for dia_chi, chu in re.findall(
        r"<a\b[^>]*?\shref=[\"']([^\"']+)[\"'][^>]*>(.*?)</a>", trang_chu, re.S | re.I
    ):
        dong_cpi = [dong for dong in _cac_dong_va_noi_lai(chu) if re.search(_CPI, dong, re.I)]
        if not dong_cpi:
            continue
        try:
            url = urljoin(_TRANG_CHU, html.unescape(dia_chi))
            duoi_tep = PurePosixPath(urlsplit(url).path).suffix
        except ValueError as loi:
            raise tai.ThieuNguon(may_chu, "địa chỉ bài CPI trên trang chủ bị hỏng") from loi
        # Bài viết không có đuôi tệp; .docx, .xlsx, .pdf là tệp đính kèm.
        if tai.ten_may_chu(url) not in _MAY_CHU or duoi_tep:
            continue
        if ky := _ky_cua_bai(chu):
            bai.append((ky, url))
        else:
            dong_la += dong_cpi
    if not bai:
        raise tai.ThieuNguon(may_chu, "không tìm thấy bài CPI trên trang chủ")
    ky, url = max(bai, key=lambda b: b[0])
    if any(_noi_ve_thang_sau(dong, *ky) for dong in dong_la):
        raise tai.ThieuNguon(may_chu, "trang chủ có bài CPI mới hơn, tiêu đề viết kiểu lạ")
    return url


def _noi_ve_thang_sau(dong: str, nam: int, thang: int) -> bool:
    """Dòng chữ nhắc CPI cả nước của một tháng sau (năm, tháng) đã cho.

    Bỏ qua bài kinh tế - xã hội có trích CPI, và câu tin "CPI tháng … tăng/giảm …".
    """
    if re.search(r"kinh tế\W+xã hội", dong, re.I) or _cua_noi_khac(dong):
        return False
    for khop in re.finditer(rf"{_THANG}(?! (?:tăng|giảm))(?:{_NAM})?", dong, re.I):
        so = _so_thang(khop[1])
        if khop[2]:
            if (int(khop[2]), so) > (nam, thang):
                return True
        # Không có năm đi liền: lấy lần tới của tháng đó, trừ khi dòng chữ chỉ nhắc năm cũ hơn.
        elif 0 < (so - thang) % 12 <= 6:
            cac_nam = re.findall(r"\b20\d\d\b", dong)
            if not cac_nam or int(max(cac_nam)) >= nam + (so < thang):
                return True
    return False


def _cua_noi_khac(dong: str) -> bool:
    con_lai = _TU_QUEN.sub(" ", dong)
    if _NOI_KHAC.search(con_lai):
        return True
    # Chữ hoa đầu câu ("Thông cáo báo chí") không phải tên riêng; "Nhật Bản", "Canada:" thì phải.
    con_lai = re.sub(r"(?:^|[:,.;–-] )\w(?=\w* \w)", lambda k: k[0].lower(), con_lai)
    return any(tu.istitle() for tu in re.findall(r"[^\W\d_]+", con_lai))


def lay_diem(ma: str, hom_nay: date, lay=tai.lay) -> list[Diem]:
    bai = tim_bai(lay(URL[ma], dau_hieu=_DAU_HIEU))
    return phan_tich(lay(bai, dau_hieu=_DAU_HIEU), ma, hom_nay.isoformat())
