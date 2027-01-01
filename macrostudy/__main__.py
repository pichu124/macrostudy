"""Các lệnh chạy hằng tuần: python -m macrostudy <lệnh>.

Mã thoát: 0 là xong; 1 là có mục bị từ chối hoặc có lỗi; 2 chỉ dùng khi repo đang công khai mà chủ
app chưa đồng ý, hoặc chưa xác nhận được là riêng tư.
"""

import hashlib
import json
import os
import re
import shlex
import sys
import traceback
from collections import defaultdict
from collections.abc import Callable
from dataclasses import asdict, dataclass, fields, replace
from datetime import UTC, date, datetime, timedelta, timezone
from pathlib import Path

import yaml

from macrostudy.cauhinh import CauHinh, doc_cau_hinh
from macrostudy.chithem import LoiSuaLichSu, co_sua_chua_commit, kiem_chi_them, la_ban_sao_nong
from macrostudy.chuoi import (
    LoiKhuonMau,
    MoTa,
    doc,
    doc_yaml,
    la_chu,
    ngay_dau,
    them_cuoi,
)
from macrostudy.dubao import (
    DuBao,
    cham,
    da_biet_truoc,
    doc_cham,
    doc_du_bao,
    ghi,
    kiem,
    loi_ngay_du_bao,
    moi_truong_mot_lan,
)
from macrostudy.kichban import (
    BoKichBan,
    Nguon,
    cac_ban,
    cac_bo_de_so,
    dau_hieu_toi_han,
    doc_kich_ban,
    lay_xac_suat,
    loi_buc_tranh,
    loi_kich_ban,
    loi_so,
    so_xac_suat,
)
from macrostudy.kiemtra import ky_mong_doi
from macrostudy.phien import (
    DangChay,
    LanChay,
    bao_thieu,
    cac_lan_hoan_tat_truoc,
    chu_nhat_bi_bo,
    chu_nhat_gan_nhat,
    da_chay_chu_nhat,
    doc_dang_chay,
    doi_moc,
    ghi_dang_chay,
    ghi_lan_chay,
    giu_giai_doan,
    giu_moc,
    giu_nhan,
    ket_luan,
    lan_hoan_tat_truoc,
    nguon_bat_buoc,
    so_giai_doan,
)
from macrostudy.riengtu import LoiCongKhai, bat_buoc_rieng_tu
from macrostudy.sukien import (
    NGOAI_CHUOI,
    TEN_GIAI_DOAN,
    TU_BAN_HANH,
    BangChung,
    SuKien,
    XetSuKien,
    con_da_doi_chieu,
    doc_bang_chung,
    doc_su_kien,
    nhac_van_ban_moi,
    sap_den_han,
    viet_moc,
    xac_nhan_trich,
    xet_su_kien,
)
from macrostudy.thuthap import (
    DOC_TIN_ROI_SU_KIEN,
    MoiTruong,
    chay_can_nhap,
    chay_nhap,
    chay_tai,
    doc_danh_sach,
    kiem_cho_luu,
    ly_do_chua_co,
    ly_do_qua_cu,
    ten_loi,
    viet_so,
)
from macrostudy.trang import dung as dung_trang

_GIO_VIET_NAM = timezone(timedelta(hours=7))
_CAC_BUOC = ("tai", "su-kien")
_KHONG_NGAY = "chưa ghi ngày nào"
# Sau ngày công bố chừng này mà kho vẫn không có số thì gần như chắc là ngày nghỉ.
_THOI_BAO_RIENG = timedelta(days=31)
# Cục Thống kê có khi công bố số của tháng, quý vài ngày trước khi kỳ đó hết.
_SOM_NHAT = timedelta(days=7)
_XA_NHAT = timedelta(days=730)


def main() -> int:
    # Đầu ra đã đóng từ đầu thì sys.stdout là None, và print tự bỏ qua.
    if sys.stdout is not None:
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    goc = Path(__file__).resolve().parents[1]
    hom_nay = ngay_viet_nam(datetime.now(UTC))
    return chay(sys.argv[1:], MoiTruong(goc, hom_nay, in_ra=_in_ra))


def _in_ra(chu: str) -> None:
    """Bên đọc đã đóng đầu ra (như `| head`) thì thôi in, còn việc của lệnh vẫn làm hết."""
    try:
        print(chu, flush=True)
    except BrokenPipeError:
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())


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
        mt.cong_khai = bat_buoc_rieng_tu(
            lambda: mt.lay_repo(mt.goc), lambda: _cau_hinh(mt).da_dong_y_cong_khai
        )
        ch = _cau_hinh(mt)
        kiem_chi_them(mt.goc, ch.da_dong_y_sua, mt.hom_nay)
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


def _cau_hinh(mt: MoiTruong) -> CauHinh:
    return doc_cau_hinh(mt.goc / "cauhinh" / "app.yaml")


