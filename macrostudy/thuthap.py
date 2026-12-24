"""Đưa số vào kho: tự tải nguồn công khai, và nhận số phiên Claude lấy qua kết nối."""

import json
import re
import unicodedata
from collections import Counter, defaultdict
from collections.abc import Callable, Iterator
from dataclasses import dataclass, replace
from datetime import UTC, date, datetime
from pathlib import Path

from macrostudy import riengtu, tai
from macrostudy.chuoi import (
    Diem,
    LoiKhuonMau,
    LoiQuyen,
    MoTa,
    doc,
    doc_mo_ta,
    ghi_them,
    la_chu,
    la_so,
    moi_nhat,
    ngay_dau,
)
from macrostudy.kiemtra import ky_mong_doi, qua_cu, xet
from macrostudy.nguon import NGUON
from macrostudy.phien import DangChay, bao_thieu, da_lay, doc_dang_chay, ghi_dang_chay
from macrostudy.tai import ThieuNguon

_BAT_THUONG = "số bất thường, chờ nguồn thứ hai"
_VO_LY = "số vô lý"
# Kết quả của một mục trong lệnh nhap, viết đúng như phần đứng sau "Mục 1".
_NHAN, _KHONG_GHI, _TU_CHOI = ", ", ": KHÔNG GHI. ", ": TỪ CHỐI. "
_TRUONG_NHAP = ("chuoi", "ky", "gia_tri", "nguon", "tra_ve")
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


@dataclass
class MoiTruong:
    """Mọi thứ bên ngoài mà các lệnh chạm tới."""

    goc: Path
    hom_nay: date
    lay: Callable[..., str] = tai.lay
    lay_repo: Callable[[Path], dict] = riengtu.lay_tu_github
    in_ra: Callable[[str], None] = print

    @property
    def du_lieu(self) -> Path:
        return self.goc / "dulieu"

    @property
    def dang_chay(self) -> Path:
        return self.goc / "tam" / "dang-chay.json"

    def doc_mo_ta(self) -> dict[str, MoTa]:
        return doc_mo_ta(self.goc / "cauhinh" / "chuoi")


def ly_do_qua_cu(mt: MoiTruong, mo_ta: MoTa) -> str:
    """Rỗng khi số trong kho còn mới. Tệp số liệu hỏng thì trả lời báo của tệp đó."""
    try:
        dang_co = moi_nhat(mo_ta.ma, mt.du_lieu)
    except LoiKhuonMau as loi:
        return str(loi)
    if not qua_cu(mo_ta, dang_co, mt.hom_nay):
        return ""
    can_co = f"đáng lẽ đã có kỳ {ky_mong_doi(mo_ta, mt.hom_nay)}"
    return (
        f"số quá cũ, đang có kỳ {dang_co.ky}, {can_co}" if dang_co else f"chưa có số nào, {can_co}"
    )


def viet_so(so: float) -> str:
    return f"{so:.12g}".replace(".", ",")


def ten_loi(loi: Exception) -> str:
    return f"lỗi ngoài dự tính ({type(loi).__name__})"


def doc_danh_sach(tep: Path, moc_cap: Callable[[list], dict] | None = None) -> list:
    """Danh sách trong một tệp JSON. `moc_cap` là `object_pairs_hook` của `json.loads`."""
    try:
        noi_dung = json.loads(tep.read_bytes().decode("utf-8"), object_pairs_hook=moc_cap)
    except OSError as loi:
        raise LoiKhuonMau(f"Không mở được tệp {tep.name}") from loi
    except LoiKhuonMau as loi:
        raise LoiKhuonMau(f"{tep.name}: {loi}") from loi
    except (ValueError, RecursionError) as loi:
        raise LoiKhuonMau(f"{tep.name}: không phải JSON hợp lệ") from loi
    if not isinstance(noi_dung, list) or not noi_dung:
        raise LoiKhuonMau(f"{tep.name}: phải là một danh sách có ít nhất một mục")
    return noi_dung


def _nguon_cong_khai(mo_ta: MoTa) -> list[str]:
    return [n for n, quyen in mo_ta.quyen.items() if n in NGUON and quyen != "chi_xem"]


def _nguon_ket_noi(mo_ta: MoTa) -> list[str]:
    return [
        n
        for n, quyen in mo_ta.quyen.items()
        if n in mo_ta.lay_qua and n not in NGUON and quyen != "chi_xem"
    ]


