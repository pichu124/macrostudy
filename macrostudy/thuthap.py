"""Đưa số vào kho: tự tải nguồn công khai, và nhận số phiên Claude lấy qua kết nối."""

import json
from collections import Counter, defaultdict
from collections.abc import Callable, Iterable, Set
from dataclasses import dataclass, replace
from datetime import date, timedelta
from decimal import Decimal
from itertools import pairwise, takewhile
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
    la_nhan_lai,
    la_so,
    moi_nhat,
    ngay_dau,
    so_hien_hanh,
    thu_tu_uu_tien,
)
from macrostudy.kiemtra import hop_ly, khop_nhau, ky_mong_doi, lech_don_vi, qua_cu, xet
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
from macrostudy.quet import can_lui_toi, de_doc, khoang_ngay, la_ban_cu, ly_do_chua_du
from macrostudy.tai import ThieuNguon
from macrostudy.trave import cac_so

_BAT_THUONG = "số bất thường, chờ nguồn thứ hai"
_VO_LY = "số vô lý"
_DA_DONG_Y = "chủ app đã đồng ý số này"
_SO_CUA_NAM_KHAC = "có thể là số của năm khác hay mã khác"
# Hai nơi chép cùng một bảng lãi suất vào hai lúc thì lệch vài bậc 0,1 là thường.
_LECH_HAI_NOI = 0.3
# Số ngày làm việc liền nhau có giá giống hệt nhau thì coi là nguồn đứng yên.
_NGAY_DUNG_YEN = 5
# Kết quả của một mục trong lệnh nhap, viết đúng như phần đứng sau "Mục 1".
_NHAN, _KHONG_GHI, _TU_CHOI = ", ", ": KHÔNG GHI. ", ": TỪ CHỐI. "
_TRUONG_NHAP = ("chuoi", "ky", "gia_tri", "nguon", "tra_ve")
# Việc của phiên sau khi lấy xong số; bỏ qua thì tuần nào cũng thành không có gì mới.
DOC_TIN_ROI_SU_KIEN = (
    "đọc các tệp trong tam/quet/ và tìm tin chính trị, ghi sự kiện và bằng chứng mới,"
    " rồi chạy su-kien"
)

type _DongY = frozenset[tuple[str, str, float]]  # như `CauHinh.so_da_dong_y`


@dataclass
class MoiTruong:
    """Mọi thứ bên ngoài mà các lệnh chạm tới."""

    goc: Path
    hom_nay: date
    lay: Callable[..., str] = tai.lay
    lay_repo: Callable[[Path], dict] = riengtu.lay_tu_github
    in_ra: Callable[[str], None] = print
    cong_khai: bool = False  # repo công khai mà chủ app đã đồng ý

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


def ly_do_chua_co(mt: MoiTruong, dc: DangChay, mo_ta: MoTa) -> str:
    """Rỗng khi hôm nay đã lấy được chuỗi này và số còn mới."""
    if mo_ta.ma not in dc.lay_duoc:
        return dc.thieu.get(mo_ta.ma, "hôm nay chưa lấy số")
    ly_do = ly_do_qua_cu(mt, mo_ta)
    if not ly_do:
        return ""
    # Tệp số liệu hỏng thì hai bên cùng một lời.
    return "; ".join(dict.fromkeys([ly_do, *_cac_ly_do_tu_choi(dc, mo_ta.ma)]))


def _cac_ly_do_tu_choi(dc: DangChay, ma: str) -> list[str]:
    """Của các nguồn vừa bị từ chối: có khi chính đó mới là chỗ phải sửa."""
    return [ly_do for khoa, ly_do in dc.ly_do_tu_choi.items() if khoa.startswith(f"{ma}/")]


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
        raise LoiKhuonMau(
            f"Không mở được tệp {tep.absolute()}. Hãy chạy ở thư mục gốc của repo"
        ) from loi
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
        so_dong += them + _nhan_so_cu_da_dong_y(mt, mo_ta, ch.so_da_dong_y)
        co_loi |= loi
        for loi_nhac in _nhac_so_da_sua(mt, mo_ta, ch.so_da_dong_y):
            mt.in_ra(loi_nhac)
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
            moi_nhat = max(diem, key=lambda d: d.ky)
            ly_do = _ly_do_trang_lech_kho(mo_ta, diem, doc(mo_ta.ma, mt.du_lieu))
            if ly_do and (mo_ta.ma, moi_nhat.ky, moi_nhat.gia_tri) not in dong_y:
                viec = _viec_dong_y(mo_ta, moi_nhat, dong_y)
                ghi_chu.append(f"{ly_do}, nên không ghi số nào. Nếu chính kho mới sai thì {viec}")
                co_loi = True
                continue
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
    thua = _ky_cuoi_tuan_thua(mo_ta, [d.ky for d in dung_duoc], mt.hom_nay)
    dung_duoc = [d for d in dung_duoc if d.ky not in thua]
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