def _mo_ta_loi(loi: Exception) -> str:
    """Một dòng cho lỗi bất ngờ. Chỉ lỗi tệp mới kèm lời gốc: lời của lỗi khác có thể nhắc lại
    nguyên văn dữ liệu vừa đọc."""
    khung = traceback.extract_tb(loi.__traceback__)
    cua_minh = [k for k in khung if Path(k.filename).parent == Path(__file__).parent]
    cho = f" tại {Path(cua_minh[-1].filename).name} dòng {cua_minh[-1].lineno}" if cua_minh else ""
    chi_tiet = f": {loi}" if isinstance(loi, OSError) else ""
    return f"{ten_loi(loi)}{cho}{chi_tiet}"


# --- an-toan, doi-chieu ---


def _kiem_doc_duoc(mt: MoiTruong) -> None:
    """Dòng hỏng thì báo ngay từ đầu buổi, khi còn lùi lại được, thay vì ở lệnh cuối cùng."""
    can_doc = [
        ("dubao/dubao.jsonl", doc_du_bao),
        ("dubao/cham.jsonl", doc_cham),
        *(
            (f"dulieu/{tep.name}", lambda t: doc(t.stem, t.parent))
            for tep in sorted((mt.goc / "dulieu").glob("*.csv"))
        ),
        *(
            (f"kichban/{tep.name}", doc_kich_ban)
            for tep in cac_ban(mt.goc / "kichban", ".yaml", date.max)
        ),
    ]
    hong = []
    for ten, doc_tep in can_doc:
        try:
            doc_tep(mt.goc / ten)
        except LoiKhuonMau as loi:
            hong.append((ten, loi))
    if not hong:
        return
    dong = ["Có tệp không đọc được.", *(f"- {ten}: {loi}" for ten, loi in hong)]
    lui = [ten for ten, _ in hong if co_sua_chua_commit(mt.goc, ten)]
    if lui:
        dong += [
            "Phần hỏng chưa commit: đưa tệp về bản đã commit bằng lệnh dưới đây, rồi làm lại bước"
            " đã ghi vào nó.",
            f"  git checkout HEAD -- {shlex.join(lui)}",
        ]
    if len(lui) < len(hong):
        dong.append("Tệp mới tạo mà chưa commit thì sửa lại cho đúng; đã commit thì báo chủ app.")
    raise LoiKhuonMau("\n".join(dong))


def _an_toan(mt: MoiTruong, ch: CauHinh) -> int:
    _kiem_doc_duoc(mt)
    repo = "công khai, chủ app đã đồng ý" if mt.cong_khai else "riêng tư"
    if la_ban_sao_nong(mt.goc):
        mt.in_ra(
            f"An toàn: repo đang {repo}. Dữ liệu và dự báo mới chỉ kiểm được ở các commit gần đây,"
            " chưa thấy bị sửa; muốn kiểm đủ thì chạy git fetch --unshallow rồi chạy lại an-toan."
        )
    else:
        mt.in_ra(f"An toàn: repo đang {repo}; dữ liệu và dự báo cũ còn nguyên.")
    if mt.cong_khai:
        mt.in_ra(
            "Ai cũng đọc được repo này: không commit thông tin riêng của chủ app, tài sản, kế hoạch"
            " riêng, mã khóa hay nguyên văn câu trả lời của kết nối."
        )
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
    # Tệp bằng chứng luôn chứa đoạn trích của chính nó, nên so với nó thì cái gì cũng khớp.
    kiem_cho_luu(mt, tep)
    try:
        return tep.read_bytes().decode("utf-8")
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
    for ma in [ma for ma, bc in cac_bc.items() if bc.ngay_lay > mt.hom_nay.isoformat()]:
        ngay_lay = cac_bc.pop(ma).ngay_lay
        bc_hong[ma] = f"ngay_lay {ngay_lay} nằm sau hôm nay; hãy ghi đúng ngày đã lấy"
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

    cac_lan = cac_lan_hoan_tat_truoc(mt.goc / "lanchay", mt.hom_nay)
    thieu = defaultdict(list, {ma: [ly_do] for ma, ly_do in sk_hong.items()})
    de_xet_moc = []
    cac_xet = {ma: xet_su_kien(sk, cac_bc, cac_lan, mt.hom_nay) for ma, sk in cac_sk.items()}
    for ma, sk in cac_sk.items():
        if f"su_kien:{ma}" in ch.da_dong_y_bo:
            thieu[ma].append(
                f"sự kiện vẫn còn mà su_kien:{ma} lại nằm ở da_dong_y_bo trong app.yaml;"
                " còn theo dõi thì xóa mã đó khỏi da_dong_y_bo"
            )
        xet = cac_xet[ma]
        if xet.thieu:
            thieu[ma] += xet.thieu
        if xet.giai_doan:
            _luu_giai_doan(dc, sk, xet)
            if xet.giai_doan != sk.giai_doan or xet.nhan:
                mt.in_ra(_loi_giai_doan(sk, xet.giai_doan, xet.nhan))
        if nhac := xet.nhac + nhac_van_ban_moi(sk, cac_xet):
            mt.in_ra(f"Nhắc, {ma}: {'; '.join(nhac)}. Hãy kiểm lại ngày và giai đoạn.")
        if xet.giai_doan_xet_moc:
            de_xet_moc.append(replace(sk, giai_doan=xet.giai_doan_xet_moc))
    for ma, cac_ly_do in thieu.items():
        ly_do = "; ".join(cac_ly_do)
        bao_thieu(dc, f"su_kien:{ma}", ly_do)
        mt.in_ra(f"Cảnh báo, sự kiện {ma} tính là THIẾU: {ly_do}. Hãy sửa rồi chạy lại su-kien.")

    for ngay, sk, viec in sap_den_han(de_xet_moc, mt.hom_nay, ch.so_ngay_sap_den_han):
        ten = TEN_GIAI_DOAN.get(sk.giai_doan, sk.giai_doan)
        du_kien = "" if sk.giai_doan in TU_BAN_HANH else "dự kiến "
        sau_do = f" Sau đó: {' '.join(sk.sau_khi_het_han.split())}." if viec == "hết hạn" else ""
        mt.in_ra(f"Mốc sắp tới, {ngay}: {sk.id} ({' '.join(sk.ten.split())}, {ten}) {du_kien}{viec}.{sau_do}")
    dc.buoc.append("su-kien")
    ghi_dang_chay(dc, mt.dang_chay)
    de_thieu = (
        " Sự kiện thiếu mà không sửa được hôm nay thì để thiếu và chạy tiếp." if thieu else ""
    )
    mt.in_ra(
        f"Xong bước su-kien: {len(cac_sk)} sự kiện đọc được, {len(thieu)} tính là thiếu.{de_thieu}"
        " Việc tiếp theo: chạy cham, rồi ket-luan."
    )
    return 1 if bc_hong or thieu else 0