# --- tai ---


def chay_tai(mt: MoiTruong, trang_quet: dict[str, dict]) -> int:
    dc = DangChay(mt.hom_nay.isoformat())
    # Ghi bản trống ngay: hỏng giữa chừng thì bước `tai` đã chạy buổi sáng không còn được tính.
    ghi_dang_chay(dc, mt.dang_chay)
    lay = _moi_dia_chi_mot_lan(mt.lay)
    so_dong, co_loi = 0, False
    for mo_ta in mt.doc_mo_ta().values():
        them, loi = _tai_chuoi(mt, mo_ta, lay, dc)
        so_dong += them
        co_loi |= loi
    for ten, trang in trang_quet.items():
        co_loi |= _tai_trang_quet(mt, ten, trang, lay, dc)
    dc.buoc.append("tai")
    ghi_dang_chay(dc, mt.dang_chay)
    mt.in_ra(
        f"Xong bước tai: còn thiếu {len(dc.thieu)} mục, thêm {so_dong} dòng số liệu."
        " Việc tiếp theo: chạy can-nhap."
    )
    return 1 if co_loi else 0


def _moi_dia_chi_mot_lan(lay: Callable[..., str]) -> Callable[..., str]:
    """Bọc `lay` để mỗi yêu cầu chỉ gửi một lần, kể cả khi nguồn đã từ chối."""
    da_tai: dict[tuple, str | ThieuNguon] = {}

    def lay_mot_lan(url: str, dau_hieu: str, json_gui: dict | None = None) -> str:
        khoa = (url, dau_hieu, json.dumps(json_gui, sort_keys=True))
        if khoa not in da_tai:
            try:
                da_tai[khoa] = lay(url, dau_hieu, json_gui=json_gui)
            except ThieuNguon as loi:
                da_tai[khoa] = loi
        ket_qua = da_tai[khoa]
        if isinstance(ket_qua, ThieuNguon):
            raise ket_qua
        return ket_qua

    return lay_mot_lan


def _tai_chuoi(
    mt: MoiTruong, mo_ta: MoTa, lay: Callable[..., str], dc: DangChay
) -> tuple[int, bool]:
    """Thử lần lượt các nguồn công khai. Trả (số dòng đã thêm, có mục bị từ chối hoặc lỗi)."""
    so_dong, co_loi = 0, False
    ghi_chu: list[str] = []
    ly_do_cho = ""
    dang_cho: set[str] = set()  # các nguồn vừa đưa số bất thường trong lần tải này
    for nguon in _nguon_cong_khai(mo_ta):
        if mo_ta.ma not in NGUON[nguon].URL:
            ghi_chu.append(f"{nguon}: chương trình chưa có cách đọc chuỗi này")
            continue
        try:
            diem, bo_qua = _tai_diem(mt, mo_ta, nguon, lay)
        except ThieuNguon as loi:
            ghi_chu.append(f"{nguon}: {loi.ly_do}")
            continue
        except Exception as loi:  # một nguồn hỏng kiểu lạ không được chặn các chuỗi khác
            ghi_chu.append(f"{nguon}: {ten_loi(loi)}")
            co_loi = True
            continue
        try:
            kq = _xet_va_ghi(mt, mo_ta, diem)
        except (LoiKhuonMau, LoiQuyen) as loi:
            ghi_chu.append(str(loi))
            co_loi = True
            continue
        so_dong += kq.so_dong
        co_loi |= kq.co_so_bi_chan
        ghi_chu += [*bo_qua, *kq.ghi_chu]
        if kq.trang_thai == "chan":
            continue
        if kq.trang_thai == "cho_xac_nhan":
            dang_cho.add(nguon)
        dong = doc(mo_ta.ma, mt.du_lieu)
        ky_da_nhan = max((d.ky for d in dong if d.trang_thai == "nhan"), default="")
        # Số lạ đã nằm trong kho từ trước cũng tính, nếu nó mới hơn mọi số được nhận.
        con_cho = [
            d for d in _con_cho(mo_ta, dong, kq.diem.ky) if d.nguon in dang_cho or d.ky > ky_da_nhan
        ]
        if not con_cho:
            da_lay(dc, mo_ta.ma)
            ghi_chu.append(ly_do_qua_cu(mt, mo_ta))
            luu_y = "; ".join(filter(None, ghi_chu))
            mt.in_ra(
                f"{mo_ta.ma}: đã lấy, kỳ mới nhất {kq.diem.ky} từ {nguon}, thêm {so_dong} dòng."
                + (f" Lưu ý: {luu_y}." if luu_y else "")
            )
            return so_dong, co_loi
        ly_do_cho = _ly_do_cho(mo_ta, con_cho[0], dong)

    ket_noi = _nguon_ket_noi(mo_ta)
    if ket_noi:
        ghi_chu.append(f"chưa nhận số nào qua kết nối {', '.join(ket_noi)}")
    ly_do = "; ".join(filter(None, [ly_do_cho, *ghi_chu]))
    ly_do = ly_do or "không có nguồn nào chương trình lấy được và được phép ghi"
    bao_thieu(dc, mo_ta.ma, ly_do)
    mt.in_ra(
        f"{mo_ta.ma}: CHƯA LẤY ĐƯỢC. {ly_do}."
        + (" Chạy can-nhap để xem cách lấy." if ket_noi else "")
    )
    return so_dong, co_loi


