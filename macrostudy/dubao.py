"""Dự báo ghi trước khi có kết quả, và chấm điểm. Không có hàm nào sửa dòng đã ghi."""

import json
import operator
import re
from dataclasses import asdict, dataclass, fields
from datetime import date, timedelta
from pathlib import Path

from macrostudy.chuoi import (
    LoiKhuonMau,
    MoTa,
    doc,
    la_chu,
    la_ma_chuoi,
    la_so,
    ngay_dau,
    ngay_dau_bat_ky,
    them_cuoi,
)

_SO_SANH = {">": operator.gt, "<": operator.lt}
_TEN_THU = dict(enumerate("thứ Hai,thứ Ba,thứ Tư,thứ Năm,thứ Sáu,thứ Bảy,Chủ nhật".split(","), 1))
_DU_KY_DE_BIET_THU = 5
DU_DE_KET_LUAN = 50  # số dự báo độc lập cần có trước khi nói app đoán giỏi hay dở


@dataclass(frozen=True)
class DuBao:
    id: str
    ngay_ghi: str
    chuoi: str
    ky: str
    dieu_kien: str  # ">" | "<"
    nguong: float
    xac_suat: float
    xac_suat_nen: float
    cach_tinh_nen: str
    lan_cong_bo: str
    the: str | None


_TRUONG = {*(f.name for f in fields(DuBao)), "ngay_cong_bo"}


# --- Ghi và đọc ---


def ghi(db: DuBao, tep: Path, ngay_cong_bo: date) -> None:
    """Thêm một dòng vào cuối tệp. Sai khuôn, muộn hay trùng id thì không ghi gì."""
    kiem(db, ngay_cong_bo)
    if any(cu.id == db.id for cu, _ in doc_du_bao(tep)):
        raise LoiKhuonMau(f"Dự báo {db.id} đã có trong {tep.name}, không được sửa")
    noi_dung = asdict(db) | {"ngay_cong_bo": ngay_cong_bo.isoformat()}
    them_cuoi(tep, json.dumps(noi_dung, ensure_ascii=False).encode("utf-8") + b"\n")


def kiem(db: DuBao, ngay_cong_bo: date) -> None:
    """Báo lỗi khi dự báo sai khuôn, hoặc ghi không trước ngày công bố."""
    loi = _loi_du_bao(db, ngay_cong_bo)
    if loi:
        raise LoiKhuonMau(f"Dự báo {db.id}: {'; '.join(loi)}")


def doc_du_bao(tep: Path) -> list[tuple[DuBao, date]]:
    """Mọi dự báo và ngày công bố, theo thứ tự ghi. Dòng hỏng thì báo lỗi, không bỏ qua."""
    ket_qua = []
    dong_cua: dict[str, int] = {}
    try:
        with tep.open("rb") as f:
            for so_dong, dong in enumerate(f, 1):
                try:
                    db, ngay_cong_bo = _doc_dong(dong)
                    if db.id in dong_cua:
                        raise LoiKhuonMau(f"id {db.id} đã có ở dòng {dong_cua[db.id]}")
                except LoiKhuonMau as loi:
                    raise LoiKhuonMau(f"{tep.name} dòng {so_dong}: {loi}") from loi
                dong_cua[db.id] = so_dong
                ket_qua.append((db, ngay_cong_bo))
    except FileNotFoundError:
        return []
    return ket_qua


def _doc_dong(dong: bytes) -> tuple[DuBao, date]:
    try:
        noi_dung = json.loads(dong.decode("utf-8"), object_pairs_hook=moi_truong_mot_lan)
    except ValueError as loi:
        raise LoiKhuonMau("không phải JSON hợp lệ") from loi
    if not isinstance(noi_dung, dict):
        raise LoiKhuonMau("phải gồm các trường của một dự báo")
    lech = noi_dung.keys() ^ _TRUONG
    if lech:
        raise LoiKhuonMau(f"thiếu hoặc thừa trường: {', '.join(sorted(lech))}")
    ngay_cong_bo = ngay_dau(noi_dung.pop("ngay_cong_bo"), "ngay")
    if ngay_cong_bo is None:
        raise LoiKhuonMau("ngay_cong_bo phải là ngày có thật, dạng 2026-12-24")
    db = DuBao(**noi_dung)
    loi = _loi_du_bao(db, ngay_cong_bo)
    if loi:
        raise LoiKhuonMau("; ".join(loi))
    return db, ngay_cong_bo


