"""Các lệnh chạy hằng tuần: python -m macrostudy <lệnh>.

Mã thoát: 0 là xong; 1 là có mục bị từ chối hoặc có lỗi; 2 chỉ dùng khi repo đang công khai hoặc
chưa xác nhận được là riêng tư.
"""

import hashlib
import json
import re
import sys
import traceback
from collections.abc import Callable
from dataclasses import asdict, dataclass, fields, replace
from datetime import UTC, date, datetime, timedelta, timezone
from pathlib import Path

import yaml

from macrostudy.chithem import LoiSuaLichSu, kiem_chi_them
from macrostudy.chuoi import (
    LoiKhuonMau,
    MoTa,
    doc,
    doc_yaml,
    la_chu,
    la_ma_chuoi,
    ngay_dau,
    them_cuoi,
)
from macrostudy.dubao import (
    DuBao,
    cham,
    da_biet_truoc,
    doc_du_bao,
    ghi,
    kiem,
    moi_truong_mot_lan,
)
from macrostudy.phien import (
    DangChay,
    LanChay,
    bao_thieu,
    chu_nhat_bi_bo,
    da_chay_chu_nhat,
    doc_dang_chay,
    ghi_dang_chay,
    ghi_lan_chay,
    giu_giai_doan,
    ket_luan,
    lan_hoan_tat_truoc,
    nguon_bat_buoc,
    so_giai_doan,
)
from macrostudy.riengtu import LoiCongKhai, bat_buoc_rieng_tu
from macrostudy.sukien import (
    BangChung,
    SuKien,
    con_da_doi_chieu,
    doc_bang_chung,
    doc_su_kien,
    giai_doan_cho_phep,
    sap_den_han,
    xac_nhan_trich,
)
from macrostudy.thuthap import (
    MoiTruong,
    chay_can_nhap,
    chay_nhap,
    chay_tai,
    doc_danh_sach,
    ly_do_qua_cu,
    ten_loi,
    viet_so,
)

_GIO_VIET_NAM = timezone(timedelta(hours=7))
_CAC_BUOC = ("tai", "su-kien")
_TEN_GIAI_DOAN = {
    "tin_don": "tin đồn",
    "phat_tin_hieu": "phát tín hiệu",
    "de_xuat": "đề xuất",
    "thong_nhat_nguyen_tac": "thống nhất nguyên tắc",
    "da_ban_hanh": "đã ban hành",
    "co_hieu_luc": "có hiệu lực",
    "het_han": "hết hạn",
    "tam_ngung": "tạm ngưng",
    "bi_thay_the": "bị thay thế",
    "am_i": "âm ỉ",
    "leo_thang": "leo thang",
    "xay_ra": "xảy ra",
    "ha_nhiet": "hạ nhiệt",
    "ket_thuc": "kết thúc",
}


def main() -> int:
    goc = Path(__file__).resolve().parents[1]
    return chay(sys.argv[1:], MoiTruong(goc, ngay_viet_nam(datetime.now(UTC))))


def ngay_viet_nam(luc: datetime) -> date:
    """Máy chạy giờ UTC: 6 giờ sáng Chủ nhật ở Việt Nam vẫn là thứ Bảy ở UTC."""
    return luc.astimezone(_GIO_VIET_NAM).date()


def chay(argv: list[str], mt: MoiTruong) -> int:
    """Toàn bộ chương trình, trả mã thoát."""
    lenh = _LENH.get(argv[0]) if argv else None
    if lenh is None or len(argv) - 1 != len(lenh.tham_so):
        mt.in_ra(_cach_dung())
        return 1
    try:
        if lenh.chi_doc:
            return lenh.ham(mt, *argv[1:])
        bat_buoc_rieng_tu(lambda: mt.lay_repo(mt.goc))
        ch = doc_cau_hinh(mt.goc / "cauhinh" / "app.yaml")
        kiem_chi_them(mt.goc, ch.da_dong_y_sua)
        return lenh.ham(mt, ch, *argv[1:])
    except LoiCongKhai as loi:
        mt.in_ra(str(loi))
        return 2
    except (LoiKhuonMau, LoiSuaLichSu) as loi:
        mt.in_ra(f"{argv[0]}: DỪNG. {loi}")
        return 1
    except Exception as loi:
        mt.in_ra(f"{argv[0]}: DỪNG, {_mo_ta_loi(loi)}. Bước này chưa được tính là xong.")
        return 1


