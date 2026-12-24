"""Mô tả các chuỗi số, đọc và ghi thêm dữ liệu. Không có hàm nào sửa dòng đã ghi."""

import csv
import io
import math
import re
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field, fields
from datetime import date
from pathlib import Path

import yaml

_COT = ["ky", "gia_tri", "ngay_lay", "nguon", "trang_thai"]
_KHUON_KY = {
    "ngay": r"\d{4}-\d{2}-\d{2}",
    "thang": r"\d{4}-\d{2}",
    "quy": r"\d{4}-Q[1-4]",
    "nam": r"\d{4}",
}
_KIEU = ("muc", "cong_don", "thay_doi")
_TRANG_THAI = ("nhan", "cho_xac_nhan")
_QUYEN_MOT_KY = ("chi_trich", "chua_ro")
_MUC_QUYEN = ("luu", *_QUYEN_MOT_KY, "chi_xem")
_LAY_QUA_BAT_BUOC = {"cong_cu": str, "tham_so": dict, "truong_ky": str, "truong": str, "loc": dict}
_TRUONG_LAY_QUA = _LAY_QUA_BAT_BUOC | {"dang_ngay": str, "he_so": float}
# Trong tham_so: hôm nay, hoặc N ngày trước với N từ 1 đến 366.
KHUON_HOM_NAY = re.compile(r"\{hom_nay(?:-([1-9][0-9]?|[12][0-9]{2}|3[0-5][0-9]|36[0-6]))?\}")


class LoiKhuonMau(Exception):
    pass


class LoiQuyen(Exception):
    pass


@dataclass(frozen=True)
class MoTa:
    ma: str
    ten: str
    don_vi: str
    tan_suat: str
    kieu: str
    quyen: dict[str, str]  # nguồn -> mức quyền; nguồn ưu tiên đứng trước
    thap: float
    cao: float
    buoc_bat_thuong: float
    tre_cong_bo_ngay: int
    lay_qua: dict[str, dict] = field(default_factory=dict)  # nguồn -> cách gọi kết nối Claude


@dataclass(frozen=True)
class Diem:
    ky: str
    gia_tri: float
    ngay_lay: str
    nguon: str
    trang_thai: str


def la_so(gia_tri: object) -> bool:
    if isinstance(gia_tri, bool) or not isinstance(gia_tri, (int, float)):
        return False
    try:
        return math.isfinite(gia_tri)
    except OverflowError:
        return False


def la_chu(gia_tri: object) -> bool:
    return isinstance(gia_tri, str) and gia_tri.strip() != ""


def la_ma_chuoi(gia_tri: object) -> bool:
    return isinstance(gia_tri, str) and re.fullmatch(r"[a-z0-9_]+", gia_tri) is not None


def ngay_dau(ky: object, tan_suat: str) -> date | None:
    """Ngày đầu tiên của kỳ; None khi kỳ sai dạng hoặc không có thật."""
    if not isinstance(ky, str) or not re.fullmatch(_KHUON_KY[tan_suat], ky):
        return None
    if tan_suat == "quy":
        ky = f"{ky[:4]}-{int(ky[-1]) * 3 - 2:02}"
    ngay = ky + {"ngay": "", "nam": "-01-01"}.get(tan_suat, "-01")
    try:
        return date.fromisoformat(ngay)
    except ValueError:
        return None


def ngay_dau_bat_ky(ky: object) -> date | None:
    """Như `ngay_dau`, khi không biết tần suất: nhận kỳ ở mọi dạng của kho."""
    return next(filter(None, (ngay_dau(ky, tan_suat) for tan_suat in _KHUON_KY)), None)


def them_cuoi(tep: Path, khoi: bytes) -> None:
    """Thêm các dòng vào cuối tệp, không động vào phần đã có. `khoi` tự kết thúc bằng xuống dòng."""
    tep.parent.mkdir(parents=True, exist_ok=True)
    with tep.open("a+b") as f:
        if f.tell() > 0:
            f.seek(-1, io.SEEK_END)
            if f.read(1) != b"\n":
                khoi = b"\n" + khoi
        f.write(khoi)


# --- Mô tả ---


