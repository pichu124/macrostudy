"""Đưa số vào kho: tự tải nguồn công khai, và nhận số phiên Claude lấy qua kết nối."""

import json
from collections import Counter, defaultdict
from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

from macrostudy import riengtu, tai
from macrostudy.cauhinh import CauHinh, dong_de_dong_y
from macrostudy.chuoi import (
    KHUON_HOM_NAY,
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
    so_hien_hanh,
    thu_tu_uu_tien,
)
from macrostudy.kiemtra import khop_nhau, ky_mong_doi, qua_cu, xet
from macrostudy.nguon import NGUON
from macrostudy.phien import (
    DangChay,
    LanChay,
    bao_thieu,
    cac_lan_hoan_tat_truoc,
    da_lay,
    doc_dang_chay,
    ghi_dang_chay,
)
from macrostudy.quet import can_lui_toi, de_doc, ly_do_chua_du, ngay_cu_nhat
from macrostudy.tai import ThieuNguon
from macrostudy.trave import cac_so

_BAT_THUONG = "số bất thường, chờ nguồn thứ hai"
_VO_LY = "số vô lý"
_DA_DONG_Y = "chủ app đã đồng ý số này"
# Kết quả của một mục trong lệnh nhap, viết đúng như phần đứng sau "Mục 1".
_NHAN, _KHONG_GHI, _TU_CHOI = ", ", ": KHÔNG GHI. ", ": TỪ CHỐI. "
_TRUONG_NHAP = ("chuoi", "ky", "gia_tri", "nguon", "tra_ve")

type _DongY = frozenset[tuple[str, str, float]]  # như `CauHinh.so_da_dong_y`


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
        dang_co = moi_nhat(mo_ta, mt.du_lieu)
    except LoiKhuonMau as loi:
        return str(loi)
    if not qua_cu(mo_ta, dang_co, mt.hom_nay):
        return ""
    can_co = f"đáng lẽ đã có kỳ {ky_mong_doi(mo_ta, mt.hom_nay)}"
    return (
        f"số quá cũ, đang có kỳ {dang_co.ky}, {can_co}" if dang_co else f"chưa có số nào, {can_co}"
    )


def kiem_cho_luu(mt: MoiTruong, tep: Path) -> None:
    """Tệp vừa lấy về mà để trong kho thì phải ở tam/, thư mục duy nhất không bị commit."""
    that, goc = tep.resolve(), mt.goc.resolve()
    if that.is_relative_to(goc) and not that.is_relative_to(goc / "tam"):
        raise LoiKhuonMau(f"{tep.name} nằm trong kho mà ngoài tam/. Hãy lưu tệp vừa lấy vào tam/")


def viet_so(so: float) -> str:
    return f"{so:.12g}".replace(".", ",")


def ten_loi(loi: Exception) -> str:
    return f"lỗi ngoài dự tính ({type(loi).__name__})"


def doc_danh_sach(
    tep: Path,
    moc_cap: Callable[[list], dict] | None = None,
    khi_rong: str = "phải là một danh sách có ít nhất một mục",
) -> list:
    """Danh sách trong một tệp JSON. `moc_cap` là `object_pairs_hook` của `json.loads`."""
    try:
        noi_dung = json.loads(tep.read_bytes().decode("utf-8"), object_pairs_hook=moc_cap)
    except OSError as loi:
        raise LoiKhuonMau(f"Không mở được tệp {tep.name}") from loi
    except LoiKhuonMau as loi:
        raise LoiKhuonMau(f"{tep.name}: {loi}") from loi
    except (ValueError, RecursionError) as loi:
        raise LoiKhuonMau(f"{tep.name}: không phải JSON hợp lệ") from loi
    if not isinstance(noi_dung, list):
        raise LoiKhuonMau(f"{tep.name}: phải là một danh sách")
    if not noi_dung:
        raise LoiKhuonMau(f"{tep.name}: {khi_rong}")
    return noi_dung


def _nguon_cong_khai(mo_ta: MoTa) -> list[str]:
    return [n for n, quyen in mo_ta.quyen.items() if n in NGUON and quyen != "chi_xem"]


def _doc_duoc(mo_ta: MoTa, nguon: str) -> bool:
    """Chương trình đã có cách đọc chuỗi này từ nguồn công khai đó."""
    return mo_ta.ma in NGUON[nguon].URL