def _luu_giai_doan(dc: DangChay, sk: SuKien, xet: XetSuKien) -> None:
    dc.giai_doan[sk.id] = xet.giai_doan
    if xet.nhan:
        dc.nhan[sk.id] = xet.nhan
    if moc := viet_moc(sk):
        dc.moc[sk.id] = moc


def _bo_buoc_su_kien(dc: DangChay) -> None:
    """Kết quả su-kien đã lưu không còn được tính, phải chạy lại."""
    if "su-kien" in dc.buoc:
        dc.buoc.remove("su-kien")
    dc.giai_doan, dc.nhan, dc.moc = {}, {}, {}
    dc.tep_su_kien = {}
    dc.thieu = {ma: ly_do for ma, ly_do in dc.thieu.items() if not ma.startswith("su_kien:")}


def _ma_tep_su_kien(mt: MoiTruong) -> dict[str, str]:
    """Tên -> SHA-256 của mọi mục mà su-kien thấy; rỗng khi mục đó không phải tệp."""
    return {
        f"{ten}/{muc.name}": hashlib.sha256(muc.read_bytes()).hexdigest() if muc.is_file() else ""
        for ten in ("sukien", "bangchung")
        for muc in _cac_muc(mt.goc / ten)
    }


def _cac_muc(thu_muc: Path) -> list[Path]:
    """Mọi thứ trong thư mục, trừ tên bắt đầu bằng dấu chấm. Chưa có thư mục thì rỗng."""
    cac_muc = sorted(thu_muc.iterdir()) if thu_muc.exists() else []
    return [muc for muc in cac_muc if not muc.name.startswith(".")]


def _doc_thu_muc[T: (SuKien, BangChung)](
    thu_muc: Path, doc_tep: Callable[[Path], T]
) -> tuple[dict[str, T], dict[str, str]]:
    """Trả (mã -> nội dung, mã -> lý do hỏng)."""
    tot, hong = {}, {}
    for tep in _cac_muc(thu_muc):
        if not tep.name.endswith(".yaml") or not tep.is_file():
            # vn-thue.yaml.txt là bản lưu nhầm đuôi của vn-thue.
            ma = re.sub(r"(\.ya?ml.*|\.[^.]*)$", "", tep.name, flags=re.IGNORECASE)
            hong[ma] = f"{tep.name}: ở đây chỉ được có tệp mang đuôi .yaml viết thường"
            continue
        try:
            tot[tep.stem] = doc_tep(tep)
        except LoiKhuonMau as loi:
            hong[tep.stem] = str(loi)
    # Một mã có cả tệp .yaml lẫn tệp sai đuôi thì không biết tệp nào đúng.
    return {ma: muc for ma, muc in tot.items() if ma not in hong}, hong


def _loi_giai_doan(sk: SuKien, giai_doan: str, nhan: str) -> str:
    khai, nay = TEN_GIAI_DOAN[sk.giai_doan], TEN_GIAI_DOAN[giai_doan]
    if giai_doan == sk.giai_doan:
        return f"{sk.id}: {nay}, lưu ý: {nhan}."
    if giai_doan == "het_han":
        return f"{sk.id}: đã qua ngày hết hạn {sk.ngay_het_han}, nay tính là {nay}." + (
            f" Lưu ý: {nhan}." if nhan else ""
        )
    return f"{sk.id}: khai là {khai}, chỉ được tính là {nay}. Lý do: {nhan}."


# --- kich-ban ---