def doc_mo_ta(thu_muc: Path) -> dict[str, MoTa]:
    if not thu_muc.is_dir():
        raise LoiKhuonMau(f"Không thấy thư mục mô tả chuỗi số: {thu_muc}")
    mo_ta: dict[str, MoTa] = {}
    tep_cua: dict[str, str] = {}
    for tep in sorted(thu_muc.iterdir()):
        if not tep.name.lower().endswith((".yaml", ".yml")):
            continue
        if not tep.name.endswith(".yaml"):
            raise LoiKhuonMau(f"{tep.name}: đuôi tệp phải là .yaml viết thường")
        noi_dung = doc_yaml(tep)
        loi = _loi_mo_ta(noi_dung)
        if loi:
            raise LoiKhuonMau(f"{tep.name}: {'; '.join(loi)}")
        mt = MoTa(**noi_dung)
        if mt.ma in mo_ta:
            raise LoiKhuonMau(f"{tep.name}: ma {mt.ma} đã dùng ở {tep_cua[mt.ma]}")
        mo_ta[mt.ma] = mt
        tep_cua[mt.ma] = tep.name
    return mo_ta


class _MoiKhoaMotLan(yaml.SafeLoader):
    """SafeLoader lặng lẽ lấy dòng sau khi một khóa viết hai lần; ở đây thì báo lỗi."""

    def compose_mapping_node(self, anchor):
        node = super().compose_mapping_node(anchor)
        da_gap = set()
        for khoa, _ in node.value:
            if not isinstance(khoa, yaml.ScalarNode):
                continue  # SafeLoader tự từ chối loại khóa này.
            if (khoa.tag, khoa.value) in da_gap:
                dong = khoa.start_mark.line + 1
                raise LoiKhuonMau(f"khóa {khoa.value} viết hai lần, dòng {dong}")
            da_gap.add((khoa.tag, khoa.value))
        return node


def doc_yaml(tep: Path) -> dict:
    """Đọc tệp YAML gồm các cặp 'trường: giá trị'. Mọi lỗi đều nêu tên tệp."""
    try:
        noi_dung = yaml.load(tep.read_bytes(), Loader=_MoiKhoaMotLan)
    except LoiKhuonMau as loi:
        raise LoiKhuonMau(f"{tep.name}: {loi}") from None
    # Ngày không có thật (2026-02-30) làm PyYAML ném ValueError.
    except (yaml.YAMLError, ValueError) as loi:
        cho = getattr(loi, "problem_mark", None)
        dong = f", gần dòng {cho.line + 1}" if cho else ""
        raise LoiKhuonMau(f"{tep.name}: không phải YAML hợp lệ{dong}") from loi
    if not isinstance(noi_dung, dict):
        raise LoiKhuonMau(f"{tep.name}: phải gồm các dòng dạng 'trường: giá trị'")
    return noi_dung


def _loi_mo_ta(m: dict) -> list[str]:
    bat_buoc = [f.name for f in fields(MoTa) if f.name != "lay_qua"]
    thieu = [t for t in bat_buoc if t not in m]
    la = [str(t) for t in m if t not in (*bat_buoc, "lay_qua")]
    loi = []
    if thieu:
        loi.append(f"thiếu trường: {', '.join(thieu)}")
    if la:
        loi.append(f"trường lạ: {', '.join(la)}")
    if loi:
        return loi

    if not la_ma_chuoi(m["ma"]):
        loi.append("ma chỉ được gồm chữ thường không dấu, số và dấu gạch dưới")
    for ten in ("ten", "don_vi"):
        if not la_chu(m[ten]):
            loi.append(f"{ten} phải là chữ và không để trống")
    for ten, cho_phep in (("tan_suat", tuple(_KHUON_KY)), ("kieu", _KIEU)):
        if m[ten] not in cho_phep:
            loi.append(f"{ten} phải là một trong: {', '.join(cho_phep)}")

    khong_phai_so = [t for t in ("thap", "cao", "buoc_bat_thuong") if not la_so(m[t])]
    loi += [f"{t} phải là một con số" for t in khong_phai_so]
    if not khong_phai_so:
        if m["thap"] >= m["cao"]:
            loi.append("thap phải nhỏ hơn cao")
        if m["buoc_bat_thuong"] <= 0:
            loi.append("buoc_bat_thuong phải lớn hơn 0")
    tre = m["tre_cong_bo_ngay"]
    if isinstance(tre, bool) or not isinstance(tre, int) or tre < 0:
        loi.append("tre_cong_bo_ngay phải là số nguyên từ 0 trở lên")

    return loi + _loi_quyen(m["quyen"]) + _loi_lay_qua(m.get("lay_qua", {}), m["quyen"])