def _nguon_ket_noi(mo_ta: MoTa) -> list[str]:
    return [
        n
        for n, quyen in mo_ta.quyen.items()
        if n in mo_ta.lay_qua and n not in NGUON and quyen != "chi_xem"
    ]


# --- tai ---


def chay_tai(mt: MoiTruong, ch: CauHinh) -> int:
    dc = DangChay(mt.hom_nay.isoformat())
    # Ghi bản trống ngay: hỏng giữa chừng thì bước `tai` đã chạy buổi sáng không còn được tính.
    ghi_dang_chay(dc, mt.dang_chay)
    cac_lan = cac_lan_hoan_tat_truoc(mt.goc / "lanchay", mt.hom_nay)
    lay = _moi_dia_chi_mot_lan(mt.lay)
    so_dong, co_loi = 0, False
    for mo_ta in mt.doc_mo_ta().values():
        them, loi = _tai_chuoi(mt, mo_ta, lay, dc, ch.so_da_dong_y)
        so_dong += them
        co_loi |= loi
    for ten, trang in ch.trang_quet.items():
        co_loi |= _tai_trang_quet(mt, ten, trang, lay, dc, cac_lan)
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
    mt: MoiTruong, mo_ta: MoTa, lay: Callable[..., str], dc: DangChay, dong_y: _DongY
) -> tuple[int, bool]:
    """Thử lần lượt các nguồn công khai cho tới khi có số mới.

    Trả (số dòng đã thêm, có mục bị từ chối hoặc lỗi).
    """
    so_dong, co_loi = 0, False
    ghi_chu: list[str] = []
    ly_do_cho = ""
    dang_cho: set[str] = set()  # các nguồn vừa đưa số bất thường trong lần tải này
    da_nhan: dict[str, str] = {}  # nguồn -> kỳ mới nhất vừa được nhận
    for nguon in _nguon_cong_khai(mo_ta):
        if not _doc_duoc(mo_ta, nguon):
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
            kq = _xet_va_ghi(mt, mo_ta, diem, dong_y)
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
        else:
            da_nhan[nguon] = kq.diem.ky
        dong = doc(mo_ta.ma, mt.du_lieu)
        # Số lạ đã nằm trong kho từ trước cũng tính, nếu nó mới hơn mọi số được nhận.
        con_cho = [
            d
            for d in _con_cho(mo_ta, dong, max([kq.diem.ky, *da_nhan.values()]), dong_y)
            if d.nguon in dang_cho or d.ky > _ky_da_nhan(dong)
        ]
        ly_do_cho = _ly_do_cho(mt, mo_ta, con_cho[0], dong, dong_y) if con_cho else ""
        if not con_cho and not ly_do_qua_cu(mt, mo_ta):
            break

    if da_nhan and not ly_do_cho:
        nguon = max(da_nhan, key=da_nhan.get)
        ghi_chu += [f"{n}: mới có kỳ {ky}" for n, ky in da_nhan.items() if n != nguon]
        luu_y = "; ".join(filter(None, [*ghi_chu, ly_do_qua_cu(mt, mo_ta)]))
        da_lay(dc, mo_ta.ma)
        mt.in_ra(
            f"{mo_ta.ma}: đã lấy, kỳ mới nhất {da_nhan[nguon]} từ {nguon}, thêm {so_dong} dòng."
            + (f" Lưu ý: {luu_y}." if luu_y else "")
        )
        return so_dong, co_loi

    try:
        ly_do_cho = ly_do_cho or _ly_do_cho_trong_kho(mt, mo_ta, dong_y)
    except LoiKhuonMau as loi:
        ghi_chu.append(str(loi))
        co_loi = True
    if ghi_chu:
        dc.nguon_loi[mo_ta.ma] = "; ".join(ghi_chu)
    ket_noi = _nguon_ket_noi(mo_ta)
    if ket_noi:
        ghi_chu.append(f"chưa nhận số nào qua kết nối {', '.join(ket_noi)}")
    ly_do = "; ".join(filter(None, dict.fromkeys([ly_do_cho, *ghi_chu])))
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
    mt: MoiTruong,
    ten: str,
    trang: dict,
    lay: Callable[..., str],
    dc: DangChay,
    cac_lan: list[LanChay],
) -> bool:
    """Tải một trang chính sách vào `tam/quet/` cho phiên đọc. Trả True khi có lỗi lạ.

    Danh sách chưa lùi đủ xa thì vẫn để lại tệp, nhưng trang bị tính là thiếu.
    """
    ma, tep = f"quet:{ten}", mt.goc / "tam" / "quet" / f"{ten}.txt"
    # Bản tải lần trước còn nằm đó thì phiên sẽ đọc nhầm là của hôm nay.
    tep.unlink(missing_ok=True)
    try:
        noi_dung = lay(trang["url"], trang["dau_hieu"])
        chu = de_doc(noi_dung, trang["url"])
    except Exception as loi:
        thieu_nguon = isinstance(loi, ThieuNguon)
        ly_do = str(loi) if thieu_nguon else ten_loi(loi)
        bao_thieu(dc, ma, ly_do)
        mt.in_ra(f"{ma}: KHÔNG MỞ ĐƯỢC. {ly_do}.")
        return not thieu_nguon
    tep.parent.mkdir(parents=True, exist_ok=True)
    tep.write_bytes(chu.encode("utf-8"))
    if ngay_cu_nhat(noi_dung, trang, mt.hom_nay):
        dc.trang_da_mo.append(ma)
    can_toi = can_lui_toi(ma, cac_lan, mt.hom_nay)
    ly_do = ly_do_chua_du(noi_dung, trang, can_toi, mt.hom_nay)
    if ly_do:
        bao_thieu(dc, ma, ly_do)
    else:
        da_lay(dc, ma)
    tinh_thieu = f" Vẫn tính là THIẾU: {ly_do}." if ly_do else ""
    mt.in_ra(f"{ma}: đã tải, đọc ở tam/quet/{ten}.txt.{tinh_thieu}")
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