_TEN_DAU_HIEU = {
    "chua_toi": "chưa tới ngày kiểm",
    "tu_xem": "tới ngày kiểm, phải tự đọc tin mới biết",
    "chua_co_so": "tới ngày kiểm mà kho chưa có số của kỳ đó",
    "co": "ĐÃ XẢY RA",
    "khong": "không xảy ra",
}


def _kich_ban(mt: MoiTruong, ch: CauHinh) -> int:
    loi = []
    cac_buc = cac_ban(mt.goc / "buctranh", ".md", mt.hom_nay)
    if cac_buc:
        loi += loi_buc_tranh(cac_buc[-1].read_text("utf-8"), Nguon(mt.goc))
    else:
        loi.append("chưa có bức tranh nào ở buctranh/<ngày>.md")
    cac_bo = _cac_bo_de_so(mt, lan_hoan_tat_truoc(mt.goc / "lanchay", mt.hom_nay))
    if not cac_bo:
        loi.append("chưa có kịch bản nào ở kichban/<ngày>.yaml")
    else:
        loi += _loi_bo_moi_nhat(mt, cac_bo)
    for muc in loi:
        mt.in_ra(f"LỖI, {muc}.")
    if loi:
        mt.in_ra("Việc tiếp theo: sửa các lỗi trên rồi chạy lại kich-ban.")
        return 1
    bo = cac_bo[-1]
    mt.in_ra(f"Bức tranh ngày {cac_buc[-1].stem} và kịch bản ngày {bo.ngay} đúng khuôn.")
    for kb in bo.kich_ban:
        mt.in_ra(f"  {kb.xac_suat}% {kb.ten}")
    for kb, dh, ket in dau_hieu_toi_han(bo, mt.du_lieu, mt.hom_nay):
        mt.in_ra(f"Dấu hiệu {kb.id}/{dh.id}, kiểm ngày {dh.ngay_kiem}: {dh.neu} {_TEN_DAU_HIEU[ket]}.")
    if bo.han <= mt.hom_nay.isoformat():
        mt.in_ra("Kịch bản đã hết hạn: ghi kịch bản nào đã xảy ra, rồi viết bộ mới.")
    return 0


def _cac_bo_de_so(mt: MoiTruong, truoc: LanChay | None) -> list[BoKichBan]:
    """Dùng chung cho kich-ban và ket-luan, để hai lệnh không bao giờ nói ngược nhau."""
    return cac_bo_de_so(
        mt.goc / "kichban",
        mt.hom_nay,
        truoc.ngay if truoc else "",
        truoc.xac_suat if truoc else None,
    )


def _loi_bo_moi_nhat(mt: MoiTruong, cac_bo: list[BoKichBan]) -> list[str]:
    *cu, nay = cac_bo
    return loi_kich_ban(nay, cu[0] if cu else None, mt.goc, cu[1:])


def _doi_kich_ban(
    mt: MoiTruong, truoc: LanChay | None
) -> tuple[list[dict], dict[str, str], str, dict[str, int]]:
    """Trả (thay_doi, mã -> tên, lý do thiếu, xác suất nay).

    Kịch bản hỏng thì không nói được là không đổi, và nhật ký giữ xác suất của lần trước.
    """
    giu = truoc.xac_suat if truoc else {}
    try:
        cac_bo = _cac_bo_de_so(mt, truoc)
        if not cac_bo:
            return [], {}, "", {}
        loi = _loi_bo_moi_nhat(mt, cac_bo)
    except LoiKhuonMau as sai:
        loi = [str(sai)]
    if loi:
        return [], {}, f"kịch bản chưa dùng được, hãy chạy kich-ban: {loi[0]}", giu
    nay = lay_xac_suat(cac_bo[-1])
    ten = {kb.id: kb.ten for bo in cac_bo for kb in bo.kich_ban}
    if truoc is None:
        return [], ten, "", nay
    cu = giu or next((lay_xac_suat(bo) for bo in reversed(cac_bo) if bo.ngay <= truoc.ngay), {})
    doi = [
        {"loai": "xac_suat_kich_ban", "id": ma, "tu": tu, "den": den}
        for ma, (tu, den) in (so_xac_suat(cu, nay) if cu else {}).items()
    ]
    return doi, ten, "", nay


def _trang(mt: MoiTruong) -> int:
    dich = mt.goc / "tam" / "trang.html"
    mt.in_ra(f"Đã dựng tam/trang.html: {dung_trang(mt.goc, mt.hom_nay, dich)}.")
    tin = cac_ban(mt.goc / "bantin", ".md", mt.hom_nay)[-1]
    chu = re.sub(r"\[([^\]\n]+)\]\(#[^)\n]*\)", r"\1", tin.read_text("utf-8"))
    for loi in loi_so(chu, Nguon(mt.goc), f"bantin/{tin.name}"):
        mt.in_ra(f"Cảnh báo, {loi}. Hãy thêm mã nguồn hoặc bỏ số đó rồi dựng lại.")
    return 0


# --- du-bao, cham ---


