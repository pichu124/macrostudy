"""Tìm số trong nguyên văn công cụ trả về."""

import re
import unicodedata
from collections.abc import Iterator
from datetime import UTC, date, datetime

from macrostudy.chuoi import MoTa, la_so

# Kỳ của một object JSON trong chuỗi theo tháng, cách viết chắc nhất đứng trước: tháng ghi thẳng,
# rồi ngày, rồi ngày kèm giờ (thường là lúc cập nhật, có khi đã sang tháng sau).
_KHUON_THANG = (r"(\d{4}-\d\d)", r"(\d{4}-\d\d)-\d\d", r"(\d{4}-\d\d)(?:-\d\d)?[T\s].*")
# Chuỗi trông như một ngày hay một kỳ ở bất kỳ kiểu viết nào, để không lấy nhầm số của ngày khác.
_GIONG_NGAY = re.compile(
    r"\s*(?:(?:ngày|tháng|quý|năm|t)\s*)?(?:"
    r"(?:19|20)\d\d(?:[-/.]?(?:Q[1-4]|M\d\d?)|(?:[-/.]\d\d?){1,2})?"  # 2026-12-23, 2026M10
    r"|(?:\d\d?(?:[-/.]|\s+năm\s+)){1,2}(?:19|20)\d\d|Q[1-4][-/ ]?(?:19|20)\d\d"
    r"|\d\d?/\d\d?(?:/\d\d)?"  # 23/12, 23/12/26
    r"|(?:19|20)\d\d(?:0[1-9]|1[0-2])|\d{8}|\d{10}|\d{13}"  # 202610, 20261223, giờ Unix
    r"|(?:\d\d?[-\s.]*)?(?:jan|feb|mar|apr|may|jun|jul|aug|sept?|oct|nov|dec)"
    r"(?:uary|ruary|ch|il|e|y|ust|ember|ober)?\b.*"  # 23 Dec 2026, Oct 2026
    r")(?=[TZ+\s]|$)",
    re.IGNORECASE | re.DOTALL,
)
_SO_GIONG_NGAY = re.compile(r"(?:19|20)\d{6}|\d{10}|\d{13}")
# Tên trường, sau khi đổi về dạng trading_date, cho biết trường đó ghi ngày.
_TEN_NGAY = re.compile(
    r"(?:.*_)?(?:date|datetime|time|timestamp|period|at)"
    r"|t|ts|day|week|month|quarter|year|ngay|thang|quy|nam|ky"
)
# Khối lượng, giá trị giao dịch cũng hay có 10 hay 13 chữ số như giờ Unix.
_TEN_LUONG = re.compile(r"vol|value|amount|cap|quantity|turnover")


def co_trong_tra_ve(tra_ve: object, mo_ta: MoTa, ky: str, gia_tri: float, cach: dict) -> bool:
    """Có object nào mang đúng kỳ ở trường của chính nó, và chứa đúng con số không."""
    tan_suat, dang_ngay, truong = mo_ta.tan_suat, cach.get("dang_ngay"), cach.get("truong")

    def dung_ky(o: dict) -> bool:
        return ky in _cac_ky(o, tan_suat, dang_ngay)

    def chua_so(o: dict, ten_ngay: set[str]) -> bool:
        """`ten_ngay` là tên các trường đã mang đúng kỳ ở các object bao ngoài."""
        ten_ngay = ten_ngay | {ten for ten, g in o.items() if dung_ky({ten: g})}
        dung_muc = all(ten in o and o[ten] == g for ten, g in cach.get("loc", {}).items())
        for ten, g in o.items():
            # Tên trường cũng có thể là ngày: {"2026-12-23": {"price": 75.1}}.
            if ngay_khac(ten):
                continue
            if dung_muc and la_so(g) and g == gia_tri and truong in (None, ten):
                return True
            # Object tự mang đúng kỳ thì được xét riêng ở dòng cuối.
            if any(
                chua_so(con, ten_ngay)
                for con in _object_gan(g)
                if not dung_ky(con) and not cua_ngay_khac(con, ten_ngay)
            ):
                return True
        return False

    def cua_ngay_khac(o: dict, ten_ngay: set[str]) -> bool:
        """Có trường ghi ngày mà không chắc là đúng kỳ. Không đọc được ngày cũng là không chắc."""
        return any(ngay_khac(g, ten, ten in ten_ngay) for ten, g in o.items() if ten != truong)

    def ngay_khac(gia_tri: object, ten: str = "", ghi_ngay: bool = False) -> bool:
        return (ghi_ngay or _la_ngay(ten, gia_tri, dang_ngay)) and not (
            dung_ky({"": gia_tri}) or _gio_unix_trong_ky(gia_tri, ky, tan_suat)
        )

    return any(dung_ky(o) and chua_so(o, set()) for o in _moi_object(tra_ve))