def _tai_diem(
    mt: MoiTruong, mo_ta: MoTa, nguon: str, lay: Callable[..., str]
) -> tuple[list[Diem], list[str]]:
    """(các điểm dùng được, lời báo về các kỳ bị bỏ). Không còn điểm nào thì ThieuNguon."""
    cac_diem = NGUON[nguon].lay_diem(mo_ta.ma, mt.hom_nay, lay)
    dung_duoc, bo_qua = [], []
    for d in cac_diem:
        loi = _loi_ky(mo_ta, d.ky, mt.hom_nay)
        if loi:
            bo_qua.append(f"{nguon}: không lấy, {loi}")
        else:
            dung_duoc.append(d)
    if not dung_duoc:
        raise ThieuNguon(nguon, _loi_ky(mo_ta, cac_diem[0].ky, mt.hom_nay))
    if mo_ta.quyen[nguon] != "luu":
        dung_duoc = [max(dung_duoc, key=lambda d: d.ky)]
    return dung_duoc, bo_qua


def _loi_ky(mo_ta: MoTa, ky: str, hom_nay: date) -> str:
    """Rỗng khi kỳ đúng dạng và đã kết thúc. Riêng số theo ngày thì nhận cả của hôm nay."""
    dau_ky = ngay_dau(ky, mo_ta.tan_suat)
    if dau_ky is None:
        return f"kỳ {ky!r} không đúng dạng của chuỗi có tan_suat là {mo_ta.tan_suat}"
    if mo_ta.tan_suat == "ngay":
        return f"kỳ {ky} nằm sau hôm nay" if dau_ky > hom_nay else ""
    ky_da_xong = ky_mong_doi(replace(mo_ta, tre_cong_bo_ngay=0), hom_nay)
    if dau_ky > ngay_dau(ky_da_xong, mo_ta.tan_suat):
        return f"kỳ {ky} chưa kết thúc, đây là số tạm"
    return ""


def _tai_trang_quet(
    mt: MoiTruong, ten: str, trang: dict, lay: Callable[..., str], dc: DangChay
) -> bool:
    """Tải một trang chính sách vào `tam/quet/` cho phiên đọc. Trả True khi có lỗi lạ."""
    ma, tep = f"quet:{ten}", mt.goc / "tam" / "quet" / f"{ten}.txt"
    # Bản tải lần trước còn nằm đó thì phiên sẽ đọc nhầm là của hôm nay.
    tep.unlink(missing_ok=True)
    try:
        noi_dung = lay(trang["url"], trang["dau_hieu"])
    except Exception as loi:
        thieu_nguon = isinstance(loi, ThieuNguon)
        ly_do = str(loi) if thieu_nguon else ten_loi(loi)
        bao_thieu(dc, ma, ly_do)
        mt.in_ra(f"{ma}: KHÔNG MỞ ĐƯỢC. {ly_do}.")
        return not thieu_nguon
    tep.parent.mkdir(parents=True, exist_ok=True)
    tep.write_bytes(noi_dung.encode("utf-8"))
    da_lay(dc, ma)
    mt.in_ra(f"{ma}: đã tải, đọc ở tam/quet/{ten}.txt.")
    return False


# --- Xét và ghi, dùng chung cho tai và nhap ---


@dataclass(frozen=True)
class _KetQua:
    diem: Diem  # điểm mới nhất vừa xét
    trang_thai: str  # "nhan" | "cho_xac_nhan" | "chan"
    ly_do: str
    so_dong: int
    ghi_chu: list[str]
    co_so_bi_chan: bool = False