def _mo_ta_loi(loi: Exception) -> str:
    """Một dòng cho lỗi bất ngờ. Chỉ lỗi tệp mới kèm lời gốc: lời của lỗi khác có thể nhắc lại
    nguyên văn dữ liệu vừa đọc."""
    khung = traceback.extract_tb(loi.__traceback__)
    cua_minh = [k for k in khung if Path(k.filename).parent == Path(__file__).parent]
    cho = f" tại {Path(cua_minh[-1].filename).name} dòng {cua_minh[-1].lineno}" if cua_minh else ""
    chi_tiet = f": {loi}" if isinstance(loi, OSError) else ""
    return f"{ten_loi(loi)}{cho}{chi_tiet}"


# --- Cấu hình ---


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


# --- an-toan, doi-chieu ---


def _an_toan(mt: MoiTruong, ch: CauHinh) -> int:
    mt.in_ra("An toàn: repo đang riêng tư, dữ liệu và dự báo cũ còn nguyên.")
    return 0


def _doi_chieu(mt: MoiTruong, ch: CauHinh, ma: str, ten_tep: str) -> int:
    tep_bc = mt.goc / "bangchung" / f"{ma}.yaml"
    if tep_bc.name != f"{ma}.yaml" or not tep_bc.is_file():
        raise LoiKhuonMau(f"Không có tệp bangchung/{ma}.yaml")
    bc = xac_nhan_trich(doc_bang_chung(tep_bc), _doc_van_ban(mt, Path(ten_tep)))
    dc = doc_dang_chay(mt.dang_chay, mt.hom_nay)
    if "su-kien" in dc.buoc:
        _bo_buoc_su_kien(dc)
        ghi_dang_chay(dc, mt.dang_chay)
    tep_bc.write_text(yaml.safe_dump(asdict(bc), allow_unicode=True, sort_keys=False), "utf-8")
    if bc.trang_thai == "da_mo_nguon":
        mt.in_ra(
            f"{ma}: khớp, đoạn trích có nguyên văn trong văn bản. Đã ghi da_mo_nguon."
            " Việc tiếp theo: chạy lại su-kien."
        )
        return 0
    mt.in_ra(
        f"{ma}: KHÔNG KHỚP, không thấy nguyên văn đoạn trích trong văn bản. Đã ghi lại là"
        " chi_thay_tom_tat. Hãy mở đúng văn bản, chép lại doan_trich cho đúng rồi chạy lại"
        " doi-chieu, sau đó chạy lại su-kien."
    )
    return 1


def _doc_van_ban(mt: MoiTruong, tep: Path) -> str:
    that, goc = tep.resolve(), mt.goc.resolve()
    # Tệp bằng chứng luôn chứa đoạn trích của chính nó, nên so với nó thì cái gì cũng khớp.
    if that.is_relative_to(goc) and not that.is_relative_to(goc / "tam"):
        raise LoiKhuonMau(
            f"{tep.name} là tệp của kho, không phải văn bản vừa tải. Hãy lưu văn bản vào tam/"
        )
    try:
        return that.read_bytes().decode("utf-8")
    except OSError as loi:
        raise LoiKhuonMau(f"Không mở được tệp {tep.name}") from loi
    except ValueError as loi:
        raise LoiKhuonMau(f"{tep.name} không phải tệp chữ UTF-8. Hãy đổi văn bản sang chữ") from loi


# --- su-kien ---