def doc_cham(tep: Path) -> list[dict]:
    """Mọi kết quả đã chấm. Dòng hỏng thì báo lỗi: bỏ qua nó là chấm một dự báo hai lần."""
    if not tep.exists():
        return []
    ket_qua = []
    for so_dong, dong in enumerate(tep.read_bytes().splitlines(), 1):
        try:
            diem = json.loads(dong.decode("utf-8"))
            ma = diem["id"]
        except (ValueError, KeyError, TypeError) as loi:
            raise LoiKhuonMau(f"{tep.name} dòng {so_dong}: dòng hỏng, không đọc được id") from loi
        if not la_chu(ma):
            raise LoiKhuonMau(f"{tep.name} dòng {so_dong}: id phải là chữ")
        ket_qua.append(diem)
    return ket_qua


def moi_truong_mot_lan(cap: list[tuple[str, object]]) -> dict:
    """json lặng lẽ lấy giá trị sau khi một trường viết hai lần; ở đây thì báo lỗi."""
    noi_dung = {}
    for truong, gia_tri in cap:
        if truong in noi_dung:
            raise LoiKhuonMau(f"trường {truong} viết hai lần")
        noi_dung[truong] = gia_tri
    return noi_dung


def _loi_du_bao(db: DuBao, ngay_cong_bo: date) -> list[str]:
    loi = []
    # Kho số không có mã hay kỳ sai khuôn, nên dự báo như vậy sẽ không bao giờ được chấm.
    if not la_ma_chuoi(db.chuoi):
        loi.append("chuoi phải là mã chỉ gồm chữ thường không dấu, số và dấu gạch dưới")
    if not ngay_dau_bat_ky(db.ky):
        loi.append("ky phải có dạng 2026-12-24, 2026-12, 2026-Q4 hoặc 2026")
    if not la_chu(db.cach_tinh_nen):
        loi.append("cach_tinh_nen phải là chữ và không để trống")
    # Chỉ nhận một cách viết, để hai mã trông như nhau không bị coi là hai mã khác nhau.
    loi += [
        f"{truong} phải là mã chỉ gồm chữ thường không dấu, số và dấu gạch ngang"
        for truong in ("id", "lan_cong_bo")
        if not _la_ma(getattr(db, truong))
    ]
    if db.the is not None and not _la_ma(db.the):
        loi.append(
            "the phải là mã chỉ gồm chữ thường không dấu, số và dấu gạch ngang,"
            " hoặc null khi không gắn với thẻ nào"
        )
    if db.dieu_kien not in tuple(_SO_SANH):
        loi.append(f"dieu_kien phải là một trong: {', '.join(_SO_SANH)}")
    if not la_so(db.nguong):
        loi.append("nguong phải là một con số hữu hạn")
    if not la_so(db.xac_suat) or not 0.05 <= db.xac_suat <= 0.95:
        loi.append("xac_suat phải là số từ 0.05 đến 0.95")
    if not la_so(db.xac_suat_nen) or not 0 <= db.xac_suat_nen <= 1:
        loi.append("xac_suat_nen phải là số từ 0 đến 1")
    ngay_ghi = ngay_dau(db.ngay_ghi, "ngay")
    if ngay_ghi is None:
        loi.append("ngay_ghi phải là ngày có thật, dạng 2026-12-24")
    elif ngay_ghi >= ngay_cong_bo:
        loi.append(
            f"phải ghi trước khi có kết quả: ngay_ghi {ngay_ghi} không trước"
            f" ngày công bố {ngay_cong_bo}"
        )
    return loi


def _la_ma(gia_tri: object) -> bool:
    return isinstance(gia_tri, str) and re.fullmatch(r"[a-z0-9-]+", gia_tri) is not None


# --- Chuỗi theo ngày: dự báo được cho ngày nào ---