def _xet_va_ghi(mt: MoiTruong, mo_ta: MoTa, cac_diem: list[Diem], dong_y: _DongY) -> _KetQua:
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
            trang_thai, ly_do = _xet(mo_ta, d, dong, dong_y)
        if ly_do == _DA_DONG_Y:
            ghi_chu.append(f"{d.nguon}: kỳ {d.ky}, {ly_do}")
        if trang_thai == "chan":
            ghi_chu.append(f"{d.nguon}: {_VO_LY}, không ghi: {ly_do}")
            bi_chan = True
            continue
        d = replace(d, trang_thai=trang_thai)
        if cu is None or (cu.gia_tri, cu.trang_thai) != (d.gia_tri, trang_thai):
            moi.append(d)
            dong.append(d)
        for kia in _dong_cuoi(dong, d.ky).values():
            if kia.trang_thai == "cho_xac_nhan" and _xet(mo_ta, kia, dong, dong_y)[0] == "nhan":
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
    for m in moi:
        if m.trang_thai == "nhan":
            ghi_chu += _lech_nguon_khac(mo_ta, m, dong)
    return _KetQua(d, trang_thai, ly_do, so_dong, ghi_chu, bi_chan)


def _lech_nguon_khac(mo_ta: MoTa, vua_nhan: Diem, dong: list[Diem]) -> list[str]:
    """Lời nhắc khi nguồn khác có số được nhận cho cùng kỳ mà không khớp. Không giữ số lại:
    số trước và sau khi được sửa khác nhau là chuyện thường."""
    cung_ky = [d for d in dong if d.ky == vua_nhan.ky and d.trang_thai == "nhan"]
    dang_dung = so_hien_hanh(mo_ta, cung_ky)
    loi_nhac = []
    for kia in _dong_cuoi(cung_ky, vua_nhan.ky).values():
        if khop_nhau(vua_nhan, kia):
            continue
        # Nguồn ưu tiên đứng sau, để nhập theo thứ tự nào thì lời cũng như nhau.
        chinh, phu = sorted((vua_nhan, kia), key=lambda d: thu_tu_uu_tien(mo_ta, d.nguon))
        loi_nhac.append(
            f"kỳ {kia.ky}: {phu.nguon} ghi {viet_so(phu.gia_tri)} còn {chinh.nguon} ghi"
            f" {viet_so(chinh.gia_tri)}, dùng số của {dang_dung.nguon}"
        )
    return loi_nhac