def _su_kien(mt: MoiTruong, ch: CauHinh) -> int:
    dc = doc_dang_chay(mt.dang_chay, mt.hom_nay)
    # Xóa kết quả lần chạy trước trong ngày: hỏng giữa chừng thì nó không còn được tính.
    _bo_buoc_su_kien(dc)
    ghi_dang_chay(dc, mt.dang_chay)

    # Tính mã trước khi đọc: tệp đổi trong lúc đang đọc thì ket-luan cũng thấy.
    dc.tep_su_kien = _ma_tep_su_kien(mt)
    cac_bc, bc_hong = _doc_thu_muc(mt.goc / "bangchung", doc_bang_chung)
    cac_sk, sk_hong = _doc_thu_muc(mt.goc / "sukien", doc_su_kien)
    for ma, ly_do in bc_hong.items():
        mt.in_ra(f"Cảnh báo, bằng chứng {ma} không dùng được: {ly_do}.")
    for ma, bc in cac_bc.items():
        if bc.trang_thai == "da_mo_nguon" and not con_da_doi_chieu(bc):
            cac_bc[ma] = replace(bc, trang_thai="chi_thay_tom_tat")
            mt.in_ra(
                f"Cảnh báo, bằng chứng {ma} ghi da_mo_nguon nhưng chưa được đối chiếu, hoặc"
                " doan_trich đã bị sửa sau khi đối chiếu, nên chỉ tính là mới thấy tóm tắt. Hãy lưu"
                " văn bản vào tam/ rồi chạy doi-chieu, sau đó chạy lại su-kien."
            )

    duoc_phep = []
    for ma, sk in cac_sk.items():
        khong_dung = [m for m in sk.bang_chung if m not in cac_bc]
        if khong_dung:
            sk_hong[ma] = f"bằng chứng thiếu hoặc hỏng: {', '.join(khong_dung)}"
            continue
        cua_sk = [cac_bc[m] for m in dict.fromkeys(sk.bang_chung)]
        giai_doan, nhan = giai_doan_cho_phep(sk, cua_sk, mt.hom_nay)
        dc.giai_doan[ma] = giai_doan
        duoc_phep.append(replace(sk, giai_doan=giai_doan))
        if giai_doan != sk.giai_doan or nhan:
            mt.in_ra(_loi_giai_doan(sk, giai_doan, nhan))
    for ma, ly_do in sk_hong.items():
        bao_thieu(dc, f"su_kien:{ma}", ly_do)
        mt.in_ra(f"Cảnh báo, sự kiện {ma} tính là THIẾU: {ly_do}. Hãy sửa rồi chạy lại su-kien.")

    for ngay, sk, viec in sap_den_han(duoc_phep, mt.hom_nay, ch.so_ngay_sap_den_han):
        sau_do = f" Sau đó: {sk.sau_khi_het_han}." if viec == "hết hạn" else ""
        mt.in_ra(f"Mốc sắp tới, {ngay}: {sk.id} ({sk.ten}) {viec}.{sau_do}")
    dc.buoc.append("su-kien")
    ghi_dang_chay(dc, mt.dang_chay)
    mt.in_ra(f"Xong bước su-kien: {len(duoc_phep)} sự kiện đọc được, {len(sk_hong)} tính là thiếu.")
    return 1 if bc_hong or sk_hong else 0


def _bo_buoc_su_kien(dc: DangChay) -> None:
    """Kết quả su-kien đã lưu không còn được tính, phải chạy lại."""
    if "su-kien" in dc.buoc:
        dc.buoc.remove("su-kien")
    dc.giai_doan = {}
    dc.tep_su_kien = {}
    dc.thieu = {ma: ly_do for ma, ly_do in dc.thieu.items() if not ma.startswith("su_kien:")}


def _ma_tep_su_kien(mt: MoiTruong) -> dict[str, str]:
    """Tên -> SHA-256 của mọi tệp mà su-kien đọc."""
    return {
        f"{ten}/{tep.name}": hashlib.sha256(tep.read_bytes()).hexdigest()
        for ten in ("sukien", "bangchung")
        for tep in _cac_tep_yaml(mt.goc / ten)
    }


def _cac_tep_yaml(thu_muc: Path) -> list[Path]:
    """Cả đuôi .yml và đuôi viết hoa, để bước đọc báo là sai. Chưa có thư mục thì rỗng."""
    cac_tep = sorted(thu_muc.iterdir()) if thu_muc.exists() else []
    return [tep for tep in cac_tep if tep.name.lower().endswith((".yaml", ".yml"))]