def _xet_va_ghi(mt: MoiTruong, mo_ta: MoTa, cac_diem: list[Diem]) -> _KetQua:
    """Xét các điểm của một nguồn, kỳ cũ trước, rồi ghi. Số vô lý thì không ghi.

    Điểm mới xác nhận được số đang chờ của nguồn khác thì số đó cũng được nhận, bằng dòng mới.
    """
    hom_nay = mt.hom_nay.isoformat()
    dong = doc(mo_ta.ma, mt.du_lieu)
    moi_nhat = cac_diem[-1]
    giu = _so_da_ghi_hom_nay(mo_ta, moi_nhat.nguon, dong, hom_nay)
    if giu and giu.ky != moi_nhat.ky:
        ghi_chu = f"{giu.nguon}: hôm nay đã lấy kỳ {giu.ky}, giữ nguyên"
        return _KetQua(giu, "nhan", ghi_chu, 0, [ghi_chu])

    moi, nhan_lai, ghi_chu, bi_chan = [], [], [], False
    for d in sorted(cac_diem, key=lambda d: d.ky):
        cu = _dong_cuoi(dong, d.ky).get(d.nguon)
        if cu and (cu.gia_tri, cu.trang_thai) == (d.gia_tri, "nhan"):
            trang_thai, ly_do = "nhan", "đã có trong kho"
        else:
            trang_thai, ly_do = _xet(mo_ta, d, dong)
        if trang_thai == "chan":
            ghi_chu.append(f"{d.nguon}: {_VO_LY}, không ghi: {ly_do}")
            bi_chan = True
            continue
        d = replace(d, trang_thai=trang_thai)
        if cu is None or (cu.gia_tri, cu.trang_thai) != (d.gia_tri, trang_thai):
            moi.append(d)
            dong.append(d)
        for kia in _dong_cuoi(dong, d.ky).values():
            if kia.trang_thai == "cho_xac_nhan" and _xet(mo_ta, kia, dong)[0] == "nhan":
                nhan_lai.append(replace(kia, trang_thai="nhan", ngay_lay=hom_nay))
                dong.append(nhan_lai[-1])

    cho_cu = [m.ky for m in moi if m.trang_thai == "cho_xac_nhan" and m.ky != d.ky]
    if cho_cu:
        ghi_chu.append(f"{d.nguon}: số bất thường ở kỳ cũ, chờ xác nhận: {', '.join(cho_cu)}")
    so_dong = ghi_them(mo_ta, moi, mt.du_lieu)
    for m in nhan_lai:
        try:
            so_dong += ghi_them(mo_ta, [m], mt.du_lieu)
        except LoiQuyen as loi:
            ghi_chu.append(f"số đang chờ của {m.nguon} đã được xác nhận nhưng không ghi lại: {loi}")
    return _KetQua(d, trang_thai, ly_do, so_dong, ghi_chu, bi_chan)


def _so_da_ghi_hom_nay(mo_ta: MoTa, nguon: str, dong: list[Diem], hom_nay: str) -> Diem | None:
    """Số hôm nay đã nhận từ nguồn này, nếu mỗi ngày nó chỉ được ghi một kỳ."""
    if mo_ta.quyen[nguon] == "luu":
        return None
    da_ghi = (d for d in dong if (d.nguon, d.ngay_lay, d.trang_thai) == (nguon, hom_nay, "nhan"))
    return next(da_ghi, None)


def _dong_cuoi(dong: list[Diem], ky: str) -> dict[str, Diem]:
    """Dòng ghi sau cùng của mỗi nguồn cho kỳ này."""
    return {d.nguon: d for d in dong if d.ky == ky}


def _xet(mo_ta: MoTa, moi: Diem, dong: list[Diem]) -> tuple[str, str]:
    """`kiemtra.xet`, so với kỳ được nhận gần nhất TRƯỚC kỳ này và mọi nguồn khác có cùng kỳ."""
    cac_ky_truoc = [d for d in dong if d.trang_thai == "nhan" and d.ky < moi.ky]
    truoc = max(reversed(cac_ky_truoc), key=lambda d: d.ky, default=None)
    nguon_khac = [d for d in _dong_cuoi(dong, moi.ky).values() if d.nguon != moi.nguon]
    for doi_chieu in nguon_khac or [None]:
        trang_thai, ly_do = xet(mo_ta, moi, truoc, doi_chieu)
        if trang_thai != "cho_xac_nhan":
            break
    return trang_thai, ly_do