def _so_da_ghi_hom_nay(mo_ta: MoTa, nguon: str, dong: list[Diem], hom_nay: str) -> Diem | None:
    """Số hôm nay đã nhận từ nguồn này, nếu mỗi ngày nó chỉ được ghi một kỳ."""
    if mo_ta.quyen[nguon] == "luu":
        return None
    da_ghi = (d for d in dong if (d.nguon, d.ngay_lay, d.trang_thai) == (nguon, hom_nay, "nhan"))
    return next(da_ghi, None)


def _dong_cuoi(dong: list[Diem], ky: str) -> dict[str, Diem]:
    """Dòng ghi sau cùng của mỗi nguồn cho kỳ này."""
    return {d.nguon: d for d in dong if d.ky == ky}


def _xet(mo_ta: MoTa, moi: Diem, dong: list[Diem], dong_y: _DongY) -> tuple[str, str]:
    """`kiemtra.xet`, so với kỳ được nhận gần nhất TRƯỚC kỳ này và mọi nguồn khác có cùng kỳ.

    Số bất thường mà chủ app đã đồng ý thì tính là được nhận, cả khi nó là kỳ trước để so.
    """

    def da_dong_y(d: Diem) -> bool:
        return (mo_ta.ma, d.ky, d.gia_tri) in dong_y

    cac_ky_truoc = [d for d in dong if d.ky < moi.ky and (d.trang_thai == "nhan" or da_dong_y(d))]
    truoc = so_hien_hanh(mo_ta, cac_ky_truoc)
    nguon_khac = [d for d in _dong_cuoi(dong, moi.ky).values() if d.nguon != moi.nguon]
    for doi_chieu in nguon_khac or [None]:
        trang_thai, ly_do = xet(mo_ta, moi, truoc, doi_chieu)
        if trang_thai != "cho_xac_nhan":
            return trang_thai, ly_do
    return ("nhan", _DA_DONG_Y) if da_dong_y(moi) else (trang_thai, ly_do)


def _con_cho(mo_ta: MoTa, dong: list[Diem], tu_ky: str, dong_y: _DongY) -> list[Diem]:
    """Các số từ kỳ `tu_ky` trở đi mà vẫn chưa nguồn nào xác nhận, chủ app cũng chưa đồng ý.

    Chủ app đã đồng ý số của một nguồn thì số khác của nguồn kia cho kỳ đó không còn phải chờ.
    """
    cuoi = {(d.ky, d.nguon): d for d in dong if d.ky >= tu_ky}
    ky_da_chon = {d.ky for d in cuoi.values() if (mo_ta.ma, d.ky, d.gia_tri) in dong_y}
    return [
        d
        for d in cuoi.values()
        if d.trang_thai == "cho_xac_nhan"
        and d.ky not in ky_da_chon
        and _xet(mo_ta, d, dong, dong_y)[0] == "cho_xac_nhan"
    ]


def _ky_da_nhan(dong: list[Diem]) -> str:
    return max((d.ky for d in dong if d.trang_thai == "nhan"), default="")


def _ly_do_cho(mt: MoiTruong, mo_ta: MoTa, d: Diem, dong: list[Diem], dong_y: _DongY) -> str:
    """Vì sao số này còn phải chờ, kèm lối ra khi không trông được vào nguồn khác."""
    ly_do = _xet(mo_ta, d, dong, dong_y)[1]
    da_dong_y_so_cu = any((ma, ky) == (mo_ta.ma, d.ky) for ma, ky, _ in dong_y)
    dong_moi = f"nguyên dòng {dong_de_dong_y(mo_ta.ma, d.ky, d.gia_tri)}"
    viec = (
        f"THAY dòng cũ của kỳ {d.ky} bằng {dong_moi} ở"
        if da_dong_y_so_cu
        else f"chép {dong_moi} vào"
    )
    loi_ra = (
        f"Nếu giá đã thật sự sang mức mới thì chủ app {viec} da_dong_y_so trong cauhinh/app.yaml,"
        " rồi chạy lại từ bước tai"
    )
    cong_khai = [n for n in _nguon_cong_khai(mo_ta) if _doc_duoc(mo_ta, n)]
    if not {*cong_khai, *_nguon_ket_noi(mo_ta)} - {d.nguon}:
        return f"số bất thường: {ly_do}, nhưng chuỗi này chỉ có một nguồn là {d.nguon}. {loi_ra}"
    # Lần đầu thì chưa in, để nguồn thứ hai còn cơ hội kiểm.
    cho_tu_lan_truoc = any(
        cu.trang_thai == "cho_xac_nhan"
        and cu.ky > _ky_da_nhan(dong)
        and cu.ngay_lay < mt.hom_nay.isoformat()
        for cu in dong
    )
    ly_do = f"{_BAT_THUONG}: {ly_do}"
    return f"{ly_do}. {loi_ra}" if cho_tu_lan_truoc or da_dong_y_so_cu else ly_do