def loi_ngay_du_bao(mo_ta: MoTa, ngay: date, da_nhan: set[str]) -> str:
    """Rỗng khi lần chạy hằng tuần sẽ lưu số của ngày này. `da_nhan` là các kỳ kho đã nhận."""
    cac_thu, vi_sao = _thu_duoc_luu(mo_ta, da_nhan)
    if ngay.isoweekday() in cac_thu:
        return ""
    ke_tiep = next(
        d for n in range(1, 8) if (d := ngay + timedelta(days=n)).isoweekday() in cac_thu
    )
    return (
        f"kỳ {ngay} là {_TEN_THU[ngay.isoweekday()]}, mà với {mo_ta.ma} lần chạy hằng tuần chỉ lưu"
        f" số của ngày {', '.join(_TEN_THU[thu] for thu in sorted(cac_thu))} ({vi_sao});"
        f" ngày hợp lệ kế tiếp là {ke_tiep}"
    )


def _thu_duoc_luu(mo_ta: MoTa, da_nhan: set[str]) -> tuple[set[int], str]:
    """Trả (các thứ trong tuần, 7 là Chủ nhật; vì sao)."""
    cac_ngay = (ngay_dau(ky, "ngay") for ky in sorted(da_nhan))
    thu_da_co = [ngay.isoweekday() for ngay in cac_ngay if ngay]
    if "luu" in mo_ta.quyen.values():
        if len(thu_da_co) >= _DU_KY_DE_BIET_THU:
            return set(thu_da_co), "đúng những thứ kho đang có"
        return {1, 2, 3, 4, 5}, "cuối tuần không có số"
    vi_sao = "mỗi Chủ nhật nguồn chỉ cho lưu số mới nhất"
    # Bảng ghi theo ngày gọi, như lãi suất tiền gửi, thì số mới nhất là của chính Chủ nhật.
    # Một tuần chạy bù ngày khác không đổi được điều đó, nên xét vài kỳ gần nhất.
    if 7 in thu_da_co[-_DU_KY_DE_BIET_THU:]:
        return {7}, f"{vi_sao}, và trong các kỳ gần đây của kho có Chủ nhật"
    return {5}, f"{vi_sao}, là của thứ Sáu"


# --- Chấm ---


def da_biet_truoc(db: DuBao, du_lieu: Path) -> bool:
    """Kho đã có số của kỳ này, kể cả số chờ xác nhận, từ ngày ghi dự báo trở về trước."""
    return any(d.ky == db.ky and d.ngay_lay <= db.ngay_ghi for d in doc(db.chuoi, du_lieu))


def cham(ds: list[DuBao], du_lieu: Path, ngay: str) -> list[dict]:
    """Chấm theo số được nhận đầu tiên của kỳ, không theo số sửa sau.

    Bỏ qua dự báo chưa có số, và dự báo ghi khi đã biết số.
    """
    ket_qua = []
    for db in ds:
        if da_biet_truoc(db, du_lieu):
            continue
        da_nhan = (
            d.gia_tri
            for d in doc(db.chuoi, du_lieu)
            if d.ky == db.ky and d.trang_thai == "nhan"
        )
        so = next(da_nhan, None)
        if so is None:
            continue
        dung = _SO_SANH[db.dieu_kien](so, db.nguong)
        ket_qua.append(
            {
                "id": db.id,
                "dung": dung,
                "brier": (db.xac_suat - dung) ** 2,
                "brier_nen": (db.xac_suat_nen - dung) ** 2,
                "so_dung_de_cham": so,
                "ngay_cham": ngay,
            }
        )
    return ket_qua


def dem_doc_lap(ds: list[DuBao]) -> int:
    """Số nhóm rời nhau, khi cùng lần công bố hoặc cùng thẻ và cùng kỳ thì vào một nhóm."""
    nhom: list[set[tuple]] = []
    for db in ds:
        moc = {("lan_cong_bo", db.lan_cong_bo)}
        if db.the is not None:
            moc.add(("the", db.the, db.ky))
        dinh = [n for n in nhom if n & moc]
        nhom = [n for n in nhom if not n & moc]
        nhom.append(moc.union(*dinh))
    return len(nhom)