def _ky_cuoi_tuan_thua(mo_ta: MoTa, cac_ky: Iterable[str], hom_nay: date) -> set[str]:
    """Các kỳ thứ Bảy, Chủ nhật phải bỏ, vì cùng câu trả lời đã có ngày trong tuần đủ mới.

    Lịch sử giá có dòng Chủ nhật với khối lượng rất thấp. Còn bảng ghi theo ngày gọi, như lãi
    suất tiền gửi, thì ngoài ngày Chủ nhật chỉ có thể sót vài dòng cũ, và số Chủ nhật vẫn dùng.
    """
    if mo_ta.tan_suat != "ngay":
        return set()
    da_toi = {ky for ky in cac_ky if not _loi_ky(mo_ta, ky, hom_nay)}
    cuoi_tuan = {ky for ky in da_toi if date.fromisoformat(ky).isoweekday() > 5}
    ky_can = ky_mong_doi(mo_ta, hom_nay)
    return cuoi_tuan if any(ky >= ky_can for ky in da_toi - cuoi_tuan) else set()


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
    khoang = khoang_ngay(noi_dung, trang, mt.hom_nay)
    if khoang and not la_ban_cu(khoang[1], mt.hom_nay):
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


def _xet_va_ghi(
    mt: MoiTruong,
    mo_ta: MoTa,
    cac_diem: list[Diem],
    dong_y: _DongY,
    ky_truoc: tuple[Diem, ...] = (),
) -> _KetQua:
    """Xét các điểm của một nguồn, kỳ cũ trước, rồi ghi. Số vô lý thì không ghi.

    Điểm mới xác nhận được số đang chờ của nguồn khác thì số đó cũng được nhận, bằng dòng mới.
    `ky_truoc` là các kỳ cũ có trong cùng câu trả lời mà không được ghi, chỉ để so.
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
            trang_thai, ly_do = _xet(mo_ta, d, dong, dong_y, ky_truoc)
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
    da_ghi = (
        d
        for i, d in enumerate(dong)
        if (d.nguon, d.ngay_lay, d.trang_thai) == (nguon, hom_nay, "nhan")
        and not la_nhan_lai(dong[:i], d)
    )
    return next(da_ghi, None)


def _dong_cuoi(dong: list[Diem], ky: str) -> dict[str, Diem]:
    """Dòng ghi sau cùng của mỗi nguồn cho kỳ này."""
    return {d.nguon: d for d in dong if d.ky == ky}


def _xet(
    mo_ta: MoTa, moi: Diem, dong: list[Diem], dong_y: _DongY, ky_truoc: tuple[Diem, ...] = ()
) -> tuple[str, str]:
    """`kiemtra.xet`, so với kỳ được nhận gần nhất TRƯỚC kỳ này và mọi nguồn khác có cùng kỳ.

    So với số đã nhận của chính kỳ này khi chưa có kỳ trước, hoặc khi hai số lệch đơn vị. Nguồn
    đang ghi sai đơn vị ở kỳ trước thì số kỳ này của nó phải chờ, trừ khi `ky_truoc` cho thấy câu
    trả lời hôm nay đã ghi đúng lại kỳ đó.
    Số bất thường mà chủ app đã đồng ý thì tính là được nhận, cả khi nó là kỳ trước để so.
    """

    def da_dong_y(d: Diem) -> bool:
        return (mo_ta.ma, d.ky, d.gia_tri) in dong_y

    cac_ky_truoc = [d for d in dong if d.ky < moi.ky and (d.trang_thai == "nhan" or da_dong_y(d))]
    truoc = so_hien_hanh(mo_ta, cac_ky_truoc)
    da_co = _so_da_nhan(mo_ta, dong, moi.ky)
    if da_co and (truoc is None or lech_don_vi(moi, da_co)):
        truoc = da_co
    cua_nguon = None
    if truoc and truoc.ky < moi.ky:
        cung_ky = [*_dong_cuoi(dong, truoc.ky).values(), *ky_truoc]
        cua_nguon = _dong_cuoi(cung_ky, truoc.ky).get(moi.nguon)
    doi_don_vi = _ly_do_doi_don_vi(cua_nguon, truoc) if cua_nguon else ""
    nguon_khac = [d for d in _dong_cuoi(dong, moi.ky).values() if d.nguon != moi.nguon]
    for doi_chieu in nguon_khac or [None]:
        trang_thai, ly_do = xet(mo_ta, moi, truoc, doi_chieu)
        if trang_thai == "nhan" and doi_don_vi:
            trang_thai, ly_do = "cho_xac_nhan", doi_don_vi
        if trang_thai != "cho_xac_nhan":
            return trang_thai, ly_do
    return ("nhan", _DA_DONG_Y) if da_dong_y(moi) else (trang_thai, ly_do)


def _so_da_nhan(mo_ta: MoTa, dong: list[Diem], ky: str) -> Diem | None:
    return so_hien_hanh(mo_ta, [d for d in dong if d.ky == ky and d.trang_thai == "nhan"])


def _ly_do_doi_don_vi(cua_nguon: Diem, da_nhan: Diem) -> str:
    """Rỗng khi số của nguồn cho một kỳ đã có không lệch đơn vị so với số trong kho."""
    if not lech_don_vi(cua_nguon, da_nhan):
        return ""
    lech = "lệch đúng 10, 100 hay 1000 lần, có thể sai đơn vị"
    return f"{_hai_so(cua_nguon, da_nhan)}, {lech}"


def _hai_so(cua_nguon: Diem, da_nhan: Diem) -> str:
    return (
        f"{cua_nguon.nguon} ghi kỳ {da_nhan.ky} là {viet_so(cua_nguon.gia_tri)} còn kho có"
        f" {viet_so(da_nhan.gia_tri)}"
    )


def _ly_do_lech_kho(mo_ta: MoTa, ky_truoc: tuple[Diem, ...], dong: list[Diem]) -> str:
    """So câu trả lời với kho ở kỳ gần nhất mà cả hai cùng có; rỗng khi không thấy gì lạ.

    Giá đã chốt của một ngày thì không đổi nữa. Số theo tháng, quý hay được sửa lại nên chỉ xét
    đơn vị.
    """
    cap = ((d, _so_da_nhan(mo_ta, dong, d.ky)) for d in ky_truoc)
    d, da_nhan = next((c for c in cap if c[1]), (None, None))
    if da_nhan is None:
        return ""
    if ly_do := _ly_do_doi_don_vi(d, da_nhan):
        return ly_do
    if mo_ta.tan_suat == "ngay" and not _khop_kho(d, da_nhan):
        return f"{_hai_so(d, da_nhan)}, {_SO_CUA_NAM_KHAC}"
    return ""


def _khop_kho(d: Diem, da_nhan: Diem) -> bool:
    lech = round(abs(d.gia_tri - da_nhan.gia_tri), 6)
    return khop_nhau(d, da_nhan) or (d.nguon != da_nhan.nguon and lech <= _LECH_HAI_NOI)


def _ly_do_trang_lech_kho(mo_ta: MoTa, cac_diem: list[Diem], dong: list[Diem]) -> str:
    """Như `_ly_do_lech_kho`, cho trang công khai có cả chuỗi số theo ngày.

    Cơ quan ra số sửa lại một vài ngày là thường. Từ hai ngày trở lên và quá nửa số ngày mà cả hai
    cùng có đều lệch thì là trang của năm khác, hoặc cả trang đã đổi đơn vị.
    """
    if mo_ta.tan_suat != "ngay":
        return ""
    cap = [(d, _so_da_nhan(mo_ta, dong, d.ky)) for d in cac_diem]
    cap = [(d, da_nhan) for d, da_nhan in cap if da_nhan]
    lech = [c for c in cap if not _khop_kho(*c)]
    if len(lech) < 2 or len(lech) * 2 <= len(cap):
        return ""
    moi_nhat = max(lech, key=lambda c: c[0].ky)
    return _ly_do_doi_don_vi(*moi_nhat) or f"{_hai_so(*moi_nhat)}, {_SO_CUA_NAM_KHAC}"


def _ly_do_dung_yen(mo_ta: MoTa, cac_diem: list[Diem], dong: list[Diem]) -> str:
    """Câu trả lời có nhiều ngày giống hệt nhau, dù trước đó giá đổi gần như mỗi kỳ.

    Lãi suất tiền gửi vốn hiếm khi đổi thì không tính. `cac_diem` là mọi kỳ trong câu trả lời.
    """
    if mo_ta.tan_suat != "ngay":
        return ""
    tra_loi = {d.ky: d.gia_tri for d in cac_diem}
    so = {d.ky: d.gia_tri for d in dong if d.trang_thai == "nhan"} | tra_loi
    cac_ky = [k for k in sorted(so) if date.fromisoformat(k).isoweekday() <= 5]
    giong_nhau = list(takewhile(lambda k: so[k] == so[cac_ky[-1]], reversed(cac_ky)))
    truoc = cac_ky[: len(cac_ky) - len(giong_nhau) + 1]
    da_doi = [so[a] != so[b] for a, b in pairwise(truoc)]
    dung_yen = [k for k in giong_nhau if k in tra_loi]
    if len(dung_yen) < _NGAY_DUNG_YEN or len(da_doi) < 3 or sum(da_doi) < 0.8 * len(da_doi):
        return ""
    gia = viet_so(so[dung_yen[0]])
    return (
        f"{len(dung_yen)} ngày từ {dung_yen[-1]} tới {dung_yen[0]} đều ghi {gia}"
        " trong khi trước đó giá đổi gần như mỗi kỳ, có thể nguồn đang đứng yên"
    )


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
    loi_ra = f"Nếu số đã thật sự sang mức mới thì {_viec_dong_y(mo_ta, d, dong_y)}"
    cong_khai = [n for n in _nguon_cong_khai(mo_ta) if _doc_duoc(mo_ta, n)]
    if not {*cong_khai, *_nguon_ket_noi(mo_ta)} - {d.nguon}:
        return f"số bất thường: {ly_do}, nhưng chuỗi này chỉ có một nguồn là {d.nguon}. {loi_ra}"
    # Lần đầu thì chưa in, để nguồn thứ hai còn cơ hội kiểm.
    cho_tu_lan_truoc = any(
        ky >= _ky_da_nhan(dong) and tu_ngay < mt.hom_nay.isoformat()
        for (ky, _), tu_ngay in _cho_tu_ngay(dong).items()
    )
    ly_do = f"{_BAT_THUONG}: {ly_do}"
    can_loi_ra = cho_tu_lan_truoc or _da_dong_y_so_cu(mo_ta, d, dong_y)
    return f"{ly_do}. {loi_ra}" if can_loi_ra else ly_do


def _cho_tu_ngay(dong: list[Diem]) -> dict[tuple[str, str], str]:
    """(kỳ, nguồn) đang có số chờ -> ngày bắt đầu chờ. Số được nhận thì chấm dứt đợt chờ đó."""
    cho_tu = {}
    for d in dong:
        if d.trang_thai == "cho_xac_nhan":
            cho_tu.setdefault((d.ky, d.nguon), d.ngay_lay)
        else:
            cho_tu.pop((d.ky, d.nguon), None)
    return cho_tu


def _da_dong_y_so_cu(mo_ta: MoTa, d: Diem, dong_y: _DongY) -> bool:
    return any((ma, ky) == (mo_ta.ma, d.ky) for ma, ky, _ in dong_y)


def _viec_dong_y(mo_ta: MoTa, d: Diem, dong_y: _DongY) -> str:
    """Việc chủ app phải làm để số này được nhận."""
    dong_moi = f"nguyên dòng {dong_de_dong_y(mo_ta.ma, d.ky, d.gia_tri)}"
    viec = (
        f"THAY dòng cũ của kỳ {d.ky} bằng {dong_moi} ở"
        if _da_dong_y_so_cu(mo_ta, d, dong_y)
        else f"chép {dong_moi} vào"
    )
    return f"chủ app {viec} da_dong_y_so trong cauhinh/app.yaml, rồi chạy lại từ bước tai"


def _nhan_so_cu_da_dong_y(mt: MoiTruong, mo_ta: MoTa, dong_y: _DongY) -> int:
    """Nhận số đang chờ của kỳ cũ mà chủ app đã đồng ý. Trả số dòng đã thêm.

    Kho đã sang kỳ mới thì không nhập lại kỳ đó được nữa, nên phải lấy số có sẵn trong kho.
    """
    try:
        dong = doc(mo_ta.ma, mt.du_lieu)
    except LoiKhuonMau:  # `_tai_chuoi` đã báo tệp hỏng
        return 0
    so_dong, ky_moi_nhat = 0, _ky_da_nhan(dong)
    for d in {(d.ky, d.nguon): d for d in dong}.values():
        da_dong_y = (mo_ta.ma, d.ky, d.gia_tri) in dong_y
        if d.trang_thai == "nhan" or d.ky >= ky_moi_nhat or not da_dong_y:
            continue
        nhan = replace(d, trang_thai="nhan", ngay_lay=mt.hom_nay.isoformat())
        try:
            so_dong += ghi_them(mo_ta, [nhan], mt.du_lieu, so_trong_kho=True)
            loi_bao = "đã nhận theo lời đồng ý của chủ app ở da_dong_y_so"
        except (LoiKhuonMau, LoiQuyen) as loi:
            loi_bao = f"chưa nhận được dù chủ app đã đồng ý: {loi}"
        mt.in_ra(f"{mo_ta.ma}: số {viet_so(d.gia_tri)} của kỳ {d.ky} từ {d.nguon} {loi_bao}.")
    return so_dong


def _nhac_so_da_sua(mt: MoiTruong, mo_ta: MoTa, dong_y: _DongY) -> list[str]:
    """Lời nhắc cho kỳ cũ mà nguồn đang dùng đã sửa số, nhưng số mới bất thường nên bị giữ."""
    try:
        dong = doc(mo_ta.ma, mt.du_lieu)
    except LoiKhuonMau:  # `_tai_chuoi` đã báo tệp hỏng
        return []
    da_nhan, cho_tu = [d for d in dong if d.trang_thai == "nhan"], _cho_tu_ngay(dong)
    loi_nhac = []
    for d in _con_cho(mo_ta, dong, "", dong_y):
        dang_dung = so_hien_hanh(mo_ta, [n for n in da_nhan if n.ky == d.ky])
        if d.ky >= _ky_da_nhan(dong) or not dang_dung or dang_dung.nguon != d.nguon:
            continue
        cu, moi = viet_so(dang_dung.gia_tri), viet_so(d.gia_tri)
        loi_ra = f" Nếu nguồn sửa đúng thì {_viec_dong_y(mo_ta, d, dong_y)}."
        loi_nhac.append(
            f"Nhắc, {mo_ta.ma}: {d.nguon} đã sửa số của kỳ {d.ky} từ {cu} thành {moi}, thay đổi"
            f" bất thường nên số mới còn chờ, vẫn dùng {cu}."
            + (loi_ra if cho_tu[d.ky, d.nguon] < mt.hom_nay.isoformat() else "")
        )
    return loi_nhac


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
        ly_do = ly_do_chua_co(mt, dc, mo_ta)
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
                f" Kỳ mong đợi: {ky_can}. {_ky_can_nhap(mt, mo_ta, con_cho)}."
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
            f" có mục nào để nhập thì {DOC_TIN_ROI_SU_KIEN}."
        )
    else:
        mt.in_ra(
            f"Không còn chuỗi nào lấy thêm được qua kết nối. Việc tiếp theo: {DOC_TIN_ROI_SU_KIEN}."
        )
    return 0


def _ky_can_nhap(mt: MoiTruong, mo_ta: MoTa, con_cho: list[Diem]) -> str:
    hom_nay = mt.hom_nay.isoformat()
    if mo_ta.tan_suat != "ngay":
        return "Cần nhập kỳ mới nhất đã kết thúc"
    if any(d.ky == hom_nay for d in con_cho):
        return (
            f"Cần nhập kỳ {hom_nay} để đối chiếu số đang chờ;"
            " không có thì nhập kỳ mới nhất trước đó"
        )
    return "Cần nhập kỳ mới nhất trước hôm nay; không có kỳ nào đủ mới thì nhập kỳ hôm nay"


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
        khi_rong="không có mục nào để nhập. Chuỗi chưa lấy được thì để thiếu."
        f" Việc tiếp theo: {DOC_TIN_ROI_SU_KIEN}",
    )
    cac_mo_ta = mt.doc_mo_ta()
    dc = doc_dang_chay(mt.dang_chay, mt.hom_nay)
    if "tai" not in dc.buoc:
        mt.in_ra("Lưu ý: hôm nay chưa chạy xong bước tai. Chạy tai xong thì phải nhập lại tệp này.")
    khong_ro = _cap_co_nhieu_so(cac_muc)
    dem = Counter()
    vua_tu_choi, nen_lay_lai = set(), False
    for thu_tu, muc in sorted(
        enumerate(cac_muc, 1), key=lambda cap: _thu_tu_xet(cap[1], cac_mo_ta)
    ):
        ma, nguon = _cap(muc)
        khoa = f"{ma}/{nguon}"
        try:
            da_doc = _doc_muc(muc, cac_mo_ta, khong_ro, mt.hom_nay)
            dc.ly_do_tu_choi.pop(khoa, None)
            ket_qua, loi_bao = _nhan_muc(mt, da_doc, dc, ch.so_da_dong_y)
        except (LoiKhuonMau, LoiQuyen) as loi:
            ket_qua, loi_bao = _TU_CHOI, str(loi)
        # Tên lạ thì không lưu: đó có thể là chữ bất kỳ chép từ công cụ.
        if ket_qua == _TU_CHOI and ma in cac_mo_ta and nguon in cac_mo_ta[ma].lay_qua:
            vua_tu_choi.add(khoa)
            _luu_ly_do_tu_choi(dc, khoa, muc, cac_mo_ta[ma], loi_bao)
        if ket_qua != _TU_CHOI:
            dc.da_hoi[khoa] = da_doc.ky_moi_nhat
        elif khoa in dc.bi_tu_choi:
            loi_bao += ". Đã bị từ chối hai lần, để thiếu, hôm nay không hỏi lại nguồn này"
        else:
            nen_lay_lai = True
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


def _thu_tu_xet(muc: object, cac_mo_ta: dict[str, MoTa]) -> tuple[str, int]:
    """Kỳ cũ trước, cùng kỳ thì nguồn ưu tiên trước, để thứ tự trong tệp không đổi kết quả."""
    ma, nguon = _cap(muc)
    ky = str(muc.get("ky")) if isinstance(muc, dict) else ""
    return ky, thu_tu_uu_tien(cac_mo_ta[ma], nguon) if ma in cac_mo_ta else 0


def _luu_ly_do_tu_choi(dc: DangChay, khoa: str, muc: dict, mo_ta: MoTa, ly_do: str) -> None:
    """Chuỗi chưa lấy được thì lý do này theo tới ket-luan, để chủ app biết phải sửa chỗ nào."""
    # Kỳ hay tên trường viết sai có thể là chữ bất kỳ chép từ công cụ, nên không lưu.
    if muc.keys() != set(_TRUONG_NHAP) or not ngay_dau(muc["ky"], mo_ta.tan_suat):
        ly_do = f"mục nhập của {khoa} sai trường hoặc sai dạng kỳ"
    dc.ly_do_tu_choi[khoa] = ly_do
    cu = dc.thieu.get(mo_ta.ma, "")
    if mo_ta.ma not in dc.lay_duoc and ly_do not in cu:
        bao_thieu(dc, mo_ta.ma, "; ".join(filter(None, [cu, ly_do])))


def _cap_co_nhieu_so(cac_muc: list) -> set[tuple[str, str]]:
    """Các cặp (chuỗi, nguồn) xuất hiện với nhiều kỳ hoặc nhiều số khác nhau trong tệp."""
    so_cua = defaultdict(set)
    for muc in cac_muc:
        if isinstance(muc, dict):
            so_cua[_cap(muc)].add((repr(muc.get("ky")), repr(muc.get("gia_tri"))))
    return {cap for cap, cac_so in so_cua.items() if len(cac_so) > 1}


@dataclass(frozen=True)
class _MucNhap:
    """Một mục của tệp nhập, đã thấy đúng số ở đúng chỗ trong câu trả lời của công cụ."""

    mo_ta: MoTa
    diem: Diem  # số đã nhân `he_so`
    so_tho: str  # lời nhắc số thô; rỗng khi không phải nhân
    cac_ky: frozenset[str]  # các kỳ có số hợp lý trong câu trả lời, kể cả của hôm nay
    bo_qua: str  # lời nhắc về kỳ mới hơn mà số vô lý; thường rỗng
    ky_truoc: tuple[Diem, ...]  # số của các kỳ trước trong câu trả lời, mới đứng trước

    @property
    def ky_moi_nhat(self) -> str:
        """Số của hôm nay có thể chưa chốt, nên không được chặn kỳ đã kết thúc."""
        return max({self.diem.ky} | self.cac_ky - {self.diem.ngay_lay})


def _doc_muc(
    muc: object, cac_mo_ta: dict[str, MoTa], khong_ro: set[tuple[str, str]], hom_nay: date
) -> _MucNhap:
    """Lời báo lỗi không bao giờ nhắc lại nội dung của `tra_ve`."""
    _kiem_truong(muc)
    ma, ky, gia_tri, nguon, tra_ve = (muc[t] for t in _TRUONG_NHAP)
    cho = f"{ma[:40]!r} từ {nguon[:40]!r}"
    mo_ta = cac_mo_ta.get(ma)
    if loi := _loi_khai(mo_ta, ky, nguon, (ma, nguon) in khong_ro, hom_nay):
        raise LoiKhuonMau(f"{cho}: {loi}")
    cach = mo_ta.lay_qua[nguon]
    try:
        so_cua = cac_so(json.loads(tra_ve), cach, mo_ta.tan_suat)
    except (ValueError, RecursionError):
        # `from None`: lỗi gốc của json giữ nguyên văn `tra_ve`.
        raise LoiKhuonMau(f"{cho}: tra_ve không phải JSON đọc được") from None
    he_so = cach.get("he_so", 1)
    thua = _ky_cuoi_tuan_thua(mo_ta, so_cua, hom_nay)
    so_cua = {k: cac_so_tho for k, cac_so_tho in so_cua.items() if k not in thua}
    cac_ky, vo_ly = _xep_ky(mo_ta, so_cua, he_so, hom_nay)
    nay = hom_nay.isoformat()
    if ky in thua:
        du_moi = {k for k in cac_ky if k >= ky_mong_doi(mo_ta, hom_nay)}
        raise LoiKhuonMau(
            f"{cho}: kỳ {ky} là cuối tuần mà công cụ có trả cả số của ngày trong tuần;"
            f" hãy nhập kỳ {_ky_nen_nhap(du_moi or cac_ky, nay) or max(vo_ly)}"
        )
    tho = float(gia_tri)
    so = _nhan_he_so(tho, he_so)
    so_tho = f" (số thô {viet_so(tho)} nhân {viet_so(he_so)})" if he_so != 1 else ""
    so_dung_cho = so_cua.get(ky, set())
    if tho not in so_dung_cho:
        raise LoiKhuonMau(
            f"{cho}: không thấy số {viet_so(so)}{so_tho} của kỳ {ky} ở {_cho_co_so(cach)};"
            " phải chép đúng số và đúng kỳ công cụ trả về"
        )
    _kiem_mot_so(cho, ky, so_dung_cho, cach)
    bo_qua = "; ".join(
        f"bỏ qua kỳ {k} vì số {vo_ly[k]} nằm ngoài khoảng hợp lý" for k in sorted(vo_ly) if k > ky
    )
    ky_truoc = tuple(
        Diem(k, _nhan_he_so(*cac_so_tho, he_so), nay, nguon, "nhan")
        for k, cac_so_tho in sorted(so_cua.items(), reverse=True)
        if k < ky and len(cac_so_tho) == 1
    )
    return _MucNhap(mo_ta, Diem(ky, so, nay, nguon, "nhan"), so_tho, cac_ky, bo_qua, ky_truoc)


def _kiem_mot_so(cho: str, ky: str, cac_so_tho: set[float], cach: dict) -> None:
    if len(cac_so_tho) > 1:
        raise LoiKhuonMau(
            f"{cho}: có {len(cac_so_tho)} số khác nhau cho kỳ {ky} ở {_cho_co_so(cach)}; khai"
            " chưa đủ để chọn một số, cần thêm loc trong tệp của chuỗi này ở cauhinh/chuoi"
        )


def _loi_khai(mo_ta: MoTa | None, ky: str, nguon: str, nhieu_so: bool, hom_nay: date) -> str:
    """Rỗng khi được phép nhập kỳ này từ nguồn này."""
    if mo_ta is None:
        return "chuỗi này không có trong cauhinh/chuoi"
    if nguon in NGUON:
        return "nguồn công khai do chương trình tự tải, không nhận số gõ vào"
    if nguon not in _nguon_ket_noi(mo_ta):
        return "chuỗi này không được lấy từ nguồn đó; chạy can-nhap để xem các nguồn được dùng"
    if nhieu_so:
        return "tệp có nhiều kỳ hoặc nhiều số cho cặp này, chỉ được để một mục"
    return _loi_ky(mo_ta, ky, hom_nay)


def _nhan_he_so(tho: float, he_so: float) -> float:
    # Nhân trên cách viết thập phân: 0.07 × 100 là 7, còn nhân số thực thì ra 7.000000000000001.
    return float(Decimal(str(tho)) * Decimal(str(he_so)))


def _xep_ky(
    mo_ta: MoTa, so_cua: dict[str, set[float]], he_so: float, hom_nay: date
) -> tuple[frozenset[str], dict[str, str]]:
    """(các kỳ có số hợp lý, kỳ chỉ có số vô lý -> số đó). Không gồm kỳ chưa kết thúc."""
    cac_ky, vo_ly = set(), {}
    for ky, cac_so_tho in so_cua.items():
        if _loi_ky(mo_ta, ky, hom_nay):
            continue
        da_nhan = sorted(_nhan_he_so(tho, he_so) for tho in cac_so_tho)
        if any(hop_ly(mo_ta, so) for so in da_nhan):
            cac_ky.add(ky)
        else:
            vo_ly[ky] = ", ".join(map(viet_so, da_nhan))
    return frozenset(cac_ky), vo_ly


def _ky_nen_nhap(cac_ky: Set[str], hom_nay: str) -> str:
    """Kỳ mới nhất trong các kỳ có số hợp lý; số của hôm nay chỉ dùng khi không còn kỳ nào."""
    return max(cac_ky - {hom_nay} or cac_ky, default="")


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


def _nhan_muc(mt: MoiTruong, muc: _MucNhap, dc: DangChay, dong_y: _DongY) -> tuple[str, str]:
    """Xét, ghi và cập nhật trạng thái hôm nay. Trả (kết quả, lời báo)."""
    mo_ta, moi, ma = muc.mo_ta, muc.diem, muc.mo_ta.ma
    so = f"{viet_so(moi.gia_tri)}{muc.so_tho} của kỳ {moi.ky} từ {moi.nguon}"
    da_co = ma in dc.lay_duoc
    # Nguồn công khai hỏng thì phải nói: đáng lẽ nó xác nhận được số đang chờ.
    nguon_loi = dc.nguon_loi.get(ma, "")

    if ly_do := _ly_do_ky_cu(mt, muc, so, dong_y):
        if not da_co:
            ly_do_cho = _ly_do_cho_trong_kho(mt, mo_ta, dong_y)
            _bao_thieu_so(dc, ma, ly_do_cho, ly_do, nguon_loi if ly_do_cho else "")
        return _KHONG_GHI, f"{ma}, {so}: {ly_do}"
    dong = doc(ma, mt.du_lieu)
    ly_do, khi_nao = _ly_do_lech_kho(mo_ta, muc.ky_truoc, dong), "chính kho mới sai"
    if not ly_do:
        ly_do = _ly_do_dung_yen(mo_ta, [moi, *muc.ky_truoc], dong)
        khi_nao = "giá đúng là không đổi"
    if ly_do and (ma, moi.ky, moi.gia_tri) not in dong_y:
        viec = _viec_dong_y(mo_ta, moi, dong_y)
        return _TU_CHOI, f"{ma}, {so}: {ly_do}. Nếu {khi_nao} thì {viec}"
    kq = _xet_va_ghi(mt, mo_ta, [moi], dong_y, muc.ky_truoc)
    if kq.trang_thai == "chan":
        return _TU_CHOI, f"{ma}, {so}: {_VO_LY}. {kq.ly_do}{_chi_sang_ky_hop_ly(mt, muc)}"

    if kq.diem.ky != moi.ky:
        ket_qua = _KHONG_GHI
        loi_bao = f"{ma}: không lưu số {so}. {kq.ly_do}; muốn lấy kỳ khác thì để ngày khác"
    else:
        ket_qua, viec = _NHAN, "đã ghi" if kq.so_dong else "kho đã có"
        loi_bao = "; ".join(filter(None, [f"{ma}: {viec} {so}", *kq.ghi_chu, muc.bo_qua]))
    # Tính số chờ đúng như can-nhap, nếu không thì can-nhap cứ bảo hỏi lại nguồn này.
    ly_do = _ly_do_cho_trong_kho(mt, mo_ta, dong_y)
    if ly_do and not (da_co and kq.trang_thai == "nhan"):
        vua_nhap = f"; số vừa nhập: {so}" if muc.so_tho else ""
        _bao_thieu_so(dc, ma, ly_do + vua_nhap, nguon_loi)
        return ket_qua, f"{loi_bao}; chuỗi vẫn tính là THIẾU, {ly_do}"
    da_lay(dc, ma)
    if kq.trang_thai == "cho_xac_nhan":
        loi_bao += "; số này bất thường, còn chờ xác nhận"
    return ket_qua, loi_bao


def _bao_thieu_so(dc: DangChay, ma: str, *ly_do: str) -> None:
    bao_thieu(dc, ma, "; ".join(filter(None, [*ly_do, *_cac_ly_do_tu_choi(dc, ma)])))


def _ly_do_ky_cu(mt: MoiTruong, muc: _MucNhap, so: str, dong_y: _DongY) -> str:
    """Rỗng khi được xét kỳ này. Trong câu trả lời có kỳ phải nhập thay nó thì báo lỗi.

    Nguồn chỉ được ghi một kỳ mỗi ngày: nhận nhầm kỳ cũ là hôm nay không ghi được kỳ đúng nữa.
    """
    mo_ta, moi, hom_nay = muc.mo_ta, muc.diem, muc.diem.ngay_lay
    dong = doc(mo_ta.ma, mt.du_lieu)
    if mo_ta.quyen[moi.nguon] == "luu" or _xac_nhan_so_dang_cho(mo_ta, moi, dong, dong_y):
        return ""
    cho = f"{mo_ta.ma}, {so}"
    dang_cho = [d.nguon for d in _con_cho(mo_ta, dong, hom_nay, dong_y) if d.nguon != moi.nguon]
    if dang_cho and moi.ky != hom_nay and hom_nay in muc.cac_ky:
        raise LoiKhuonMau(
            f"{cho}: số hôm nay của {', '.join(dang_cho)} đang chờ xác nhận mà công cụ này cũng có"
            f" số hôm nay; hãy nhập kỳ {hom_nay}"
        )
    ky_can = ky_mong_doi(mo_ta, mt.hom_nay)
    # Nguồn không được ghi lùi, nên không chỉ sang kỳ cũ hơn kỳ mới nhất nó đã ghi.
    tu_ky = max([ky_can, *(d.ky for d in dong if d.nguon == moi.nguon)])
    da_chot = max((ky for ky in muc.cac_ky if tu_ky <= ky < hom_nay), default="")
    cho_hom_nay = any(d.trang_thai == "cho_xac_nhan" for d in _dong_cuoi(dong, hom_nay).values())
    if moi.ky == hom_nay and da_chot and not cho_hom_nay:
        raise LoiKhuonMau(
            f"{cho}: số của hôm nay có thể chưa chốt, mà công cụ có cả kỳ trước đó;"
            f" hãy nhập kỳ {da_chot}"
        )
    if moi.ky < muc.ky_moi_nhat and muc.ky_moi_nhat >= ky_can:
        raise LoiKhuonMau(
            f"{cho}: công cụ đã trả kỳ mới hơn, hãy nhập kỳ mới nhất là {muc.ky_moi_nhat}"
        )
    if moi.ky >= ky_can:
        return ""
    ly_do = f"số quá cũ: {moi.nguon} mới có kỳ {muc.ky_moi_nhat}, cần kỳ {ky_can}"
    return "; ".join(filter(None, [ly_do, muc.bo_qua]))


def _chi_sang_ky_hop_ly(mt: MoiTruong, muc: _MucNhap) -> str:
    """Kỳ nên nhập thay cho kỳ có số vô lý; rỗng khi câu trả lời không có kỳ nào đủ mới."""
    ky_can = ky_mong_doi(muc.mo_ta, mt.hom_nay)
    ky = _ky_nen_nhap({k for k in muc.cac_ky if k >= ky_can}, muc.diem.ngay_lay)
    return f"; hãy nhập kỳ {ky}, kỳ mới nhất có số hợp lý" if ky else ""


def _xac_nhan_so_dang_cho(mo_ta: MoTa, moi: Diem, dong: list[Diem], dong_y: _DongY) -> bool:
    return any(
        kia.ky == moi.ky
        and kia.nguon != moi.nguon
        and _xet(mo_ta, kia, [*dong, moi], dong_y)[0] == "nhan"
        for kia in _con_cho(mo_ta, dong, moi.ky, dong_y)
    )