def _ly_do_cho_trong_kho(mt: MoiTruong, mo_ta: MoTa, dong_y: _DongY) -> str:
    """Lời báo cho số đang chờ mới nhất. Rỗng khi mọi số chờ đều cũ hơn số được nhận."""
    dong = doc(mo_ta.ma, mt.du_lieu)
    con_cho = _con_cho(mo_ta, dong, _ky_da_nhan(dong), dong_y)
    if not con_cho:
        return ""
    return _ly_do_cho(mt, mo_ta, max(con_cho, key=lambda d: d.ky), dong, dong_y)


# --- can-nhap ---


def chay_can_nhap(mt: MoiTruong, ch: CauHinh) -> int:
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
        # Số chờ mà đã có kỳ mới hơn được nhận thì không còn cản gì.
        con_cho = _con_cho(mo_ta, dong, _ky_da_nhan(dong), ch.so_da_dong_y)
        vua_dua_so_la = {d.nguon for d in con_cho if d.ngay_lay == dc.ngay}
        het_luot = _nguon_het_luot(mo_ta, dong, bool(con_cho), ky_can, dc)
        cac_nguon = [n for n in _nguon_ket_noi(mo_ta) if n not in {*vua_dua_so_la, *het_luot}]
        if not cac_nguon:
            da_thu = "; ".join(["không còn nguồn nào để thử hôm nay", *het_luot.values()])
            het_duong.append(
                f"{mo_ta.ma}: {da_thu}, để thiếu, lấy lại vào ngày khác. Lý do: {ly_do}."
            )
        for nguon in cac_nguon:
            cach = mo_ta.lay_qua[nguon]
            du_phong = f" (dự phòng khi {cac_nguon[0]} không được)" if nguon != cac_nguon[0] else ""
            he_so = cach.get("he_so", 1)
            so_tho = f", chép số thô, chương trình tự nhân {viet_so(he_so)}" if he_so != 1 else ""
            can_lay.append(
                f"{mo_ta.ma}: lấy từ {nguon}{du_phong}, công cụ {cach['cong_cu']},"
                f" tham số {_dien_ngay(_ve_json(cach['tham_so']), mt.hom_nay)},"
                f" số ở {_cho_co_so(cach)}{so_tho}."
                f" Kỳ mong đợi: {ky_can} hoặc mới hơn."
                f" Lý do: {'; '.join([ly_do, *het_luot.values()])}."
            )
    for dong in [*can_lay, *het_duong]:
        mt.in_ra(dong)
    if can_lay:
        mt.in_ra(
            "Việc tiếp theo: gọi các công cụ trên, mỗi nguồn một lần, ghi kết quả vào tệp"
            f" tam/nhap.json là một danh sách các mục có {', '.join(_TRUONG_NHAP)}; tra_ve là"
            " nguyên văn công cụ trả về, để dạng chữ. Rồi chạy nhap tam/nhap.json. Công cụ không"
            " gọi được hoặc không trả số thì bỏ mục đó, để thiếu, không thử lại quá một lần. Không"
            " có mục nào để nhập thì chạy tiếp su-kien."
        )
    else:
        mt.in_ra("Không còn chuỗi nào lấy thêm được qua kết nối. Việc tiếp theo: chạy su-kien.")
    return 0