def _du_bao(mt: MoiTruong, ch: CauHinh, ten_tep: str) -> int:
    cac_muc = doc_danh_sach(Path(ten_tep), moi_truong_mot_lan)
    cac_mo_ta = mt.doc_mo_ta()
    so = mt.goc / "dubao" / "dubao.jsonl"
    da_co = {db.id for db, _ in doc_du_bao(so)}
    lay_duoc = doc_dang_chay(mt.dang_chay, mt.hom_nay).lay_duoc
    hop_le, so_tu_choi = [], 0
    for thu_tu, muc in enumerate(cac_muc, 1):
        try:
            db, ngay_cong_bo = _doc_muc_du_bao(muc, mt.hom_nay)
            kiem(db, ngay_cong_bo)
            _kiem_du_bao_voi_kho(mt, db, ngay_cong_bo, cac_mo_ta.get(db.chuoi), lay_duoc)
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


def _kiem_du_bao_voi_kho(
    mt: MoiTruong, db: DuBao, ngay_cong_bo: date, mo_ta: MoTa | None, lay_duoc: list[str]
) -> None:
    cho = f"Dự báo {db.id}"
    if mo_ta is None:
        raise LoiKhuonMau(f"{cho}: không có chuỗi {db.chuoi} trong cauhinh/chuoi")
    dau_ky = ngay_dau(db.ky, mo_ta.tan_suat)
    if dau_ky is None:
        raise LoiKhuonMau(
            f"{cho}: kỳ {db.ky} không đúng dạng của chuỗi có tan_suat là {mo_ta.tan_suat}"
        )
    # Kỳ sau đã có số thì kỳ này chắc chắn đã công bố, dù kho không có số của chính nó.
    cac_diem = doc(db.chuoi, mt.du_lieu)
    da_nhan = {d.ky for d in cac_diem if d.trang_thai == "nhan"}
    ky_da_co = max((d.ky for d in cac_diem), default="")
    if db.ky <= ky_da_co:
        raise LoiKhuonMau(
            f"{cho}: kho đã có số của kỳ {ky_da_co}, nên kỳ {db.ky} không còn là dự báo"
        )
    if mo_ta.tan_suat == "ngay" and (ly_do := loi_ngay_du_bao(mo_ta, dau_ky, da_nhan)):
        raise LoiKhuonMau(f"{cho}: {ly_do}")
    if not mo_ta.thap <= db.nguong <= mo_ta.cao:
        raise LoiKhuonMau(
            f"{cho}: nguong {viet_so(db.nguong)} nằm ngoài khoảng {viet_so(mo_ta.thap)} tới"
            f" {viet_so(mo_ta.cao)} mà chuỗi {db.chuoi} nhận; hãy xem lại đơn vị"
        )
    if ngay_cong_bo < dau_ky:
        raise LoiKhuonMau(f"{cho}: ngày công bố {ngay_cong_bo} đứng trước ngày đầu của kỳ {db.ky}")
    if mo_ta.tan_suat != "ngay" and ngay_cong_bo < _ngay_cuoi(mo_ta, db.ky) - _SOM_NHAT:
        raise LoiKhuonMau(
            f"{cho}: ngày công bố {ngay_cong_bo} quá sớm, kỳ {db.ky} tới"
            f" {_ngay_cuoi(mo_ta, db.ky)} mới hết"
        )
    if dau_ky - mt.hom_nay > _XA_NHAT:
        raise LoiKhuonMau(f"{cho}: kỳ {db.ky} còn hơn hai năm nữa, hãy chọn kỳ gần hơn")
    if db.ky <= ky_mong_doi(mo_ta, ngay_cong_bo - timedelta(days=31)):
        raise LoiKhuonMau(
            f"{cho}: ngày công bố {ngay_cong_bo} quá muộn, số của kỳ {db.ky} phải ra từ hơn"
            " một tháng trước đó"
        )
    if db.chuoi not in lay_duoc and _da_het_ky(mo_ta, db.ky, dau_ky, mt.hom_nay):
        raise LoiKhuonMau(
            f"{cho}: kỳ {db.ky} đã kết thúc mà hôm nay chưa lấy được số của {db.chuoi}, nên có thể"
            " số đã ra rồi; hãy chạy tai trước, và nhap nếu chuỗi lấy qua kết nối"
        )
    if ly_do := ly_do_qua_cu(mt, mo_ta):
        raise LoiKhuonMau(f"{cho}: chưa được dự báo {db.chuoi}: {ly_do}")