def _loi_quyen(quyen: object) -> list[str]:
    if not isinstance(quyen, dict) or not quyen:
        return ["quyen phải ghi ít nhất một nguồn, dạng 'nguồn: mức quyền'"]
    loi = []
    for nguon, muc in quyen.items():
        if not la_chu(nguon):
            loi.append(f"quyen: tên nguồn {nguon!r} phải là chữ")
        if muc not in _MUC_QUYEN:
            loi.append(f"quyen của {nguon} phải là một trong: {', '.join(_MUC_QUYEN)}")
    return loi


def _loi_lay_qua(lay_qua: object, quyen: object) -> list[str]:
    if not isinstance(lay_qua, dict):
        return ["lay_qua phải ghi theo từng nguồn"]
    loi = []
    for nguon, cach in lay_qua.items():
        cho = f"lay_qua của {nguon}"
        if not isinstance(quyen, dict) or nguon not in quyen:
            loi.append(f"{cho}: nguồn này không có trong quyen")
        if not isinstance(cach, dict):
            loi.append(f"{cho}: phải có {', '.join(_LAY_QUA_BAT_BUOC)}")
            continue
        loi += [f"{cho}: thiếu {t}" for t in _LAY_QUA_BAT_BUOC if t not in cach]
        for ten, gia_tri in cach.items():
            kieu = _TRUONG_LAY_QUA.get(ten)
            if kieu is None:
                loi.append(f"{cho}: trường lạ {ten}")
            elif kieu is str and not la_chu(gia_tri):
                loi.append(f"{cho}: {ten} phải là chữ và không để trống")
            elif kieu is dict and not isinstance(gia_tri, dict):
                loi.append(f"{cho}: {ten} phải gồm các cặp 'tên: giá trị'")
            elif kieu is float and not (la_so(gia_tri) and gia_tri > 0):
                loi.append(f"{cho}: {ten} phải là một con số lớn hơn 0")
        # Quên ngoặc kép thì YAML đọc {hom_nay-7} thành một nhóm có trường tên hom_nay-7.
        if any(
            re.search(r"[{}]|hom_nay", KHUON_HOM_NAY.sub("", chu))
            for chu in _moi_chu(cach.get("tham_so"))
        ):
            loi.append(
                f'{cho}: ngày trong tham_so chỉ được viết "{{hom_nay}}" hoặc "{{hom_nay-N}}" với N'
                " từ 1 đến 366, và phải để trong ngoặc kép"
            )
        truong, loc = cach.get("truong"), cach.get("loc")
        if la_chu(truong) and not all(map(la_chu, truong.split("."))):
            loi.append(f"{cho}: truong là các tên trường nối bằng dấu chấm, như interests.value")
        # CPI chung và CPI lõi gần nhau tới mức phép kiểm khoảng không thấy khi lấy nhầm.
        if loc == {}:
            loi.append(
                f"{cho}: loc phải có ít nhất một mục, nêu đích danh chỉ báo, mã, tiền tệ hay"
                " ngân hàng"
            )
        # Ngày không để trong ngoặc kép thì YAML tự đổi kiểu, và không bao giờ khớp với JSON.
        if isinstance(loc, dict) and not all(
            la_chu(ten) and isinstance(g, str | int | float) for ten, g in loc.items()
        ):
            loi.append(
                f"{cho}: mỗi mục của loc phải là tên trường và một chữ, số hoặc true, false;"
                " ngày thì để trong ngoặc kép"
            )
    return loi


def _moi_chu(nut: object) -> Iterator[str]:
    """Mọi đoạn chữ trong một giá trị YAML, kể cả tên trường."""
    if isinstance(nut, str):
        yield nut
    elif isinstance(nut, dict):
        yield from _moi_chu([*nut, *nut.values()])
    elif isinstance(nut, list):
        for con in nut:
            yield from _moi_chu(con)