def _nguon_het_luot(
    mo_ta: MoTa, dong: list[Diem], con_so_cho: bool, ky_can: str, dc: DangChay
) -> dict[str, str]:
    """Các nguồn mà hôm nay hỏi lại cũng không được gì hơn -> vì sao."""
    het_luot = {}
    for n in _nguon_ket_noi(mo_ta):
        ky_da_hoi = dc.da_hoi.get(f"{mo_ta.ma}/{n}")
        da_ghi = _so_da_ghi_hom_nay(mo_ta, n, dong, dc.ngay)
        # Kỳ đủ mới mà không còn số nào chờ là chủ app vừa đồng ý số lạ: phải nhập lại số đó.
        if ky_da_hoi and (ky_da_hoi < ky_can or con_so_cho):
            het_luot[n] = f"hôm nay đã hỏi {n}, mới có kỳ {ky_da_hoi}"
        elif dc.bi_tu_choi.count(f"{mo_ta.ma}/{n}") > 1:
            het_luot[n] = f"hôm nay đã hỏi {n}, số bị từ chối hai lần"
        elif da_ghi and da_ghi.ky < ky_can:  # mỗi ngày nguồn này chỉ được ghi một kỳ
            het_luot[n] = f"{n} hôm nay đã ghi kỳ {da_ghi.ky}"
    return het_luot


def _cho_co_so(cach: dict) -> str:
    chu = f"trường {cach['truong']}, kỳ ở trường {cach['truong_ky']}"
    if "dang_ngay" in cach:
        chu += f" viết kiểu {cach['dang_ngay']}"
    return f"{chu}, chỉ lấy ở mục có {_ve_json(cach['loc'])}"


def _dien_ngay(chu: str, hom_nay: date) -> str:
    return KHUON_HOM_NAY.sub(
        lambda khop: (hom_nay - timedelta(days=int(khop[1] or 0))).isoformat(), chu
    )


def _ve_json(gia_tri: dict) -> str:
    # YAML tự đổi 2026-12-01 không có ngoặc kép thành kiểu ngày, mà JSON không có kiểu này.
    return json.dumps(
        gia_tri,
        ensure_ascii=False,
        default=lambda g: g.isoformat() if isinstance(g, date) else str(g),
    )


# --- nhap ---


def chay_nhap(mt: MoiTruong, ch: CauHinh, tep: Path) -> int:
    kiem_cho_luu(mt, tep)
    cac_muc = doc_danh_sach(
        tep,
        khi_rong="không có mục nào để nhập. Chuỗi chưa lấy được thì để thiếu, chạy tiếp su-kien",
    )
    cac_mo_ta = mt.doc_mo_ta()
    dc = doc_dang_chay(mt.dang_chay, mt.hom_nay)
    if "tai" not in dc.buoc:
        mt.in_ra("Lưu ý: hôm nay chưa chạy xong bước tai. Chạy tai xong thì phải nhập lại tệp này.")
    khong_ro = _cap_co_nhieu_so(cac_muc)
    dem = Counter()
    vua_tu_choi, nen_lay_lai = set(), False
    for thu_tu, muc in enumerate(cac_muc, 1):
        ma, nguon = _cap(muc)
        khoa = f"{ma}/{nguon}"
        try:
            mo_ta, diem, so_tho, ky_moi_nhat = _doc_muc(muc, cac_mo_ta, khong_ro, mt.hom_nay)
            ket_qua, loi_bao = _nhan_muc(mt, mo_ta, diem, so_tho, ky_moi_nhat, dc, ch.so_da_dong_y)
        except (LoiKhuonMau, LoiQuyen) as loi:
            ket_qua, loi_bao = _TU_CHOI, str(loi)
        if ket_qua != _TU_CHOI:
            dc.da_hoi[khoa] = ky_moi_nhat
        elif khoa in dc.bi_tu_choi:
            loi_bao += ". Đã bị từ chối hai lần, để thiếu, hôm nay không hỏi lại nguồn này"
        else:
            nen_lay_lai = True
        # Tên lạ thì không lưu: đó có thể là chữ bất kỳ chép từ công cụ.
        if ket_qua == _TU_CHOI and ma in cac_mo_ta and nguon in cac_mo_ta[ma].lay_qua:
            vua_tu_choi.add(khoa)
        dem[ket_qua] += 1
        mt.in_ra(f"Mục {thu_tu}{ket_qua}{loi_bao}.")
    dc.bi_tu_choi += sorted(vua_tu_choi)
    ghi_dang_chay(dc, mt.dang_chay)
    viec = (
        "lấy lại đúng số cho các mục bị từ chối"
        if nen_lay_lai
        else "chạy lại can-nhap để xem còn thiếu gì"
    )
    if dem[_KHONG_GHI]:
        viec += "; mục không ghi thì cứ để thiếu, hôm nay không cần hỏi lại nguồn đó"
    mt.in_ra(
        f"Xong nhap: {dem[_NHAN]} mục được nhận, {dem[_KHONG_GHI]} mục không ghi,"
        f" {dem[_TU_CHOI]} mục bị từ chối. Việc tiếp theo: {viec}."
    )
    return 1 if dem[_TU_CHOI] else 0


