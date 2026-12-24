import csv
import math
from collections.abc import Iterable
from itertools import pairwise

from macrostudy.chuoi import Diem
from macrostudy.tai import ThieuNguon, ten_may_chu

_LOI_KHUON_LA = (ArithmeticError, AttributeError, LookupError, TypeError, ValueError, csv.Error)


class KhongDocDuoc(Exception):
    """Phần đọc biết rõ vì sao không đọc được; lời của nó đi thẳng tới người đọc."""


def lap_diem(
    nguon: str, url: str, cap: Iterable[tuple[str, float]], ngay_lay: str
) -> list[Diem]:
    """Các điểm, mới nhất trước; không có điểm nào dùng được thì ThieuNguon.

    `cap` phải là bộ sinh (kỳ, số) đọc thẳng từ nội dung trang, để lỗi do khuôn
    dạng lạ nổ ra trong hàm này.
    """
    may_chu = ten_may_chu(url)
    try:
        cap = sorted(set(cap), reverse=True)
    except KhongDocDuoc as loi:
        raise ThieuNguon(may_chu, f"không đọc được: {loi}") from loi
    except _LOI_KHUON_LA as loi:
        raise ThieuNguon(may_chu, "không đọc được nội dung, có thể khuôn dạng đã đổi") from loi
    if not cap:
        raise ThieuNguon(may_chu, "không đọc được số nào")
    if not all(math.isfinite(so) for _, so in cap):
        raise ThieuNguon(may_chu, "không đọc được: có giá trị không phải là số")
    for (ky, _), (ky_sau, _) in pairwise(cap):
        if ky == ky_sau:
            raise ThieuNguon(may_chu, f"không đọc được: kỳ {ky} có hai số khác nhau")
    if any(ky > ngay_lay[: len(ky)] for ky, _ in cap):
        raise ThieuNguon(may_chu, "không đọc được: có kỳ nằm sau ngày lấy")
    return [Diem(ky, so, ngay_lay, nguon, "nhan") for ky, so in cap]
