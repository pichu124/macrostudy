"""Mô tả các chuỗi số, đọc và ghi thêm dữ liệu. Không có hàm nào sửa dòng đã ghi."""

import csv
import io
import math
import re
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
_TRUONG_LAY_QUA = {"cong_cu": str, "tham_so": dict, "truong": str, "loc": dict, "dang_ngay": str}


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


def _la_so(gia_tri: object) -> bool:
    if isinstance(gia_tri, bool) or not isinstance(gia_tri, (int, float)):
        return False
    try:
        return math.isfinite(gia_tri)
    except OverflowError:
        return False


def _la_chu(gia_tri: object) -> bool:
    return isinstance(gia_tri, str) and gia_tri.strip() != ""


def _la_ky(ky: object, tan_suat: str) -> bool:
    if not isinstance(ky, str) or not re.fullmatch(_KHUON_KY[tan_suat], ky):
        return False
    ngay = {"ngay": ky, "thang": f"{ky}-01"}.get(tan_suat, f"{ky[:4]}-01-01")
    try:
        date.fromisoformat(ngay)
    except ValueError:
        return False
    return True


# --- Mô tả ---


def doc_mo_ta(thu_muc: Path) -> dict[str, MoTa]:
    if not thu_muc.is_dir():
        raise LoiKhuonMau(f"Không thấy thư mục mô tả chuỗi số: {thu_muc}")
    mo_ta: dict[str, MoTa] = {}
    tep_cua: dict[str, str] = {}
    for tep in sorted(thu_muc.glob("*.yaml")):
        noi_dung = _doc_yaml(tep)
        loi = _loi_mo_ta(noi_dung)
        if loi:
            raise LoiKhuonMau(f"{tep.name}: {'; '.join(loi)}")
        mt = MoTa(**noi_dung)
        if mt.ma in mo_ta:
            raise LoiKhuonMau(f"{tep.name}: ma {mt.ma} đã dùng ở {tep_cua[mt.ma]}")
        mo_ta[mt.ma] = mt
        tep_cua[mt.ma] = tep.name
    return mo_ta


def _doc_yaml(tep: Path) -> dict:
    try:
        noi_dung = yaml.safe_load(tep.read_bytes())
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

    if not isinstance(m["ma"], str) or not re.fullmatch(r"[a-z0-9_]+", m["ma"]):
        loi.append("ma chỉ được gồm chữ thường không dấu, số và dấu gạch dưới")
    for ten in ("ten", "don_vi"):
        if not _la_chu(m[ten]):
            loi.append(f"{ten} phải là chữ và không để trống")
    for ten, cho_phep in (("tan_suat", tuple(_KHUON_KY)), ("kieu", _KIEU)):
        if m[ten] not in cho_phep:
            loi.append(f"{ten} phải là một trong: {', '.join(cho_phep)}")

    khong_phai_so = [t for t in ("thap", "cao", "buoc_bat_thuong") if not _la_so(m[t])]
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
        if not _la_chu(nguon):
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
            loi.append(f"{cho}: phải có cong_cu và tham_so")
            continue
        loi += [f"{cho}: thiếu {t}" for t in ("cong_cu", "tham_so") if t not in cach]
        for ten, gia_tri in cach.items():
            kieu = _TRUONG_LAY_QUA.get(ten)
            if kieu is None:
                loi.append(f"{cho}: trường lạ {ten}")
            elif kieu is str and not _la_chu(gia_tri):
                loi.append(f"{cho}: {ten} phải là chữ và không để trống")
            elif kieu is dict and not isinstance(gia_tri, dict):
                loi.append(f"{cho}: {ten} phải gồm các cặp 'tên: giá trị'")
    return loi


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
    if not any(_la_ky(ky, tan_suat) for tan_suat in _KHUON_KY):
        raise LoiKhuonMau(f"{cho}: ky {ky!r} không đúng dạng")
    _kiem_diem(d, cho)
    return d


def moi_nhat(ma: str, thu_muc: Path) -> Diem | None:
    """Dòng `nhan` ghi sau cùng của kỳ lớn nhất."""
    da_nhan = [d for d in doc(ma, thu_muc) if d.trang_thai == "nhan"]
    if not da_nhan:
        return None
    ky = max(d.ky for d in da_nhan)
    return [d for d in da_nhan if d.ky == ky][-1]


def ghi_them(mo_ta: MoTa, diem: list[Diem], thu_muc: Path) -> int:
    """Thêm các điểm chưa có, trả số dòng đã thêm. Một điểm sai thì không ghi điểm nào."""
    da_luu = doc(mo_ta.ma, thu_muc)
    for d in da_luu:
        if not _la_ky(d.ky, mo_ta.tan_suat):
            raise LoiKhuonMau(
                f"{mo_ta.ma}.csv đang có kỳ {d.ky}, không khớp tan_suat {mo_ta.tan_suat}"
            )
    for d in diem:
        cho = f"{mo_ta.ma}, nguồn {d.nguon}"
        if not _la_ky(d.ky, mo_ta.tan_suat):
            raise LoiKhuonMau(f"{cho}: ky {d.ky!r} không khớp tan_suat {mo_ta.tan_suat}")
        _kiem_diem(d, f"{cho}, kỳ {d.ky}")
    _kiem_quyen(mo_ta, diem, da_luu)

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


def _kiem_diem(d: Diem, cho: str) -> None:
    if not _la_so(d.gia_tri):
        raise LoiKhuonMau(f"{cho}: gia_tri phải là một con số hữu hạn")
    if not _la_ky(d.ngay_lay, "ngay"):
        raise LoiKhuonMau(f"{cho}: ngay_lay phải là ngày có thật, dạng 2026-12-24")
    if d.trang_thai not in _TRANG_THAI:
        raise LoiKhuonMau(f"{cho}: trang_thai phải là một trong: {', '.join(_TRANG_THAI)}")


def _kiem_quyen(mo_ta: MoTa, diem: list[Diem], da_luu: list[Diem]) -> None:
    for nguon in dict.fromkeys(d.nguon for d in diem):
        cho = f"{mo_ta.ma}, nguồn {nguon}"
        muc = mo_ta.quyen.get(nguon)
        if muc is None:
            raise LoiQuyen(f"{cho}: nguồn này không có trong quyen, không ghi")
        if muc == "luu":
            continue
        if muc not in _QUYEN_MOT_KY:
            raise LoiQuyen(f"{cho}: quyền {muc}, không được ghi giá trị")
        cac_ky = {d.ky for d in diem if d.nguon == nguon}
        if len(cac_ky) > 1:
            raise LoiQuyen(f"{cho}: quyền {muc}, mỗi lần chỉ được ghi một kỳ")
        # Cho ghi lùi thì gọi nhiều lần vẫn chép được cả lịch sử.
        ky = cac_ky.pop()
        ky_da_luu = max((d.ky for d in da_luu if d.nguon == nguon), default=ky)
        if ky < ky_da_luu:
            raise LoiQuyen(f"{cho}: quyền {muc}, đã có kỳ {ky_da_luu} nên không ghi lùi kỳ {ky}")


def _them_hang(tep: Path, hang: list[list]) -> None:
    khoi = io.StringIO()
    viet = csv.writer(khoi, lineterminator="\n")
    tep.parent.mkdir(parents=True, exist_ok=True)
    with tep.open("a+b") as f:
        if f.tell() == 0:
            viet.writerow(_COT)
        else:
            f.seek(-1, io.SEEK_END)
            if f.read(1) != b"\n":
                khoi.write("\n")
        viet.writerows(hang)
        f.write(khoi.getvalue().encode("utf-8"))