def _cap(muc: object) -> tuple[str, str]:
    """(chuỗi, nguồn) của một mục chưa kiểm khuôn mẫu."""
    return (str(muc.get("chuoi")), str(muc.get("nguon"))) if isinstance(muc, dict) else ("", "")


def _cap_co_nhieu_so(cac_muc: list) -> set[tuple[str, str]]:
    """Các cặp (chuỗi, nguồn) xuất hiện với nhiều kỳ hoặc nhiều số khác nhau trong tệp."""
    so_cua = defaultdict(set)
    for muc in cac_muc:
        if isinstance(muc, dict):
            so_cua[_cap(muc)].add((repr(muc.get("ky")), repr(muc.get("gia_tri"))))
    return {cap for cap, cac_so in so_cua.items() if len(cac_so) > 1}


def _doc_muc(
    muc: object, cac_mo_ta: dict[str, MoTa], khong_ro: set[tuple[str, str]], hom_nay: date
) -> tuple[MoTa, Diem, str, str]:
    """Trả (mô tả chuỗi, điểm, lời nhắc số thô, kỳ mới nhất dùng được trong `tra_ve`).

    Điểm mang số đã nhân `he_so`; lời nhắc số thô rỗng khi không phải nhân.
    Lời báo lỗi không bao giờ nhắc lại nội dung của `tra_ve`.
    """
    _kiem_truong(muc)
    ma, ky, gia_tri, nguon, tra_ve = (muc[t] for t in _TRUONG_NHAP)
    cho = f"{ma[:40]!r} từ {nguon[:40]!r}"
    mo_ta = cac_mo_ta.get(ma)
    if mo_ta is None:
        raise LoiKhuonMau(f"{cho}: chuỗi này không có trong cauhinh/chuoi")
    if nguon in NGUON:
        raise LoiKhuonMau(f"{cho}: nguồn công khai do chương trình tự tải, không nhận số gõ vào")
    if nguon not in _nguon_ket_noi(mo_ta):
        raise LoiKhuonMau(
            f"{cho}: chuỗi này không được lấy từ nguồn đó; chạy can-nhap để xem các nguồn được dùng"
        )
    if (ma, nguon) in khong_ro:
        raise LoiKhuonMau(f"{cho}: tệp có nhiều kỳ hoặc nhiều số cho cặp này, chỉ được để một mục")
    loi = _loi_ky(mo_ta, ky, hom_nay)
    if loi:
        raise LoiKhuonMau(f"{cho}: {loi}")
    cach = mo_ta.lay_qua[nguon]
    try:
        so_cua = cac_so(json.loads(tra_ve), cach, mo_ta.tan_suat)
    except (ValueError, RecursionError):
        # `from None`: lỗi gốc của json giữ nguyên văn `tra_ve`.
        raise LoiKhuonMau(f"{cho}: tra_ve không phải JSON đọc được") from None
    tho, he_so = float(gia_tri), cach.get("he_so", 1)
    # Nhân trên cách viết thập phân: 0.07 × 100 là 7, còn nhân số thực thì ra 7.000000000000001.
    so = float(Decimal(str(tho)) * Decimal(str(he_so)))
    so_tho = f" (số thô {viet_so(tho)} nhân {viet_so(he_so)})" if he_so != 1 else ""
    so_dung_cho = so_cua.get(ky, set())
    if tho not in so_dung_cho:
        raise LoiKhuonMau(
            f"{cho}: không thấy số {viet_so(so)}{so_tho} của kỳ {ky} ở {_cho_co_so(cach)};"
            " phải chép đúng số và đúng kỳ công cụ trả về"
        )
    if len(so_dung_cho) > 1:
        raise LoiKhuonMau(
            f"{cho}: có {len(so_dung_cho)} số khác nhau cho kỳ {ky} ở {_cho_co_so(cach)}; khai"
            " chưa đủ để chọn một số, cần thêm loc trong tệp của chuỗi này ở cauhinh/chuoi"
        )
    # Số của hôm nay có thể chưa chốt: được nhập, nhưng không được chặn kỳ đã kết thúc.
    ky_moi_nhat = max(
        k
        for k in so_cua
        if k == ky or (k != hom_nay.isoformat() and not _loi_ky(mo_ta, k, hom_nay))
    )
    return mo_ta, Diem(ky, so, hom_nay.isoformat(), nguon, "nhan"), so_tho, ky_moi_nhat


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