# --- Dữ liệu ---


def doc(ma: str, thu_muc: Path) -> list[Diem]:
    """Mọi dòng đã lưu, theo thứ tự ghi. Tệp hỏng thì báo lỗi, không bỏ qua dòng nào."""
    tep = thu_muc / f"{ma}.csv"
    diem = []
    try:
        with tep.open(encoding="utf-8", newline="") as f:
            bang = csv.reader(f, strict=True)
            if next(bang, None) != _COT:
                raise LoiKhuonMau(f"{tep.name}: dòng đầu phải là {','.join(_COT)}")
            for hang in bang:
                diem.append(_doc_hang(hang, f"{tep.name} dòng {bang.line_num}"))
    except FileNotFoundError:
        return []
    except (csv.Error, UnicodeDecodeError) as loi:
        raise LoiKhuonMau(f"{tep.name}: tệp hỏng, không đọc được") from loi
    return diem


def _doc_hang(hang: list[str], cho: str) -> Diem:
    if len(hang) != len(_COT):
        raise LoiKhuonMau(f"{cho}: phải có {len(_COT)} cột")
    ky, gia_tri, ngay_lay, nguon, trang_thai = hang
    try:
        so = float(gia_tri)
    except ValueError as loi:
        raise LoiKhuonMau(f"{cho}: gia_tri không phải là số") from loi
    d = Diem(ky, so, ngay_lay, nguon, trang_thai)
    dau_ky = ngay_dau_bat_ky(ky)
    if dau_ky is None:
        raise LoiKhuonMau(f"{cho}: ky {ky!r} không đúng dạng")
    _kiem_diem(d, dau_ky, cho)
    return d


def moi_nhat(mo_ta: MoTa, thu_muc: Path) -> Diem | None:
    return so_hien_hanh(mo_ta, [d for d in doc(mo_ta.ma, thu_muc) if d.trang_thai == "nhan"])


def so_hien_hanh(mo_ta: MoTa, da_nhan: list[Diem]) -> Diem | None:
    """Số được dùng của kỳ lớn nhất: của nguồn ưu tiên nhất, dòng ghi sau cùng."""
    return max(
        reversed(da_nhan), key=lambda d: (d.ky, -thu_tu_uu_tien(mo_ta, d.nguon)), default=None
    )


def thu_tu_uu_tien(mo_ta: MoTa, nguon: str) -> int:
    """0 là ưu tiên nhất. Nguồn đã bị bỏ khỏi `quyen` đứng cuối."""
    return [*mo_ta.quyen, nguon].index(nguon)


def la_nhan_lai(truoc: list[Diem], d: Diem) -> bool:
    """`d` chỉ nhận một số của kỳ cũ đã chờ trong kho từ hôm trước, không phải số vừa lấy về.

    `truoc` là các dòng ghi trước nó.
    """
    return (
        d.trang_thai == "nhan"
        and any(t.trang_thai == "nhan" and t.ky > d.ky for t in truoc)
        and any(
            (t.ky, t.nguon, t.gia_tri, t.trang_thai) == (d.ky, d.nguon, d.gia_tri, "cho_xac_nhan")
            and t.ngay_lay < d.ngay_lay
            for t in truoc
        )
    )