def _doc_thu_muc[T: (SuKien, BangChung)](
    thu_muc: Path, doc_tep: Callable[[Path], T]
) -> tuple[dict[str, T], dict[str, str]]:
    """Trả (mã -> nội dung, mã -> lý do hỏng)."""
    tot, hong = {}, {}
    for tep in _cac_tep_yaml(thu_muc):
        if not tep.name.endswith(".yaml"):
            hong[tep.stem] = f"{tep.name}: đuôi tệp phải là .yaml viết thường"
            continue
        try:
            tot[tep.stem] = doc_tep(tep)
        except LoiKhuonMau as loi:
            hong[tep.stem] = str(loi)
    # Một mã có cả tệp .yaml lẫn .yml thì không biết tệp nào đúng.
    return {ma: muc for ma, muc in tot.items() if ma not in hong}, hong


def _loi_giai_doan(sk: SuKien, giai_doan: str, nhan: str) -> str:
    khai, nay = _TEN_GIAI_DOAN[sk.giai_doan], _TEN_GIAI_DOAN[giai_doan]
    if giai_doan == sk.giai_doan:
        return f"{sk.id}: {nay}, lưu ý: {nhan}."
    if giai_doan == "het_han":
        return f"{sk.id}: đã qua ngày hết hạn {sk.ngay_het_han}, nay tính là {nay}." + (
            f" Lưu ý: {nhan}." if nhan else ""
        )
    return f"{sk.id}: khai là {khai}, chỉ được tính là {nay}. Lý do: {nhan}."


# --- du-bao, cham ---


def _du_bao(mt: MoiTruong, ch: CauHinh, ten_tep: str) -> int:
    cac_muc = doc_danh_sach(Path(ten_tep), moi_truong_mot_lan)
    cac_mo_ta = mt.doc_mo_ta()
    so = mt.goc / "dubao" / "dubao.jsonl"
    da_co = {db.id for db, _ in doc_du_bao(so)}
    hop_le, so_tu_choi = [], 0
    for thu_tu, muc in enumerate(cac_muc, 1):
        try:
            db, ngay_cong_bo = _doc_muc_du_bao(muc, mt.hom_nay)
            kiem(db, ngay_cong_bo)
            _kiem_du_bao_voi_kho(mt, db, cac_mo_ta.get(db.chuoi))
            if db.id in da_co:
                raise LoiKhuonMau(f"Dự báo {db.id}: mã này đã dùng, dự báo đã ghi thì không sửa")
        except LoiKhuonMau as loi:
            so_tu_choi += 1
            mt.in_ra(f"Mục {thu_tu}: TỪ CHỐI. {loi}.")
            continue
        da_co.add(db.id)
        hop_le.append((db, ngay_cong_bo))
    if so_tu_choi:
        mt.in_ra(f"Không ghi dự báo nào: {so_tu_choi} mục sai. Hãy sửa rồi chạy lại cả tệp.")
        return 1
    for db, ngay_cong_bo in hop_le:
        ghi(db, so, ngay_cong_bo)
        mt.in_ra(f"{db.id}: đã ghi dự báo về {db.chuoi} kỳ {db.ky}, chấm từ ngày {ngay_cong_bo}.")
    return 0


def _doc_muc_du_bao(muc: object, hom_nay: date) -> tuple[DuBao, date]:
    can = {*(f.name for f in fields(DuBao)), "ngay_cong_bo"} - {"ngay_ghi"}
    if not isinstance(muc, dict):
        raise LoiKhuonMau(f"mỗi mục phải gồm các trường {', '.join(sorted(can))}")
    lech = muc.keys() ^ can
    if lech:
        raise LoiKhuonMau(f"thiếu hoặc thừa trường: {', '.join(sorted(lech))}")
    ngay_cong_bo = ngay_dau(muc["ngay_cong_bo"], "ngay")
    if ngay_cong_bo is None:
        raise LoiKhuonMau("ngay_cong_bo phải là ngày có thật, dạng 2026-12-24")
    con_lai = {ten: gia_tri for ten, gia_tri in muc.items() if ten != "ngay_cong_bo"}
    return DuBao(ngay_ghi=hom_nay.isoformat(), **con_lai), ngay_cong_bo