def _nhan_muc(
    mt: MoiTruong,
    mo_ta: MoTa,
    moi: Diem,
    so_tho: str,
    ky_moi_nhat: str,
    dc: DangChay,
    dong_y: _DongY,
) -> tuple[str, str]:
    """Xét, ghi và cập nhật trạng thái hôm nay. Trả (kết quả, lời báo)."""
    ma, so = mo_ta.ma, f"{viet_so(moi.gia_tri)}{so_tho} của kỳ {moi.ky} từ {moi.nguon}"
    vua_nhap = f"; số vừa nhập: {so}" if so_tho else ""
    ky_can = ky_mong_doi(mo_ta, mt.hom_nay)

    def bao_dang_cho(*ly_do: str) -> None:
        # Nguồn công khai hỏng thì phải nói: đáng lẽ nó xác nhận được số đang chờ.
        bao_thieu(dc, ma, "; ".join(filter(None, [*ly_do, dc.nguon_loi.get(ma)])))

    # Nguồn chỉ được ghi một kỳ mỗi ngày: nhận nhầm kỳ cũ là hôm nay không ghi được kỳ đúng nữa.
    if mo_ta.quyen[moi.nguon] != "luu" and not _xac_nhan_so_dang_cho(
        mo_ta, moi, doc(ma, mt.du_lieu), dong_y
    ):
        if moi.ky < ky_moi_nhat and ky_moi_nhat >= ky_can:
            raise LoiKhuonMau(
                f"{ma}, {so}: công cụ đã trả kỳ mới hơn, hãy nhập kỳ mới nhất là {ky_moi_nhat}"
            )
        if moi.ky < ky_can:
            ly_do = f"số quá cũ: {moi.nguon} mới có kỳ {ky_moi_nhat}, cần kỳ {ky_can}"
            if ma not in dc.lay_duoc:
                if ly_do_cho := _ly_do_cho_trong_kho(mt, mo_ta, dong_y):
                    bao_dang_cho(ly_do_cho, ly_do)
                else:
                    bao_thieu(dc, ma, ly_do)
            return _KHONG_GHI, f"{ma}, {so}: {ly_do}"
    kq = _xet_va_ghi(mt, mo_ta, [moi], dong_y)
    da_co = ma in dc.lay_duoc
    if kq.trang_thai == "chan":
        if not da_co:
            bao_thieu(dc, ma, f"{_VO_LY}: {kq.ly_do}{vua_nhap}")
        return _TU_CHOI, f"{ma}, {so}: {_VO_LY}. {kq.ly_do}"

    if kq.diem.ky != moi.ky:
        ket_qua = _KHONG_GHI
        loi_bao = f"{ma}: không lưu số {so}. {kq.ly_do}; muốn lấy kỳ khác thì để ngày khác"
    else:
        ket_qua, viec = _NHAN, "đã ghi" if kq.so_dong else "kho đã có"
        loi_bao = "; ".join([f"{ma}: {viec} {so}", *kq.ghi_chu])
    # Tính số chờ đúng như can-nhap, nếu không thì can-nhap cứ bảo hỏi lại nguồn này.
    ly_do = _ly_do_cho_trong_kho(mt, mo_ta, dong_y)
    if ly_do and not (da_co and kq.trang_thai == "nhan"):
        bao_dang_cho(ly_do + vua_nhap)
        return ket_qua, f"{loi_bao}; chuỗi vẫn tính là THIẾU, {ly_do}"
    da_lay(dc, ma)
    if kq.trang_thai == "cho_xac_nhan":
        loi_bao += "; số này bất thường, còn chờ xác nhận"
    return ket_qua, loi_bao


def _xac_nhan_so_dang_cho(mo_ta: MoTa, moi: Diem, dong: list[Diem], dong_y: _DongY) -> bool:
    return any(
        kia.ky == moi.ky
        and kia.nguon != moi.nguon
        and _xet(mo_ta, kia, [*dong, moi], dong_y)[0] == "nhan"
        for kia in _con_cho(mo_ta, dong, moi.ky, dong_y)
    )