def ghi_them(
    mo_ta: MoTa, diem: Iterable[Diem], thu_muc: Path, *, so_trong_kho: bool = False
) -> int:
    """Thêm các điểm chưa có, trả số dòng đã thêm. Một điểm sai thì không ghi điểm nào.

    `so_trong_kho`: mọi điểm đều là số kho đã có, nên không phải là chép thêm lịch sử.
    """
    diem = list(diem)
    da_luu = doc(mo_ta.ma, thu_muc)
    for d in da_luu:
        if ngay_dau(d.ky, mo_ta.tan_suat) is None:
            raise LoiKhuonMau(
                f"{mo_ta.ma}.csv đang có kỳ {d.ky}, không khớp tan_suat {mo_ta.tan_suat}"
            )
    for d in diem:
        cho = f"{mo_ta.ma}, nguồn {d.nguon}"
        dau_ky = ngay_dau(d.ky, mo_ta.tan_suat)
        if dau_ky is None:
            raise LoiKhuonMau(f"{cho}: ky {d.ky!r} không khớp tan_suat {mo_ta.tan_suat}")
        _kiem_diem(d, dau_ky, f"{cho}, kỳ {d.ky}")
    _kiem_quyen(mo_ta, diem, da_luu, so_trong_kho)

    gan_nhat = {(d.ky, d.nguon): (d.gia_tri, d.trang_thai) for d in da_luu}
    hang_moi = []
    for d in diem:
        # Tệp lưu số thực, nên phải so bằng số thực.
        so = float(d.gia_tri)
        if gan_nhat.get((d.ky, d.nguon)) == (so, d.trang_thai):
            continue
        gan_nhat[d.ky, d.nguon] = (so, d.trang_thai)
        hang_moi.append([d.ky, so, d.ngay_lay, d.nguon, d.trang_thai])
    if hang_moi:
        _them_hang(thu_muc / f"{mo_ta.ma}.csv", hang_moi)
    return len(hang_moi)


def _kiem_diem(d: Diem, dau_ky: date, cho: str) -> None:
    if not la_so(d.gia_tri):
        raise LoiKhuonMau(f"{cho}: gia_tri phải là một con số hữu hạn")
    ngay_lay = ngay_dau(d.ngay_lay, "ngay")
    if ngay_lay is None:
        raise LoiKhuonMau(f"{cho}: ngay_lay phải là ngày có thật, dạng 2026-12-24")
    if dau_ky > ngay_lay:
        raise LoiKhuonMau(f"{cho}: ky {d.ky} bắt đầu sau ngay_lay {d.ngay_lay}")
    if d.trang_thai not in _TRANG_THAI:
        raise LoiKhuonMau(f"{cho}: trang_thai phải là một trong: {', '.join(_TRANG_THAI)}")


def _kiem_quyen(mo_ta: MoTa, diem: list[Diem], da_luu: list[Diem], so_trong_kho: bool) -> None:
    for nguon in dict.fromkeys(d.nguon for d in diem):
        cho = f"{mo_ta.ma}, nguồn {nguon}"
        muc = mo_ta.quyen.get(nguon)
        if muc is None:
            raise LoiQuyen(f"{cho}: nguồn này không có trong quyen, không ghi")
        if muc == "luu":
            continue
        if muc not in _QUYEN_MOT_KY:
            raise LoiQuyen(f"{cho}: quyền {muc}, không được ghi giá trị")
        if so_trong_kho:
            continue
        moi = [d for d in diem if d.nguon == nguon]
        if len({(d.ky, float(d.gia_tri)) for d in moi}) > 1:
            raise LoiQuyen(f"{cho}: quyền {muc}, mỗi lần chỉ được ghi một giá trị của một kỳ")
        # Không có hai điều kiện dưới thì gọi nhiều lần vẫn chép được cả lịch sử.
        ky = moi[0].ky
        cu = [
            d for i, d in enumerate(da_luu) if d.nguon == nguon and not la_nhan_lai(da_luu[:i], d)
        ]
        ky_da_luu = max((d.ky for d in cu), default=ky)
        if ky < ky_da_luu:
            raise LoiQuyen(f"{cho}: quyền {muc}, đã có kỳ {ky_da_luu} nên không ghi lùi kỳ {ky}")
        ngay_moi = {d.ngay_lay for d in moi}
        for d in cu:
            if d.ngay_lay in ngay_moi and d.ky != ky:
                raise LoiQuyen(
                    f"{cho}: quyền {muc}, ngày lấy {d.ngay_lay} đã có kỳ {d.ky}"
                    f" nên không ghi thêm kỳ {ky}"
                )


def _them_hang(tep: Path, hang: list[list]) -> None:
    khoi = io.StringIO()
    viet = csv.writer(khoi, lineterminator="\n")
    if not tep.exists():
        viet.writerow(_COT)
    viet.writerows(hang)
    them_cuoi(tep, khoi.getvalue().encode("utf-8"))