def _ngay_cuoi(mo_ta: MoTa, ky: str) -> date:
    """Ngày cuối của một kỳ tháng, quý hoặc năm."""
    dau = ngay_dau(ky, mo_ta.tan_suat)
    thang = dau.month - 1 + {"thang": 1, "quy": 3, "nam": 12}[mo_ta.tan_suat]
    return date(dau.year + thang // 12, thang % 12 + 1, 1) - timedelta(days=1)


def _da_het_ky(mo_ta: MoTa, ky: str, dau_ky: date, hom_nay: date) -> bool:
    if mo_ta.tan_suat != "ngay":
        return ky <= ky_mong_doi(replace(mo_ta, tre_cong_bo_ngay=0), hom_nay)
    # Kỳ Chủ nhật là của bảng ghi theo ngày gọi, nên số của chính hôm nay cũng đã ra.
    return dau_ky < hom_nay or (dau_ky == hom_nay and dau_ky.isoweekday() == 7)


def _cham(mt: MoiTruong, ch: CauHinh) -> int:
    so_cham = mt.goc / "dubao" / "cham.jsonl"
    da_cham = _ma_da_cham(so_cham)
    cac_mo_ta = mt.doc_mo_ta()
    ket_qua, co_loi = [], False
    qua_lau: list[str] = []
    for db, ngay_cong_bo in doc_du_bao(mt.goc / "dubao" / "dubao.jsonl"):
        if db.id in da_cham:
            continue
        mo_ta = cac_mo_ta.get(db.chuoi)
        chuoi = _kem_ten(db.chuoi, mo_ta.ten if mo_ta else "")
        ten = f"{db.id}, {chuoi} kỳ {db.ky}, công bố {ngay_cong_bo}"
        try:
            if ngay_cong_bo > mt.hom_nay:
                if any(d.ky == db.ky and d.trang_thai == "nhan" for d in doc(db.chuoi, mt.du_lieu)):
                    mt.in_ra(
                        f"{ten}: kho đã có số được nhận nhưng chưa tới ngày công bố đã ghi,"
                        " nên chưa chấm."
                    )
                continue
            if da_biet_truoc(db, mt.du_lieu):
                mt.in_ra(f"{ten}: không chấm được: số đã có trước khi ghi dự báo.")
                continue
            diem = cham([db], mt.du_lieu, mt.hom_nay.isoformat())
            ly_do = "" if diem else _ly_do_chua_co_so(db, mt.du_lieu)
            if _ngay_khong_co_so(db, mt.du_lieu) and mt.hom_nay - ngay_cong_bo > _THOI_BAO_RIENG:
                qua_lau.append(f"{db.id} kỳ {db.ky}")
                continue
        except LoiKhuonMau as loi:
            co_loi = True
            mt.in_ra(f"{ten}: CHƯA CHẤM ĐƯỢC. {loi}.")
            continue
        if not diem:
            mt.in_ra(f"{ten}: {ly_do}.")
            continue
        ket_qua += diem
        mt.in_ra(
            f"{ten}: {'XẢY RA' if diem[0]['dung'] else 'KHÔNG XẢY RA'}. Dự báo {db.dieu_kien}"
            f" {viet_so(db.nguong)}, số thật {viet_so(diem[0]['so_dung_de_cham'])}. App đoán"
            f" {viet_so(round(db.xac_suat * 100, 1))}%, mức nền"
            f" {viet_so(round(db.xac_suat_nen * 100, 1))}%: {_gan_hay_xa(diem[0])}."
        )
    if ket_qua:
        dong = "".join(json.dumps(diem, ensure_ascii=False) + "\n" for diem in ket_qua)
        them_cuoi(so_cham, dong.encode("utf-8"))
        mt.in_ra(
            "Việc tiếp theo: thêm vào dubao/giai-thich.yaml vì sao đoán gần hay xa, cho"
            f" {', '.join(diem['id'] for diem in ket_qua)}."
        )
    if qua_lau:
        mt.in_ra(
            f"{len(qua_lau)} dự báo cũ không chấm được vì kho không có số của ngày đó:"
            f" {', '.join(qua_lau)}."
        )
    mt.in_ra(f"Xong cham: chấm thêm {len(ket_qua)} dự báo. Việc tiếp theo: chạy ket-luan.")
    return 1 if co_loi else 0


def _gan_hay_xa(diem: dict) -> str:
    if diem["brier"] == diem["brier_nen"]:
        return "app đoán ngang mức nền"
    return f"app đoán {'gần' if diem['brier'] < diem['brier_nen'] else 'xa'} hơn mức nền"


def _ly_do_chua_co_so(db: DuBao, du_lieu: Path) -> str:
    """Vì sao dự báo đã tới ngày công bố mà chưa chấm được."""
    if _ngay_khong_co_so(db, du_lieu):
        cac_diem = doc(db.chuoi, du_lieu)
        ky_sau = max((d.ky for d in cac_diem if d.trang_thai == "nhan"), default="")
        if ky_sau > db.ky:
            return (
                f"không chấm được: kho đã có kỳ {ky_sau} mà không có số của kỳ này,"
                " có thể là ngày nghỉ"
            )
    return "đã tới ngày công bố nhưng kho chưa có số được nhận cho kỳ này"


def _ngay_khong_co_so(db: DuBao, du_lieu: Path) -> bool:
    """Dự báo cho một ngày mà kho không có dòng nào, kể cả số đang chờ."""
    return bool(ngay_dau(db.ky, "ngay")) and all(d.ky != db.ky for d in doc(db.chuoi, du_lieu))


def _ma_da_cham(tep: Path) -> set[str]:
    return {diem["id"] for diem in doc_cham(tep)}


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
    # Sự kiện vẫn còn tệp, chỉ là chưa dùng được, thì lời đồng ý bỏ không làm mất giai đoạn cũ.
    da_dong_y_bo = [ma for ma in ch.da_dong_y_bo if ma not in dc.thieu]
    thay_doi = []
    # Chưa chạy su-kien thì chưa đọc sự kiện nào, không phải là sự kiện bị mất.
    if "su-kien" in dc.buoc:
        thay_doi, vang_mat = so_giai_doan(truoc_giai_doan, dc.giai_doan, da_dong_y_bo)
        thieu = vang_mat | thieu
    doi_kb, ten_kb, thieu_kb, xac_suat = _doi_kich_ban(mt, truoc)
    thay_doi = [*thay_doi, *doi_kb]
    if thieu_kb:
        thieu["kich_ban"] = thieu_kb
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
        giai_doan=giu_giai_doan(truoc_giai_doan, dc.giai_doan, da_dong_y_bo),
        nhan=giu_nhan(truoc, dc, da_dong_y_bo),
        moc=giu_moc(truoc, dc, da_dong_y_bo),
        trang_da_mo=dc.trang_da_mo,
        xac_suat=xac_suat,
    )
    try:
        ghi_lan_chay(lc, mt.goc / "lanchay")
        khong_ghi = ""
    except LoiKhuonMau as loi:
        khong_ghi = str(loi)
    ten = _ten_doi_thuong(mt, ch, cac_mo_ta, lc)
    ten |= {f"kich_ban:{ma}": ten_doi for ma, ten_doi in ten_kb.items()}
    _in_ket_luan(mt, lc, ten)
    for ma, (tu, den) in doi_moc(truoc, dc).items():
        cho = _kem_ten(ma, ten[f"su_kien:{ma}"])
        mt.in_ra(f"Lưu ý, {cho}: mốc đổi từ {tu or _KHONG_NGAY} sang {den or _KHONG_NGAY}.")
    for ma, mo_ta in cac_mo_ta.items():
        if ma not in bat_buoc and (ly_do := ly_do_chua_co(mt, dc, mo_ta)):
            mt.in_ra(f"Cảnh báo, chuỗi không bắt buộc {_kem_ten(ma, mo_ta.ten)}: {ly_do}.")
    con_cho_cham = _canh_bao_chua_cham(mt)
    if khong_ghi:
        mt.in_ra(f"KHÔNG GHI ĐƯỢC NHẬT KÝ của lần chạy này. {khong_ghi}.")
    else:
        mt.in_ra(_viec_sau_ket_luan(list(chua_xong), con_cho_cham))
    return 1 if chua_xong or khong_ghi else 0


