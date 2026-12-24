"""Tìm số trong nguyên văn công cụ trả về, đúng ở chỗ `lay_qua` đã khai, không đoán."""

import re
from collections import defaultdict
from collections.abc import Iterator
from datetime import date, datetime

from macrostudy.chuoi import la_so, ngay_dau


def cac_so(tra_ve: object, cach: dict, tan_suat: str) -> dict[str, set[float]]:
    """Kỳ -> các số khác nhau nằm đúng chỗ đã khai ở `truong_ky`, `truong` và `loc`."""
    truong_ky, duong, loc = cach["truong_ky"], cach["truong"].split("."), cach.get("loc", {})
    so_cua = defaultdict(set)
    for bao_ngoai in _moi_object(tra_ve):
        if truong_ky not in bao_ngoai[-1]:
            continue
        for gia_tri, bao_ngoai_so in _theo_duong(bao_ngoai[-1], duong, bao_ngoai[:-1]):
            # Trên đường đi mà gặp object mang ngày riêng thì số thuộc về ngày đó.
            ky = _doc_ky(_gan_nhat(bao_ngoai_so, truong_ky), tan_suat, cach.get("dang_ngay"))
            dung_muc = all(_bang(_gan_nhat(bao_ngoai_so, ten), g) for ten, g in loc.items())
            so = _doc_so(gia_tri)
            if ky and dung_muc and so is not None:
                so_cua[ky].add(so)
    return dict(so_cua)


def _doc_so(gia_tri: object) -> float | None:
    """Con số, kể cả khi viết dạng chữ như "1222.22"; None khi viết kiểu khác."""
    if isinstance(gia_tri, str) and re.fullmatch(r"-?[0-9]+(\.[0-9]+)?", gia_tri):
        gia_tri = float(gia_tri)
    return float(gia_tri) if la_so(gia_tri) else None


def _moi_object(nut: object, bao_ngoai: tuple[dict, ...] = ()) -> Iterator[tuple[dict, ...]]:
    """Mỗi object kèm mọi object bao ngoài nó: gốc đứng đầu, chính nó đứng cuối."""
    if isinstance(nut, dict):
        bao_ngoai = (*bao_ngoai, nut)
        yield bao_ngoai
        nut = list(nut.values())
    if isinstance(nut, list):
        for con in nut:
            yield from _moi_object(con, bao_ngoai)


def _theo_duong(
    nut: object, duong: list[str], bao_ngoai: tuple[dict, ...]
) -> Iterator[tuple[object, tuple[dict, ...]]]:
    """Các giá trị ở cuối đường đi, kèm các object bao ngoài. Danh sách thì đi qua mọi phần tử."""
    if not duong:
        yield nut, bao_ngoai
    elif isinstance(nut, list):
        for con in nut:
            yield from _theo_duong(con, duong, bao_ngoai)
    elif isinstance(nut, dict) and duong[0] in nut:
        yield from _theo_duong(nut[duong[0]], duong[1:], (*bao_ngoai, nut))


def _gan_nhat(bao_ngoai: tuple[dict, ...], ten: str) -> object:
    """Giá trị của trường này ở object gần con số nhất có nó."""
    return next((o[ten] for o in reversed(bao_ngoai) if ten in o), None)


def _bang(a: object, b: object) -> bool:
    # Python coi True == 1.
    return type(a) is type(b) and a == b


def _doc_ky(gia_tri: object, tan_suat: str, dang_ngay: str | None) -> str | None:
    """Kỳ ghi ở trường này; None khi nó không viết đúng kiểu đã khai."""
    if tan_suat == "nam" and isinstance(gia_tri, int):
        gia_tri = str(gia_tri)
    if not isinstance(gia_tri, str):
        return None
    if dang_ngay:
        ngay = _doc_ngay(gia_tri, dang_ngay)
    elif ngay_dau(gia_tri, tan_suat):
        return gia_tri
    else:
        ngay = ngay_dau(re.split(r"[T\s]", gia_tri, maxsplit=1)[0], "ngay")
    return _ky_chua(ngay, tan_suat) if ngay else None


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