def _kiem_du_bao_voi_kho(mt: MoiTruong, db: DuBao, mo_ta: MoTa | None) -> None:
    cho = f"Dự báo {db.id}"
    if mo_ta is None:
        raise LoiKhuonMau(f"{cho}: không có chuỗi {db.chuoi} trong cauhinh/chuoi")
    if ngay_dau(db.ky, mo_ta.tan_suat) is None:
        raise LoiKhuonMau(
            f"{cho}: kỳ {db.ky} không đúng dạng của chuỗi có tan_suat là {mo_ta.tan_suat}"
        )
    # Kỳ sau đã có số thì kỳ này chắc chắn đã công bố, dù kho không có số của chính nó.
    ky_da_co = max((d.ky for d in doc(db.chuoi, mt.du_lieu)), default="")
    if db.ky <= ky_da_co:
        raise LoiKhuonMau(
            f"{cho}: kho đã có số của kỳ {ky_da_co}, nên kỳ {db.ky} không còn là dự báo"
        )
    if ly_do := ly_do_qua_cu(mt, mo_ta):
        raise LoiKhuonMau(f"{cho}: chưa được dự báo {db.chuoi}: {ly_do}")


def _cham(mt: MoiTruong, ch: CauHinh) -> int:
    so_cham = mt.goc / "dubao" / "cham.jsonl"
    da_cham = _ma_da_cham(so_cham)
    ket_qua, co_loi = [], False
    for db, ngay_cong_bo in doc_du_bao(mt.goc / "dubao" / "dubao.jsonl"):
        if db.id in da_cham or ngay_cong_bo > mt.hom_nay:
            continue
        ten = f"{db.id} ({db.chuoi} kỳ {db.ky}, công bố {ngay_cong_bo})"
        try:
            if da_biet_truoc(db, mt.du_lieu):
                mt.in_ra(f"{ten}: không chấm được: số đã có trước khi ghi dự báo.")
                continue
            diem = cham([db], mt.du_lieu, mt.hom_nay.isoformat())
        except LoiKhuonMau as loi:
            co_loi = True
            mt.in_ra(f"{ten}: CHƯA CHẤM ĐƯỢC. {loi}.")
            continue
        if not diem:
            mt.in_ra(f"{ten}: đã tới ngày công bố nhưng kho chưa có số được nhận cho kỳ này.")
            continue
        ket_qua += diem
        mt.in_ra(
            f"{ten}: {'ĐÚNG' if diem[0]['dung'] else 'SAI'}. Dự báo {db.dieu_kien}"
            f" {viet_so(db.nguong)}, số thật {viet_so(diem[0]['so_dung_de_cham'])}. Điểm lệch"
            f" {viet_so(diem[0]['brier'])}, mức nền {viet_so(diem[0]['brier_nen'])},"
            " thấp hơn là tốt hơn."
        )
    if ket_qua:
        dong = "".join(json.dumps(diem, ensure_ascii=False) + "\n" for diem in ket_qua)
        them_cuoi(so_cham, dong.encode("utf-8"))
    mt.in_ra(f"Xong cham: chấm thêm {len(ket_qua)} dự báo.")
    return 1 if co_loi else 0


def _ma_da_cham(tep: Path) -> set[str]:
    """Dòng hỏng thì báo lỗi: bỏ qua nó là chấm một dự báo hai lần."""
    if not tep.exists():
        return set()
    da_cham = set()
    for so_dong, dong in enumerate(tep.read_bytes().splitlines(), 1):
        try:
            ma = json.loads(dong.decode("utf-8"))["id"]
        except (ValueError, KeyError, TypeError) as loi:
            raise LoiKhuonMau(f"{tep.name} dòng {so_dong}: dòng hỏng, không đọc được id") from loi
        if not la_chu(ma):
            raise LoiKhuonMau(f"{tep.name} dòng {so_dong}: id phải là chữ")
        da_cham.add(ma)
    return da_cham


# --- ket-luan, kiem-lan-chay ---