def _ten_doi_thuong(
    mt: MoiTruong, ch: CauHinh, cac_mo_ta: dict[str, MoTa], lc: LanChay
) -> dict[str, str]:
    """Mã -> tên để in cạnh mã, gồm cả các sự kiện mà `lc` nhắc tới."""
    ten = {ma: mo_ta.ten for ma, mo_ta in cac_mo_ta.items()}
    ten |= {f"quet:{ma}": trang["ten"] for ma, trang in ch.trang_quet.items()}
    su_kien = {f"su_kien:{ma}" for ma in lc.giai_doan}
    su_kien |= {ma for ma in lc.thieu if ma.startswith("su_kien:")}
    return ten | {ma: _ten_su_kien(mt, ma.removeprefix("su_kien:")) for ma in su_kien}


def _ten_su_kien(mt: MoiTruong, ma: str) -> str:
    """Tệp sai khuôn mà còn đọc được tên thì vẫn lấy; không còn tệp thì rỗng."""
    try:
        ten = doc_yaml(mt.goc / "sukien" / f"{ma}.yaml").get("ten")
    except (LoiKhuonMau, OSError):
        return ""
    return ten if la_chu(ten) else ""


def _kem_ten(ma: str, ten: str) -> str:
    return f"{ma} ({ten})" if ten else ma


def _canh_bao_chua_cham(mt: MoiTruong) -> bool:
    """Trả True khi còn dự báo chấm được hôm nay mà chưa chấm."""
    try:
        da_cham = _ma_da_cham(mt.goc / "dubao" / "cham.jsonl")
        toi_han = [
            db
            for db, ngay_cong_bo in doc_du_bao(mt.goc / "dubao" / "dubao.jsonl")
            if ngay_cong_bo <= mt.hom_nay and db.id not in da_cham
        ]
        so_con = len(cham(toi_han, mt.du_lieu, mt.hom_nay.isoformat()))
    except LoiKhuonMau as loi:
        mt.in_ra(f"Cảnh báo: chưa biết còn dự báo nào chờ chấm không. {loi}.")
        return False
    if so_con:
        mt.in_ra(
            f"Cảnh báo: còn {so_con} dự báo đã tới ngày công bố, kho đã có số mà chưa chấm;"
            " hãy chạy cham rồi chạy lại ket-luan."
        )
    return so_con > 0


