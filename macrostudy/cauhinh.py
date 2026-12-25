"""Đọc và kiểm `cauhinh/app.yaml`."""

import re
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass, fields
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

from macrostudy.chuoi import LoiKhuonMau, doc_yaml, la_chu, la_ma_chuoi, la_so, ngay_dau_bat_ky


@dataclass(frozen=True)
class CauHinh:
    bat_buoc: list[str]
    da_dong_y_bo: list[str]
    da_dong_y_sua: list[str]
    da_dong_y_so: list[dict]
    da_dong_y_cong_khai: list[str]  # các repo "chủ/tên" được phép để công khai
    so_ngay_sap_den_han: int
    trang_quet: dict[str, dict[str, str]]

    @property
    def nguon_khai_bao(self) -> list[str]:
        return [*self.bat_buoc, *(f"quet:{ten}" for ten in self.trang_quet)]

    @property
    def so_da_dong_y(self) -> frozenset[tuple[str, str, float]]:
        return frozenset((muc["ma"], muc["ky"], muc["gia_tri"]) for muc in self.da_dong_y_so)


def dong_de_dong_y(ma: str, ky: str, gia_tri: float) -> str:
    """Dòng để chủ app chép vào `da_dong_y_so`."""
    # YAML đọc 1e+16 thành chữ, nên số phải viết đủ các chữ số.
    return f'- {{ma: {ma}, ky: "{ky}", gia_tri: {Decimal(repr(gia_tri)):f}}}'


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
    if isinstance(ch.da_dong_y_so, list):
        loi += filter(None, map(_loi_dong_y_so, ch.da_dong_y_so))
    else:
        loi.append("da_dong_y_so phải là danh sách; không có gì thì ghi []")
    if not _la_danh_sach(ch.da_dong_y_cong_khai, _la_ten_repo):
        loi.append(
            "da_dong_y_cong_khai phải là danh sách repo dạng chủ/tên; không có gì thì ghi []"
        )
    if type(ch.so_ngay_sap_den_han) is not int or ch.so_ngay_sap_den_han <= 0:
        loi.append("so_ngay_sap_den_han phải là số nguyên lớn hơn 0")
    if not isinstance(ch.trang_quet, dict) or not ch.trang_quet:
        loi.append("trang_quet phải gồm ít nhất một trang")
    else:
        loi += filter(None, (_loi_trang(ten, trang) for ten, trang in ch.trang_quet.items()))
    if loi:
        return loi
    lan = Counter((muc["ma"], muc["ky"]) for muc in ch.da_dong_y_so)
    loi += [
        f"da_dong_y_so ghi {ma} kỳ {ky} hai lần; chỉ giữ lại dòng mới nhất"
        for (ma, ky), n in lan.items()
        if n > 1
    ]
    # Đồng ý bỏ rồi lại dùng: lời đồng ý cũ sẽ che lần bị bỏ sau này.
    vua_bo_vua_dung = [ma for ma in ch.nguon_khai_bao if ma in ch.da_dong_y_bo]
    if vua_bo_vua_dung:
        loi.append(
            f"{', '.join(vua_bo_vua_dung)} vừa bắt buộc vừa nằm ở da_dong_y_bo;"
            " muốn dùng lại thì xóa khỏi da_dong_y_bo"
        )
    return loi


def _loi_dong_y_so(muc: object) -> str:
    cho = "da_dong_y_so"
    if not isinstance(muc, dict) or muc.keys() != {"ma", "ky", "gia_tri"}:
        return f"{cho}: mỗi mục phải có đúng ba trường ma, ky, gia_tri"
    if not la_ma_chuoi(muc["ma"]):
        return f"{cho}: ma phải là mã chuỗi số"
    if ngay_dau_bat_ky(muc["ky"]) is None:
        return (
            f"{cho}: ky của {muc['ma']} đang là {muc['ky']}, phải là một kỳ có thật viết trong"
            ' ngoặc kép, như "2026-12-25"'
        )
    if not la_so(muc["gia_tri"]):
        return f"{cho}: gia_tri của {muc['ma']} phải là một con số, không để trong ngoặc kép"
    return ""


_TRUONG_TRANG = ("ten", "url", "dau_hieu", "mau_ngay", "dang_ngay")


def _loi_trang(ten: object, trang: object) -> str:
    cho = f"trang_quet {ten!r}"
    if not la_ma_chuoi(ten):
        return f"{cho}: tên chỉ được gồm chữ thường không dấu, số và dấu gạch dưới"
    if not isinstance(trang, dict):
        return f"{cho}: phải gồm năm trường {', '.join(_TRUONG_TRANG)}"
    lech = trang.keys() ^ {*_TRUONG_TRANG}
    if lech:
        return f"{cho}: thiếu hoặc thừa trường: {', '.join(sorted(map(str, lech)))}"
    for truong in ("ten", "dau_hieu"):
        if not la_chu(trang[truong]):
            return f"{cho}: {truong} phải là chữ và không để trống"
    if not isinstance(trang["url"], str) or not re.match(r"https://[^/\s]", trang["url"]):
        return f"{cho}: url phải bắt đầu bằng https://"
    if not _la_mau_ngay(trang["mau_ngay"]):
        return f"{cho}: mau_ngay phải là biểu thức chính quy có đúng một nhóm, là chỗ ghi ngày"
    if not _la_dang_ngay(trang["dang_ngay"]):
        return f"{cho}: dang_ngay phải ghi đủ ngày, tháng, năm, như %d/%m/%Y"
    return ""


def _la_mau_ngay(gia_tri: object) -> bool:
    try:
        return isinstance(gia_tri, str) and re.compile(gia_tri).groups == 1
    except re.error:
        return False


def _la_dang_ngay(gia_tri: object) -> bool:
    if not isinstance(gia_tri, str) or "%Y" not in gia_tri:
        return False
    thu = date(2026, 12, 24)
    try:
        return datetime.strptime(thu.strftime(gia_tri), gia_tri).date() == thu
    except ValueError:
        return False


def _la_danh_sach(gia_tri: object, dung: Callable[[object], bool]) -> bool:
    return isinstance(gia_tri, list) and all(map(dung, gia_tri))


def _la_ten_repo(gia_tri: object) -> bool:
    return (
        isinstance(gia_tri, str)
        and re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9._-]+", gia_tri) is not None
    )


def _la_ma_commit(gia_tri: object) -> bool:
    return (
        isinstance(gia_tri, str) and re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", gia_tri) is not None
    )