def _con_cho(mo_ta: MoTa, dong: list[Diem], tu_ky: str) -> list[Diem]:
    """Các số từ kỳ `tu_ky` trở đi mà vẫn chưa nguồn nào xác nhận."""
    cuoi = {(d.ky, d.nguon): d for d in dong if d.ky >= tu_ky}
    return [
        d
        for d in cuoi.values()
        if d.trang_thai == "cho_xac_nhan" and _xet(mo_ta, d, dong)[0] == "cho_xac_nhan"
    ]


def _ly_do_cho(mo_ta: MoTa, d: Diem, dong: list[Diem]) -> str:
    return f"{_BAT_THUONG}: {_xet(mo_ta, d, dong)[1]}"


# --- can-nhap ---


def chay_can_nhap(mt: MoiTruong) -> int:
    dc = doc_dang_chay(mt.dang_chay, mt.hom_nay)
    if "tai" not in dc.buoc:
        mt.in_ra("Hôm nay chưa chạy xong bước tai. Chạy tai trước, rồi chạy lại can-nhap.")
        return 1
    can_lay, het_duong = [], []
    for mo_ta in mt.doc_mo_ta().values():
        ly_do = dc.thieu.get(mo_ta.ma, "chưa lấy được")
        if mo_ta.ma in dc.lay_duoc:
            ly_do = ly_do_qua_cu(mt, mo_ta)
            if not ly_do:
                continue
        try:
            dong = doc(mo_ta.ma, mt.du_lieu)
        except LoiKhuonMau as loi:
            het_duong.append(f"{mo_ta.ma}: phải sửa tệp số liệu trước. {loi}.")
            continue
        ky_can = ky_mong_doi(mo_ta, mt.hom_nay)
        vua_dua_so_la = {d.nguon for d in _con_cho(mo_ta, dong, "") if d.ngay_lay == dc.ngay}
        # Mỗi ngày các nguồn này chỉ được ghi một kỳ, mà hôm nay đã ghi một kỳ quá cũ.
        het_luot = {
            n: d.ky
            for n in _nguon_ket_noi(mo_ta)
            if (d := _so_da_ghi_hom_nay(mo_ta, n, dong, dc.ngay)) and d.ky < ky_can
        }
        cac_nguon = [n for n in _nguon_ket_noi(mo_ta) if n not in {*vua_dua_so_la, *het_luot}]
        if not cac_nguon:
            da_ghi = "; ".join(f"{n} hôm nay đã ghi kỳ {ky}" for n, ky in het_luot.items())
            het_duong.append(
                f"{mo_ta.ma}: không còn nguồn nào để thử hôm nay{da_ghi and f' ({da_ghi})'},"
                f" để thiếu, lấy lại vào ngày khác. Lý do: {ly_do}."
            )
        for nguon in cac_nguon:
            du_phong = f" (dự phòng khi {cac_nguon[0]} không được)" if nguon != cac_nguon[0] else ""
            can_lay.append(
                f"{mo_ta.ma}: lấy từ {nguon}{du_phong}, {_cach_goi(mo_ta.lay_qua[nguon])}."
                f" Kỳ mong đợi: {ky_can} hoặc mới hơn. Lý do: {ly_do}."
            )
    for dong in [*can_lay, *het_duong]:
        mt.in_ra(dong)
    if can_lay:
        mt.in_ra(
            "Việc tiếp theo: gọi các công cụ trên, mỗi nguồn một lần, ghi kết quả vào một tệp"
            f" JSON gồm các mục có {', '.join(_TRUONG_NHAP)}, rồi chạy nhap <tệp>."
            " tra_ve là nguyên văn công cụ trả về, để dạng chữ."
        )
    else:
        mt.in_ra("Không còn chuỗi nào lấy thêm được qua kết nối. Việc tiếp theo: chạy su-kien.")
    return 0


def _cach_goi(cach: dict) -> str:
    chu = f"công cụ {cach['cong_cu']}, tham số {_ve_json(cach['tham_so'])}"
    if "truong" in cach:
        chu += f", số nằm ở trường {cach['truong']}"
    if "loc" in cach:
        chu += f", chỉ lấy ở mục có {_ve_json(cach['loc'])}"
    return chu


