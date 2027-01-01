"""Trang chính sách: đổi sang chữ cho phiên đọc, và kiểm danh sách có lùi đủ xa không."""

import re
from datetime import date, datetime, timedelta
from html.parser import HTMLParser
from urllib.parse import quote, urljoin

from macrostudy.phien import LanChay

_BAY_NGAY = timedelta(days=7)
_HAI_TUAN = timedelta(days=14)
# Quốc hội họp hai kỳ mỗi năm, nên danh sách thưa nhất cũng có văn bản trong khoảng này.
_BAN_CU = timedelta(days=300)
_BO = ("script", "style")
# `(?>…)*+` không thử lại các chú thích đã qua; thử lại thì số cách tăng gấp đôi sau mỗi chú thích.
_LA_HTML = re.compile(
    r"\ufeff?\s*(?>(?:<\?xml[^>]*>|<!--.*?-->)\s*)*+<(?:!doctype )?html[\s>]", re.I | re.S
)
_TRONG_DONG = set("a abbr b em font i img label mark small span strong sub sup time u wbr".split())


# --- Danh sách có lùi đủ xa không ---


def can_lui_toi(ma: str, cac_lan: list[LanChay], hom_nay: date) -> date:
    """Danh sách phải lùi tới ngày này thì mới không sót văn bản nào.

    `cac_lan` là các lần chạy hoàn tất trước hôm nay, cũ đứng trước. Tính từ lần gần nhất đã mở
    được trang, kể cả lần trang chưa lùi đủ, vì khoảng hở khi đó đã được báo. Lùi thêm 7 ngày vì
    văn bản lên trang chậm vài ngày sau khi ký.
    """
    da_mo = [lc.ngay for lc in cac_lan if ma in lc.trang_da_mo]
    if da_mo:
        return date.fromisoformat(da_mo[-1]) - _BAY_NGAY
    # Chưa lần nào mở được: chưa ai xem gì từ hai tuần trước lần đầu tiên phải mở trang này.
    phai_mo = [lc.ngay for lc in cac_lan if ma in lc.bat_buoc]
    if phai_mo:
        return date.fromisoformat(phai_mo[0]) - _HAI_TUAN
    if cac_lan:  # trang mới thêm vào app.yaml
        return date.fromisoformat(cac_lan[-1].ngay) - _BAY_NGAY
    return hom_nay - _HAI_TUAN


def khoang_ngay(noi_dung: str, trang: dict[str, str], hom_nay: date) -> tuple[date, date] | None:
    """Ngày của văn bản cũ nhất và mới nhất trong danh sách; None khi không đọc được ngày nào."""
    doc_duoc = (
        _doc_ngay(chu, trang["dang_ngay"]) for chu in re.findall(trang["mau_ngay"], noi_dung)
    )
    # Ngày ở xa sau hôm nay là gõ nhầm, không phải ngày của văn bản.
    cac_ngay = [ngay for ngay in doc_duoc if ngay and ngay <= hom_nay + _BAY_NGAY]
    return (min(cac_ngay), max(cac_ngay)) if cac_ngay else None


def la_ban_cu(moi_nhat: date, hom_nay: date) -> bool:
    return hom_nay - moi_nhat > _BAN_CU


def ly_do_chua_du(noi_dung: str, trang: dict[str, str], can_toi: date, hom_nay: date) -> str:
    """Rỗng khi danh sách còn mới và văn bản cũ nhất không mới hơn ngày `can_toi`."""
    khoang = khoang_ngay(noi_dung, trang, hom_nay)
    if khoang is None:
        return (
            "không đọc được ngày nào, trang đã đổi khuôn; phải sửa mau_ngay, dang_ngay của trang"
            " này trong cauhinh/app.yaml"
        )
    cu_nhat, moi_nhat = khoang
    if la_ban_cu(moi_nhat, hom_nay):
        return f"văn bản mới nhất là ngày {moi_nhat}, trang trả về một bản cũ"
    if cu_nhat <= can_toi:
        return ""
    return (
        f"trang chỉ lùi tới ngày {cu_nhat}, cần lùi tới {can_toi}; hãy mở các trang sau của danh"
        " sách, xem văn bản trong khoảng đó"
    )


def _doc_ngay(chu: str, dang_ngay: str) -> date | None:
    try:
        return datetime.strptime(chu, dang_ngay).date()
    except ValueError:
        return None


# --- Đổi HTML sang chữ ---


def de_doc(noi_dung: str, url: str) -> str:
    """Trang HTML thành chữ, mỗi khối một dòng, liên kết dạng `chữ [địa chỉ đầy đủ]`.

    JSON và RSS giữ nguyên.
    """
    if not _LA_HTML.match(noi_dung):
        return noi_dung
    trang = _RaChu(url)
    trang.feed(noi_dung)
    trang.close()
    trang.het_lien_ket()
    cac_dong = (" ".join(dong.split()) for dong in "".join(trang.phan).split("\n"))
    return "".join(f"{dong}\n" for dong in cac_dong if dong)


class _RaChu(HTMLParser):
    def __init__(self, url: str):
        super().__init__()
        self.url = url
        self.phan: list[str] = []
        self.dang_bo = False
        self.lien_ket: tuple[int, str] | None = None  # (chỗ bắt đầu trong `phan`, địa chỉ)

    def handle_starttag(self, tag, attrs):
        if tag in _BO:
            self.dang_bo = True
        elif tag == "a":
            self.het_lien_ket()
            if dia_chi := self._dia_chi(dict(attrs).get("href") or ""):
                self.lien_ket = len(self.phan), dia_chi
        elif tag not in _TRONG_DONG:
            self.phan.append("\n")

    def handle_endtag(self, tag):
        if tag in _BO:
            self.dang_bo = False
        elif tag == "a":
            self.het_lien_ket()
        elif tag not in _TRONG_DONG:
            self.phan.append("\n")

    def handle_data(self, data):
        if not self.dang_bo:
            self.phan.append(re.sub(r"\s+", " ", data))

    def het_lien_ket(self) -> None:
        """Gom chữ của liên kết vào một dòng, rồi thêm địa chỉ."""
        if self.lien_ket:
            dau, dia_chi = self.lien_ket
            chu = "".join(self.phan[dau:]).replace("\n", " ")
            self.phan[dau:] = [f" {chu} [{dia_chi}] "]
            self.lien_ket = None

    def _dia_chi(self, href: str) -> str:
        """Rỗng khi không dẫn tới trang nào khác, như `#` và `javascript:`."""
        href = href.strip()
        if not href or href.startswith("#"):
            return ""
        try:
            dia_chi = urljoin(self.url, href)
        except ValueError:
            return ""
        if not dia_chi.startswith(("https://", "http://")):
            return ""
        # Địa chỉ này có thể được dán vào lệnh, nên không để lại chữ nào mà dòng lệnh hiểu riêng.
        return re.sub(r"[\s'\"`$\\<>|]", lambda m: quote(m[0]), dia_chi)