def _ket_luan(mt: MoiTruong, ch: CauHinh) -> int:
    cac_mo_ta = mt.doc_mo_ta()
    dc = doc_dang_chay(mt.dang_chay, mt.hom_nay)
    chua_xong = {
        buoc: f"hôm nay chưa chạy xong lệnh {buoc}, hãy chạy lại {buoc}"
        for buoc in _CAC_BUOC
        if buoc not in dc.buoc
    }
    if "su-kien" in dc.buoc and dc.tep_su_kien != (nay := _ma_tep_su_kien(mt)):
        da_doi = sorted({ten for ten, _ in dc.tep_su_kien.items() ^ nay.items()})
        chua_xong["su-kien"] = (
            f"tệp sự kiện hoặc bằng chứng đã đổi sau su-kien ({', '.join(da_doi)}),"
            " hãy chạy lại su-kien"
        )
        _bo_buoc_su_kien(dc)
    truoc = lan_hoan_tat_truoc(mt.goc / "lanchay", mt.hom_nay)
    truoc_giai_doan = truoc.giai_doan if truoc else None
    bat_buoc = nguon_bat_buoc(ch.nguon_khai_bao, ch.da_dong_y_bo, truoc)

    thieu = {ma: _ly_do_thieu(mt, ch, dc, cac_mo_ta, ma) for ma in bat_buoc}
    thieu = {ma: ly_do for ma, ly_do in thieu.items() if ly_do}
    thieu |= {ma: ly_do for ma, ly_do in dc.thieu.items() if ma.startswith("su_kien:")}
    thay_doi = []
    # Chưa chạy su-kien thì chưa đọc sự kiện nào, không phải là sự kiện bị mất.
    if "su-kien" in dc.buoc:
        thay_doi, vang_mat = so_giai_doan(truoc_giai_doan, dc.giai_doan, ch.da_dong_y_bo)
        thieu = vang_mat | thieu
    thieu |= {f"buoc:{buoc}": ly_do for buoc, ly_do in chua_xong.items()}

    lc = LanChay(
        ngay=mt.hom_nay.isoformat(),
        bat_buoc=bat_buoc,
        lay_duoc=[ma for ma in dc.lay_duoc if ma not in thieu],
        thieu=thieu,
        thay_doi=thay_doi,
        hoan_tat=not chua_xong,
        so_voi=truoc.ngay if truoc else None,
        khoang_trong=chu_nhat_bi_bo(date.fromisoformat(truoc.ngay) if truoc else None, mt.hom_nay),
        giai_doan=giu_giai_doan(truoc_giai_doan, dc.giai_doan, ch.da_dong_y_bo),
    )
    try:
        ghi_lan_chay(lc, mt.goc / "lanchay")
        khong_ghi = ""
    except LoiKhuonMau as loi:
        khong_ghi = str(loi)
    _in_ket_luan(mt, lc)
    for mo_ta in cac_mo_ta.values():
        if mo_ta.ma not in bat_buoc and (ly_do := _ly_do_chua_co(mt, dc, mo_ta)):
            mt.in_ra(f"Cảnh báo, chuỗi không bắt buộc {mo_ta.ma}: {ly_do}.")
    if khong_ghi:
        mt.in_ra(f"KHÔNG GHI ĐƯỢC NHẬT KÝ của lần chạy này. {khong_ghi}.")
    return 1 if chua_xong or khong_ghi else 0


def _ly_do_thieu(
    mt: MoiTruong, ch: CauHinh, dc: DangChay, cac_mo_ta: dict[str, MoTa], ma: str
) -> str:
    """Rỗng khi mã bắt buộc này đã có số mới hoặc trang đã tải."""
    if ma not in ch.nguon_khai_bao:
        return (
            "lần trước còn bắt buộc, nay bị bỏ khỏi app.yaml mà chưa có lời đồng ý của chủ app"
            " ở da_dong_y_bo"
        )
    if ma.startswith("quet:"):
        return "" if ma in dc.lay_duoc else dc.thieu.get(ma, "hôm nay chưa mở trang này")
    if ma not in cac_mo_ta:
        return "không có mô tả trong cauhinh/chuoi"
    return _ly_do_chua_co(mt, dc, cac_mo_ta[ma])