def _ve_json(gia_tri: dict) -> str:
    # YAML tự đổi 2026-12-01 không có ngoặc kép thành kiểu ngày, mà JSON không có kiểu này.
    return json.dumps(
        gia_tri,
        ensure_ascii=False,
        default=lambda g: g.isoformat() if isinstance(g, date) else str(g),
    )


# --- nhap ---


def chay_nhap(mt: MoiTruong, tep: Path) -> int:
    cac_muc = doc_danh_sach(tep)
    cac_mo_ta = mt.doc_mo_ta()
    dc = doc_dang_chay(mt.dang_chay, mt.hom_nay)
    if "tai" not in dc.buoc:
        mt.in_ra("Lưu ý: hôm nay chưa chạy xong bước tai. Chạy tai xong thì phải nhập lại tệp này.")
    khong_ro = _cap_co_nhieu_so(cac_muc)
    dem = Counter()
    for thu_tu, muc in enumerate(cac_muc, 1):
        try:
            mo_ta, diem = _doc_muc(muc, cac_mo_ta, khong_ro, mt.hom_nay)
            ket_qua, loi_bao = _nhan_muc(mt, mo_ta, diem, dc)
        except (LoiKhuonMau, LoiQuyen) as loi:
            ket_qua, loi_bao = _TU_CHOI, str(loi)
        dem[ket_qua] += 1
        mt.in_ra(f"Mục {thu_tu}{ket_qua}{loi_bao}.")
    ghi_dang_chay(dc, mt.dang_chay)
    mt.in_ra(
        f"Xong nhap: {dem[_NHAN]} mục được nhận, {dem[_KHONG_GHI]} mục không ghi,"
        f" {dem[_TU_CHOI]} mục bị từ chối. Việc tiếp theo: "
        + (
            "lấy lại đúng số cho các mục bị từ chối."
            if dem[_TU_CHOI]
            else "chạy lại can-nhap để xem còn thiếu gì."
        )
    )
    return 1 if dem[_TU_CHOI] else 0


def _cap_co_nhieu_so(cac_muc: list) -> set[tuple[str, str]]:
    """Các cặp (chuỗi, nguồn) xuất hiện với nhiều kỳ hoặc nhiều số khác nhau trong tệp."""
    so_cua = defaultdict(set)
    for muc in cac_muc:
        if isinstance(muc, dict):
            cap = str(muc.get("chuoi")), str(muc.get("nguon"))
            so_cua[cap].add((repr(muc.get("ky")), repr(muc.get("gia_tri"))))
    return {cap for cap, cac_so in so_cua.items() if len(cac_so) > 1}


def _doc_muc(
    muc: object, cac_mo_ta: dict[str, MoTa], khong_ro: set[tuple[str, str]], hom_nay: date
) -> tuple[MoTa, Diem]:
    """Kiểm một mục của tệp nhập. Lời báo lỗi không bao giờ nhắc lại nội dung của `tra_ve`."""
    _kiem_truong(muc)
    ma, ky, gia_tri, nguon, tra_ve = (muc[t] for t in _TRUONG_NHAP)
    cho = f"{ma[:40]!r} từ {nguon[:40]!r}"
    mo_ta = cac_mo_ta.get(ma)
    if mo_ta is None:
        raise LoiKhuonMau(f"{cho}: chuỗi này không có trong cauhinh/chuoi")
    if nguon in NGUON:
        raise LoiKhuonMau(f"{cho}: nguồn công khai do chương trình tự tải, không nhận số gõ vào")
    if nguon not in _nguon_ket_noi(mo_ta):
        raise LoiKhuonMau(f"{cho}: chuỗi này không khai cách lấy và được phép ghi từ nguồn đó")
    if (ma, nguon) in khong_ro:
        raise LoiKhuonMau(f"{cho}: tệp có nhiều kỳ hoặc nhiều số cho cặp này, chỉ được để một mục")
    loi = _loi_ky(mo_ta, ky, hom_nay)
    if loi:
        raise LoiKhuonMau(f"{cho}: {loi}")
    try:
        co_so = _co_trong_tra_ve(json.loads(tra_ve), mo_ta, ky, gia_tri, mo_ta.lay_qua[nguon])
    except (ValueError, RecursionError):
        # `from None`: lỗi gốc của json giữ nguyên văn `tra_ve`.
        raise LoiKhuonMau(f"{cho}: tra_ve không phải JSON đọc được") from None
    if not co_so:
        raise LoiKhuonMau(
            f"{cho}: không thấy số {viet_so(gia_tri)} của kỳ {ky} trong tra_ve;"
            " phải chép đúng số và đúng kỳ công cụ trả về"
        )
    return mo_ta, Diem(ky, float(gia_tri), hom_nay.isoformat(), nguon, "nhan")