def _viec_sau_ket_luan(chua_xong: list[str], con_cho_cham: bool) -> str:
    day_len = (
        "commit mọi tệp đã đổi (dulieu, sukien, bangchung, dubao, lanchay, kichban, buctranh, bantin; cauhinh chỉ khi chủ app"
        " đã đồng ý) rồi đẩy lên GitHub"
    )
    can_chay = [*chua_xong, *(["cham"] if con_cho_cham else [])]
    if not can_chay:
        return f"Việc tiếp theo: {day_len}."
    if "tai" in chua_xong:  # chạy tai thì mọi bước sau nó phải làm lại
        viec = "chạy lại đủ các bước từ tai tới ket-luan"
    else:
        viec = f"chạy {', '.join(can_chay)}, rồi chạy lại ket-luan"
    return (
        f"Việc tiếp theo: {viec}. Xong thì {day_len};"
        " hôm nay không chạy lại được cũng vẫn làm việc này."
    )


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
    return ly_do_chua_co(mt, dc, cac_mo_ta[ma])


def _in_ket_luan(mt: MoiTruong, lc: LanChay, ten: dict[str, str]) -> None:
    mt.in_ra(f"KẾT LUẬN ngày {lc.ngay}: {ket_luan(lc)}")
    if lc.so_voi:
        mt.in_ra(f"So với lần chạy hoàn tất ngày {lc.so_voi}.")
    else:
        mt.in_ra("Đây là lần chạy đầu tiên, chưa có lần hoàn tất nào để so.")
    if lc.khoang_trong:
        mt.in_ra(f"Các Chủ nhật bị bỏ ở giữa: {', '.join(lc.khoang_trong)}.")
    for doi in lc.thay_doi:
        if doi["loai"] == "xac_suat_kich_ban":
            cho = _kem_ten(doi["id"], ten[f"kich_ban:{doi['id']}"])
            tu, den = (f"{x}%" if x is not None else "không có" for x in (doi["tu"], doi["den"]))
            mt.in_ra(f"Thay đổi, kịch bản {cho}: từ {tu} sang {den}.")
            continue
        ma = _kem_ten(doi["id"], ten[f"su_kien:{doi['id']}"])
        den = TEN_GIAI_DOAN[doi["den"]]
        if nhan := lc.nhan.get(doi["id"]):
            den += f" (lưu ý: {nhan})"
        if doi["tu"] is None:
            mt.in_ra(f"Thay đổi, {ma}: sự kiện mới, giai đoạn {den}.")
        else:
            tu = TEN_GIAI_DOAN.get(doi["tu"], doi["tu"])
            mt.in_ra(f"Thay đổi, {ma}: giai đoạn từ {tu} sang {den}.")
    da_noi = {doi["id"] for doi in lc.thay_doi}
    for ma, nhan in lc.nhan.items():
        giai_doan = lc.giai_doan.get(ma)
        if giai_doan in NGOAI_CHUOI and ma not in da_noi:
            cho = _kem_ten(ma, ten[f"su_kien:{ma}"])
            mt.in_ra(f"Lưu ý, {cho}: đang ghi là {TEN_GIAI_DOAN[giai_doan]}, {nhan}.")
    for ma, ly_do in lc.thieu.items():
        mt.in_ra(f"Thiếu, {_kem_ten(ma, ten.get(ma, ''))}: {ly_do}.")


def _kiem_lan_chay(mt: MoiTruong) -> int:
    chu_nhat = chu_nhat_gan_nhat(mt.hom_nay)
    if da_chay_chu_nhat(mt.goc / "lanchay", mt.hom_nay):
        mt.in_ra(f"Đã có lần chạy hoàn tất cho Chủ nhật {chu_nhat}.")
        return 0
    mt.in_ra(
        f"THIẾU: Chủ nhật {chu_nhat} không có lần chạy hoàn tất."
        f" Hãy làm lại đủ các bước: chạy tai, can-nhap, nhap; {DOC_TIN_ROI_SU_KIEN};"
        " cuối cùng chạy cham, ket-luan."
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
    "an-toan": _Lenh(_an_toan, "kiểm repo được phép ghi và dữ liệu cũ còn nguyên"),
    "tai": _Lenh(chay_tai, "tải số và trang từ nguồn công khai"),
    "can-nhap": _Lenh(
        lambda mt: chay_can_nhap(mt, _cau_hinh(mt)),
        "xem chuỗi nào phải lấy qua kết nối",
        chi_doc=True,
    ),
    "nhap": _Lenh(
        lambda mt, ch, tep: chay_nhap(mt, ch, Path(tep)), "nhận số lấy qua kết nối", ("tệp.json",)
    ),
    "doi-chieu": _Lenh(
        _doi_chieu, "kiểm đoạn trích có trong văn bản gốc", ("mã bằng chứng", "tệp văn bản")
    ),
    "su-kien": _Lenh(_su_kien, "kiểm sự kiện, bằng chứng và mốc sắp tới"),
    "kich-ban": _Lenh(_kich_ban, "kiểm bức tranh, kịch bản và dấu hiệu tới ngày xem"),
    "trang": _Lenh(_trang, "dựng trang đọc tam/trang.html từ những gì có trong repo", chi_doc=True),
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
