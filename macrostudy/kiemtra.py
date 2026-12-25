"""Số vô lý, số bất thường và số quá cũ."""

from datetime import date, timedelta
from decimal import Decimal

from macrostudy.chuoi import Diem, MoTa, la_so, ngay_dau

_LECH_TUONG_DOI = Decimal("0.02")
_LECH_TUYET_DOI = Decimal("0.05")


def hop_ly(mo_ta: MoTa, gia_tri: float) -> bool:
    return _so(mo_ta.thap) <= _so(gia_tri) <= _so(mo_ta.cao)


def xet(mo_ta: MoTa, moi: Diem, truoc: Diem | None, doi_chieu: Diem | None) -> tuple[str, str]:
    """Trả ("nhan" | "cho_xac_nhan" | "chan", lý do).

    `truoc` là số của kỳ trước, hoặc số đã nhận của chính kỳ này.
    """
    if not la_so(moi.gia_tri):
        return "chan", f"Giá trị của kỳ {moi.ky} không phải là một con số"
    so = _so(moi.gia_tri)
    if not hop_ly(mo_ta, moi.gia_tri):
        chu_so, chu_thap, chu_cao = _viet(so, _so(mo_ta.thap), _so(mo_ta.cao))
        khoang = f"từ {chu_thap} đến {chu_cao} (đơn vị: {mo_ta.don_vi})"
        return "chan", f"Kỳ {moi.ky} là {chu_so}, nằm ngoài khoảng hợp lý {khoang}"
    if truoc is None:
        [chu_so] = _viet(so)
        return "nhan", f"Kỳ {moi.ky} là {chu_so}, nằm trong khoảng hợp lý; chưa có kỳ trước để so"

    so_truoc, buoc = _so(truoc.gia_tri), _so(mo_ta.buoc_bat_thuong)
    lech = abs(so - so_truoc)
    chu_so, chu_truoc, chu_lech, chu_buoc = _viet(so, so_truoc, lech, buoc)
    ky_nay, ky_truoc = f"Kỳ {moi.ky} là {chu_so}", f"{chu_truoc} của kỳ {truoc.ky}"
    thay_doi = f"{ky_nay}, lệch {chu_lech} so với {ky_truoc}"
    if truoc.ky == moi.ky and lech_don_vi(moi, truoc):
        # Hai nguồn hay cùng chép một bảng, nên nguồn thứ hai ghi giống cũng chưa đủ để nhận.
        ly_do = f"{thay_doi} đã ghi, đúng 10, 100 hay 1000 lần, có thể sai đơn vị"
        return "cho_xac_nhan", ly_do
    cong_don = mo_ta.kieu == "cong_don"
    sang_nam = cong_don and truoc.ky[:4] != moi.ky[:4]
    if sang_nam:
        if so < so_truoc:
            return "nhan", f"{ky_nay}, nằm trong khoảng hợp lý; số cộng dồn tính lại từ đầu năm"
        bat_thuong = (
            f"{ky_nay}, bằng hoặc lớn hơn {ky_truoc}, dù số cộng dồn phải tính lại từ đầu năm"
        )
    elif cong_don and so < so_truoc:
        bat_thuong = (
            f"{ky_nay}, giảm {chu_lech} so với {ky_truoc},"
            " dù số cộng dồn trong cùng một năm không thể giảm"
        )
    elif lech <= buoc:
        return "nhan", f"{thay_doi}, trong mức thường gặp {chu_buoc}"
    else:
        bat_thuong = f"{thay_doi}, quá mức thường gặp {chu_buoc}"

    so_kia = _so_doi_chieu(moi, doi_chieu)
    if so_kia is None:
        return "cho_xac_nhan", f"{bat_thuong}; cần nguồn thứ hai xác nhận"
    # Bước nhảy có thể nhỏ hơn mức khớp, nên nguồn còn ghi số cũ cũng "khớp" với số mới.
    gan_so_moi = abs(so - so_kia) < abs(so_truoc - so_kia)
    if _khop(so, so_kia) and (sang_nam or gan_so_moi):
        _, chu_kia = _viet(so_truoc, so_kia)
        return "nhan", f"{bat_thuong}; {doi_chieu.nguon} xác nhận, ghi {chu_kia}"
    _, chu_so, chu_kia = _viet(so_truoc, so, so_kia)
    hai_so = f"{moi.nguon} ghi {chu_so} còn {doi_chieu.nguon} ghi {chu_kia}"
    return "cho_xac_nhan", f"{bat_thuong}; hai nguồn lệch nhau: {hai_so}"


def khop_nhau(a: Diem, b: Diem) -> bool:
    """Hai nguồn ghi gần như cùng một số, theo đúng mức khớp mà `xet` dùng."""
    return _khop(_so(a.gia_tri), _so(b.gia_tri))


def lech_don_vi(a: Diem, b: Diem) -> bool:
    """Số này đúng bằng 10, 100 hay 1000 lần số kia."""
    nho, lon = sorted((abs(_so(a.gia_tri)), abs(_so(b.gia_tri))))
    return nho > 0 and lon in (nho * 10, nho * 100, nho * 1000)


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


def _viet(*cac_so: Decimal) -> list[str]:
    """Tối đa 4 chữ số thập phân; in đủ khi làm tròn khiến hai số khác nhau trông như một."""
    # "z" để không in "-0".
    chu = [f"{so:z.4f}".rstrip("0").rstrip(".") for so in cac_so]
    if len(set(chu)) < len(set(cac_so)):
        chu = [f"{so.normalize():zf}" for so in cac_so]
    return [c.replace(".", ",") for c in chu]


def _so_doi_chieu(moi: Diem, doi_chieu: Diem | None) -> Decimal | None:
    """Số của nguồn khác cho cùng kỳ; None khi không dùng để đối chiếu được."""
    if doi_chieu is None or doi_chieu.ky != moi.ky or doi_chieu.nguon == moi.nguon:
        return None
    return _so(doi_chieu.gia_tri) if la_so(doi_chieu.gia_tri) else None


def _khop(a: Decimal, b: Decimal) -> bool:
    return abs(a - b) <= max(_LECH_TUONG_DOI * max(abs(a), abs(b)), _LECH_TUYET_DOI)
