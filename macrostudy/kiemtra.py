"""Số vô lý, số bất thường và số quá cũ."""

from datetime import date, timedelta
from decimal import Decimal

from macrostudy.chuoi import Diem, MoTa, ngay_dau

_LECH_TUONG_DOI = Decimal("0.02")
_LECH_TUYET_DOI = Decimal("0.05")


def xet(mo_ta: MoTa, moi: Diem, truoc: Diem | None, doi_chieu: Diem | None) -> tuple[str, str]:
    """Trả ("nhan" | "cho_xac_nhan" | "chan", lý do)."""
    so = _so(moi.gia_tri)
    if not so.is_finite():
        return "chan", f"Giá trị của kỳ {moi.ky} không phải là một con số"
    ky_nay = f"Kỳ {moi.ky} là {_viet(so)}"
    thap, cao = _so(mo_ta.thap), _so(mo_ta.cao)
    if not thap <= so <= cao:
        khoang = f"từ {_viet(thap)} đến {_viet(cao)} (đơn vị: {mo_ta.don_vi})"
        return "chan", f"{ky_nay}, nằm ngoài khoảng hợp lý {khoang}"
    if truoc is None:
        return "nhan", f"{ky_nay}, nằm trong khoảng hợp lý; chưa có kỳ trước để so"
    if mo_ta.kieu == "cong_don" and truoc.ky[:4] != moi.ky[:4]:
        return "nhan", f"{ky_nay}, nằm trong khoảng hợp lý; số cộng dồn tính lại từ đầu năm"

    so_truoc, buoc = _so(truoc.gia_tri), _so(mo_ta.buoc_bat_thuong)
    lech = abs(so - so_truoc)
    thay_doi = f"{ky_nay}, lệch {_viet(lech)} so với {_viet(so_truoc)} của kỳ {truoc.ky}"
    if lech <= buoc:
        return "nhan", f"{thay_doi}, trong mức thường gặp {_viet(buoc)}"
    bat_thuong = f"{thay_doi}, quá mức thường gặp {_viet(buoc)}"

    so_kia = _so_doi_chieu(moi, doi_chieu)
    if so_kia is None:
        return "cho_xac_nhan", f"{bat_thuong}; cần nguồn thứ hai xác nhận"
    if _khop(so, so_kia):
        return "nhan", f"{bat_thuong}; {doi_chieu.nguon} xác nhận, ghi {_viet(so_kia)}"
    hai_so = f"{moi.nguon} ghi {_viet(so)} còn {doi_chieu.nguon} ghi {_viet(so_kia)}"
    return "cho_xac_nhan", f"{bat_thuong}; hai nguồn lệch nhau: {hai_so}"


def ky_mong_doi(mo_ta: MoTa, hom_nay: date) -> str:
    """Kỳ mới nhất đã qua hạn công bố, tức là hom_nay > cuối kỳ + tre_cong_bo_ngay."""
    # Kỳ cần tìm luôn là kỳ liền trước kỳ chứa ngày này.
    moc = hom_nay - timedelta(days=mo_ta.tre_cong_bo_ngay)
    if mo_ta.tan_suat == "ngay":
        ngay = moc - timedelta(days=1)
        while ngay.weekday() >= 5:
            ngay -= timedelta(days=1)
        return ngay.isoformat()
    thang_dau = {"thang": moc.month, "quy": (moc.month - 1) // 3 * 3 + 1, "nam": 1}
    cuoi_ky = moc.replace(month=thang_dau[mo_ta.tan_suat], day=1) - timedelta(days=1)
    return {
        "thang": cuoi_ky.isoformat()[:7],
        "quy": f"{cuoi_ky.year}-Q{cuoi_ky.month // 3}",
        "nam": str(cuoi_ky.year),
    }[mo_ta.tan_suat]


def qua_cu(mo_ta: MoTa, moi_nhat: Diem | None, hom_nay: date) -> bool:
    if moi_nhat is None:
        return True
    # So chuỗi chữ thì "2026-Q1" lại lớn hơn "2026-11"; kỳ sai dạng phải tính là quá cũ.
    dang_co = ngay_dau(moi_nhat.ky, mo_ta.tan_suat)
    return dang_co is None or dang_co < ngay_dau(ky_mong_doi(mo_ta, hom_nay), mo_ta.tan_suat)


def _so(gia_tri: float) -> Decimal:
    # Qua str để tính đúng trên số thập phân nguồn đã ghi: 1.05 - 1.0 là 0.05, không hơn.
    return Decimal(str(gia_tri))


def _viet(so: Decimal) -> str:
    return f"{so.normalize():f}".replace(".", ",")


def _so_doi_chieu(moi: Diem, doi_chieu: Diem | None) -> Decimal | None:
    """Số của nguồn khác cho cùng kỳ; None khi không dùng để đối chiếu được."""
    if doi_chieu is None or doi_chieu.ky != moi.ky or doi_chieu.nguon == moi.nguon:
        return None
    so = _so(doi_chieu.gia_tri)
    return so if so.is_finite() else None


def _khop(a: Decimal, b: Decimal) -> bool:
    return abs(a - b) <= max(_LECH_TUONG_DOI * max(abs(a), abs(b)), _LECH_TUYET_DOI)