def _kiem_truong(muc: object) -> None:
    if not isinstance(muc, dict):
        raise LoiKhuonMau(f"mỗi mục phải gồm các trường {', '.join(_TRUONG_NHAP)}")
    lech = muc.keys() ^ set(_TRUONG_NHAP)
    if lech:
        raise LoiKhuonMau(f"thiếu hoặc thừa trường: {', '.join(sorted(lech))}")
    loi = [
        f"{t} phải là chữ và không để trống" for t in ("chuoi", "ky", "nguon") if not la_chu(muc[t])
    ]
    if not la_so(muc["gia_tri"]):
        loi.append("gia_tri phải là một con số, không để trong ngoặc kép")
    if not isinstance(muc["tra_ve"], str):
        loi.append("tra_ve phải là nguyên văn công cụ trả về, để dạng chữ")
    if loi:
        raise LoiKhuonMau("; ".join(loi))


def _nhan_muc(mt: MoiTruong, mo_ta: MoTa, moi: Diem, dc: DangChay) -> tuple[str, str]:
    """Xét, ghi và cập nhật trạng thái hôm nay. Trả (kết quả, lời báo)."""
    ma, so = mo_ta.ma, f"{viet_so(moi.gia_tri)} của kỳ {moi.ky} từ {moi.nguon}"
    ky_can = ky_mong_doi(mo_ta, mt.hom_nay)
    # Nguồn chỉ được ghi một kỳ mỗi ngày: nhận nhầm kỳ cũ là hôm nay không ghi được kỳ đúng nữa.
    if (
        mo_ta.quyen[moi.nguon] != "luu"
        and moi.ky < ky_can
        and not _xac_nhan_so_dang_cho(mo_ta, moi, doc(ma, mt.du_lieu))
    ):
        raise LoiKhuonMau(
            f"{ma}, {so}: số quá cũ, cần kỳ {ky_can} hoặc mới hơn;"
            " nguồn chưa có kỳ đó thì cứ để thiếu"
        )
    kq = _xet_va_ghi(mt, mo_ta, [moi])
    da_co = ma in dc.lay_duoc
    if kq.trang_thai == "chan":
        if not da_co:
            bao_thieu(dc, ma, f"{_VO_LY}: {kq.ly_do}")
        return _TU_CHOI, f"{ma}, {so}: {_VO_LY}. {kq.ly_do}"

    dong = doc(ma, mt.du_lieu)
    co_ky_moi_hon = any(d.trang_thai == "nhan" and d.ky > kq.diem.ky for d in dong)
    if kq.diem.ky != moi.ky:
        ket_qua = _KHONG_GHI
        loi_bao = f"{ma}: không lưu số {so}. {kq.ly_do}; muốn lấy kỳ khác thì để ngày khác"
    else:
        ket_qua, viec = _NHAN, "đã ghi" if kq.so_dong else "kho đã có"
        loi_bao = "; ".join([f"{ma}: {viec} {so}", *kq.ghi_chu])
    if da_co and (kq.trang_thai == "nhan" or co_ky_moi_hon):
        return ket_qua, loi_bao
    con_cho = _con_cho(mo_ta, dong, kq.diem.ky)
    if not con_cho:
        da_lay(dc, ma)
        return ket_qua, loi_bao
    ly_do = _ly_do_cho(mo_ta, con_cho[0], dong)
    bao_thieu(dc, ma, ly_do)
    return ket_qua, f"{loi_bao}; chuỗi vẫn tính là THIẾU, {ly_do}"


def _xac_nhan_so_dang_cho(mo_ta: MoTa, moi: Diem, dong: list[Diem]) -> bool:
    return any(
        kia.trang_thai == "cho_xac_nhan"
        and kia.nguon != moi.nguon
        and _xet(mo_ta, kia, [*dong, moi])[0] == "nhan"
        for kia in _dong_cuoi(dong, moi.ky).values()
    )


# --- Tìm số trong nguyên văn công cụ trả về ---


def _co_trong_tra_ve(tra_ve: object, mo_ta: MoTa, ky: str, gia_tri: float, cach: dict) -> bool:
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
