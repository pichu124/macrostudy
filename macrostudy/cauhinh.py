"""Đọc và kiểm `cauhinh/app.yaml`."""

import re
from collections.abc import Callable
from dataclasses import dataclass, fields
from pathlib import Path

from macrostudy.chuoi import LoiKhuonMau, doc_yaml, la_chu, la_ma_chuoi


@dataclass(frozen=True)
class CauHinh:
    bat_buoc: list[str]
    da_dong_y_bo: list[str]
    da_dong_y_sua: list[str]
    so_ngay_sap_den_han: int
    trang_quet: dict[str, dict[str, str]]

    @property
    def nguon_khai_bao(self) -> list[str]:
        return [*self.bat_buoc, *(f"quet:{ten}" for ten in self.trang_quet)]


def doc_cau_hinh(tep: Path) -> CauHinh:
    try:
        noi_dung = doc_yaml(tep)
    except FileNotFoundError as loi:
        raise LoiKhuonMau(f"Không thấy tệp cấu hình {tep.name}") from loi
    lech = noi_dung.keys() ^ {f.name for f in fields(CauHinh)}
    if lech:
        raise LoiKhuonMau(
            f"{tep.name}: thiếu hoặc thừa trường: {', '.join(sorted(map(str, lech)))}"
        )
    ch = CauHinh(**noi_dung)
    loi = _loi_cau_hinh(ch)
    if loi:
        raise LoiKhuonMau(f"{tep.name}: {'; '.join(loi)}")
    return ch


def _loi_cau_hinh(ch: CauHinh) -> list[str]:
    loi = []
    if not _la_danh_sach(ch.bat_buoc, la_ma_chuoi) or not ch.bat_buoc:
        loi.append("bat_buoc phải là danh sách mã chuỗi số và không được rỗng")
    if not _la_danh_sach(ch.da_dong_y_bo, la_chu):
        loi.append("da_dong_y_bo phải là danh sách, mỗi mục là một mã; không có gì thì ghi []")
    if not _la_danh_sach(ch.da_dong_y_sua, _la_ma_commit):
        loi.append(
            "da_dong_y_sua phải là danh sách mã commit đầy đủ trong ngoặc kép;"
            " không có gì thì ghi []"
        )
    if type(ch.so_ngay_sap_den_han) is not int or ch.so_ngay_sap_den_han <= 0:
        loi.append("so_ngay_sap_den_han phải là số nguyên lớn hơn 0")
    if not isinstance(ch.trang_quet, dict) or not ch.trang_quet:
        loi.append("trang_quet phải gồm ít nhất một trang")
    else:
        loi += filter(None, (_loi_trang(ten, trang) for ten, trang in ch.trang_quet.items()))
    if loi:
        return loi
    # Đồng ý bỏ rồi lại dùng: lời đồng ý cũ sẽ che lần bị bỏ sau này.
    vua_bo_vua_dung = [ma for ma in ch.nguon_khai_bao if ma in ch.da_dong_y_bo]
    if vua_bo_vua_dung:
        loi.append(
            f"{', '.join(vua_bo_vua_dung)} vừa bắt buộc vừa nằm ở da_dong_y_bo;"
            " muốn dùng lại thì xóa khỏi da_dong_y_bo"
        )
    return loi


def _loi_trang(ten: object, trang: object) -> str:
    cho = f"trang_quet {ten!r}"
    if not la_ma_chuoi(ten):
        return f"{cho}: tên chỉ được gồm chữ thường không dấu, số và dấu gạch dưới"
    if not isinstance(trang, dict):
        return f"{cho}: phải gồm hai trường url và dau_hieu"
    lech = trang.keys() ^ {"url", "dau_hieu"}
    if lech:
        return f"{cho}: thiếu hoặc thừa trường: {', '.join(sorted(map(str, lech)))}"
    if not la_chu(trang["dau_hieu"]):
        return f"{cho}: dau_hieu phải là chữ và không để trống"
    if not isinstance(trang["url"], str) or not re.match(r"https://[^/\s]", trang["url"]):
        return f"{cho}: url phải bắt đầu bằng https://"
    return ""


def _la_danh_sach(gia_tri: object, dung: Callable[[object], bool]) -> bool:
    return isinstance(gia_tri, list) and all(map(dung, gia_tri))


def _la_ma_commit(gia_tri: object) -> bool:
    return (
        isinstance(gia_tri, str) and re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", gia_tri) is not None
    )