def _object_gan(nut: object) -> Iterator[dict]:
    """Chính `nut` nếu là object; nếu là danh sách thì các object trong đó."""
    if isinstance(nut, dict):
        yield nut
    elif isinstance(nut, list):
        for con in nut:
            yield from _object_gan(con)


def _moi_object(nut: object) -> Iterator[dict]:
    for o in _object_gan(nut):
        yield o
        for con in o.values():
            yield from _moi_object(con)


def _cac_ky(o: dict, tan_suat: str, dang_ngay: str | None) -> set[str]:
    """Các kỳ ghi ở trường trực tiếp của object. Không đoán kiểu ngày khi không khai `dang_ngay`."""
    cac_chu = [g for g in o.values() if isinstance(g, str)]
    if dang_ngay:
        cac_ngay = (_doc_ngay(chu, dang_ngay) for chu in cac_chu)
        return {_ky_chua(ngay, tan_suat) for ngay in cac_ngay if ngay}
    if tan_suat != "thang":
        return {re.split(r"[T\s]", chu, maxsplit=1)[0] for chu in cac_chu}
    for khuon in _KHUON_THANG:
        cac_ky = {k[1] for chu in cac_chu if (k := re.fullmatch(khuon, chu, re.S))}
        if cac_ky:
            return cac_ky
    return set()


def _la_ngay(ten: str, gia_tri: object, dang_ngay: str | None) -> bool:
    """Trường này có vẻ ghi một ngày hay một kỳ, xét theo tên hoặc theo cách viết giá trị."""
    ten = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", ten).lower()
    if _TEN_NGAY.fullmatch(ten):
        return True
    if isinstance(gia_tri, str):
        chu = unicodedata.normalize("NFC", gia_tri)
        return bool(_GIONG_NGAY.match(chu) or (dang_ngay and _doc_ngay(chu, dang_ngay)))
    return (
        la_so(gia_tri)
        and not _TEN_LUONG.search(ten)
        and _SO_GIONG_NGAY.fullmatch(f"{gia_tri:.0f}") is not None
    )


def _gio_unix_trong_ky(gia_tri: object, ky: str, tan_suat: str) -> bool:
    """Giờ Unix, giây hoặc mili giây, nằm trong kỳ theo cả giờ UTC lẫn giờ Việt Nam."""
    chu = f"{gia_tri:.0f}" if la_so(gia_tri) else str(gia_tri)
    if not re.fullmatch(r"\d{10}|\d{13}", chu):
        return False
    cac_ngay = (datetime.fromtimestamp(int(chu[:10]) + lech, UTC).date() for lech in (0, 7 * 3600))
    return all(_ky_chua(ngay, tan_suat) == ky for ngay in cac_ngay)


def _doc_ngay(chu: str, dang_ngay: str) -> date | None:
    """Ngày ở đầu chuỗi; sau ngày chỉ được là hết chuỗi, khoảng trắng hoặc chữ T."""
    for cho_cat in re.finditer(r"[T\s]|\Z", chu):
        try:
            return datetime.strptime(chu[: cho_cat.start()], dang_ngay).date()
        except ValueError:
            continue
    return None


def _ky_chua(ngay: date, tan_suat: str) -> str:
    return {
        "ngay": ngay.isoformat(),
        "thang": ngay.isoformat()[:7],
        "quy": f"{ngay.year:04}-Q{(ngay.month + 2) // 3}",
        "nam": f"{ngay.year:04}",
    }[tan_suat]