def _ly_do_chua_co(mt: MoiTruong, dc: DangChay, mo_ta: MoTa) -> str:
    if mo_ta.ma not in dc.lay_duoc:
        return dc.thieu.get(mo_ta.ma, "hôm nay chưa lấy số")
    return ly_do_qua_cu(mt, mo_ta)


def _in_ket_luan(mt: MoiTruong, lc: LanChay) -> None:
    mt.in_ra(f"KẾT LUẬN ngày {lc.ngay}: {ket_luan(lc)}")
    if lc.so_voi:
        mt.in_ra(f"So với lần chạy hoàn tất ngày {lc.so_voi}.")
    else:
        mt.in_ra("Đây là lần chạy đầu tiên, chưa có lần hoàn tất nào để so.")
    if lc.khoang_trong:
        mt.in_ra(f"Các Chủ nhật bị bỏ ở giữa: {', '.join(lc.khoang_trong)}.")
    for doi in lc.thay_doi:
        den = _TEN_GIAI_DOAN[doi["den"]]
        if doi["tu"] is None:
            mt.in_ra(f"Thay đổi, {doi['id']}: sự kiện mới, giai đoạn {den}.")
        else:
            tu = _TEN_GIAI_DOAN.get(doi["tu"], doi["tu"])
            mt.in_ra(f"Thay đổi, {doi['id']}: giai đoạn từ {tu} sang {den}.")
    for ma, ly_do in lc.thieu.items():
        mt.in_ra(f"Thiếu, {ma}: {ly_do}.")


def _kiem_lan_chay(mt: MoiTruong) -> int:
    chu_nhat = mt.hom_nay - timedelta(days=mt.hom_nay.isoweekday() % 7)
    if da_chay_chu_nhat(mt.goc / "lanchay", mt.hom_nay):
        mt.in_ra(f"Đã có lần chạy hoàn tất cho Chủ nhật {chu_nhat}.")
        return 0
    mt.in_ra(
        f"THIẾU: Chủ nhật {chu_nhat} không có lần chạy hoàn tất."
        " Hãy chạy lại đủ các bước: tai, can-nhap, nhap, su-kien, cham, ket-luan."
    )
    return 1


# --- Bảng lệnh ---


@dataclass(frozen=True)
class _Lenh:
    ham: Callable[..., int]
    viec: str
    tham_so: tuple[str, ...] = ()
    chi_doc: bool = False


_LENH = {
    "an-toan": _Lenh(_an_toan, "kiểm repo riêng tư và dữ liệu cũ còn nguyên"),
    "tai": _Lenh(lambda mt, ch: chay_tai(mt, ch.trang_quet), "tải số và trang từ nguồn công khai"),
    "can-nhap": _Lenh(chay_can_nhap, "xem chuỗi nào phải lấy qua kết nối", chi_doc=True),
    "nhap": _Lenh(
        lambda mt, ch, tep: chay_nhap(mt, Path(tep)), "nhận số lấy qua kết nối", ("tệp.json",)
    ),
    "doi-chieu": _Lenh(
        _doi_chieu, "kiểm đoạn trích có trong văn bản gốc", ("mã bằng chứng", "tệp văn bản")
    ),
    "su-kien": _Lenh(_su_kien, "kiểm sự kiện, bằng chứng và mốc sắp tới"),
    "du-bao": _Lenh(_du_bao, "ghi dự báo mới", ("tệp.json",)),
    "cham": _Lenh(_cham, "chấm dự báo đã tới ngày công bố"),
    "ket-luan": _Lenh(_ket_luan, "ghi nhật ký và in kết luận"),
    "kiem-lan-chay": _Lenh(_kiem_lan_chay, "xem Chủ nhật gần nhất đã chạy xong chưa", chi_doc=True),
}


def _cach_dung() -> str:
    dong = (
        f"  {' '.join([ten, *(f'<{t}>' for t in lenh.tham_so)])}: {lenh.viec}"
        for ten, lenh in _LENH.items()
    )
    return "\n".join(
        ["Sai lệnh hoặc sai số tham số. Cách dùng: python -m macrostudy <lệnh>", *dong]
    )


if __name__ == "__main__":
    sys.exit(main())
