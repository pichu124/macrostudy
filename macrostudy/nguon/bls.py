"""Cục Thống kê Lao động Mỹ: CPI và việc làm. BLS trả chỉ số gốc, mức tăng tính ở đây."""

import json
from collections.abc import Iterator
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal

from macrostudy import tai
from macrostudy.chuoi import Diem
from macrostudy.nguon._chung import KhongDocDuoc, lap_diem

_CHUOI = {
    "us_cpi_yoy": "CUUR0000SA0",
    "us_cpi_loi_yoy": "CUUR0000SA0L1E",
    "us_that_nghiep": "LNS14000000",
    "us_viec_lam": "CES0000000001",
}
URL: dict[str, str] = dict.fromkeys(_CHUOI, "https://api.bls.gov/publicAPI/v2/timeseries/data/")


def phan_tich(noi_dung: str, ma: str, ngay_lay: str) -> list[Diem]:
    return lap_diem("bls", URL[ma], _tinh(noi_dung, ma), ngay_lay)


def _tinh(noi_dung: str, ma: str) -> Iterator[tuple[str, float]]:
    goc = _doc(noi_dung, ma)
    for thang, so in goc.items():
        if ma == "us_viec_lam":
            if thang - 1 not in goc:
                continue
            so -= goc[thang - 1]
        elif ma != "us_that_nghiep":
            if thang - 12 not in goc:
                continue
            tang = (so / goc[thang - 12] - 1) * 100
            so = tang.quantize(Decimal("0.1"), ROUND_HALF_UP)
        yield f"{thang // 12}-{thang % 12 + 1:02}", float(so)


def _doc(noi_dung: str, ma: str) -> dict[int, Decimal]:
    """Số gốc theo tháng; khóa là số tháng đếm liên tục (năm * 12 + tháng - 1)."""
    tra = json.loads(noi_dung)
    if tra["status"] != "REQUEST_SUCCEEDED":
        if any("threshold" in loi for loi in tra["message"]):
            raise tai.ThieuNguon(tai.ten_may_chu(URL[ma]), "đã hết lượt tải trong ngày")
        raise KhongDocDuoc("BLS không xử lý yêu cầu")
    [chuoi] = [c for c in tra["Results"]["series"] if c["seriesID"] == _CHUOI[ma]]
    goc = {}
    for dong in chuoi["data"]:
        # M13 là trung bình cả năm; "-" là tháng BLS không công bố.
        if dong["period"] == "M13" or dong["value"] == "-":
            continue
        ky = datetime.strptime(dong["year"] + dong["period"], "%YM%m")
        thang, so = ky.year * 12 + ky.month - 1, Decimal(dong["value"])
        if thang in goc and goc[thang] != so:
            raise KhongDocDuoc(f"kỳ {ky:%Y-%m} có hai số khác nhau")
        goc[thang] = so
    return goc


def lay_diem(ma: str, hom_nay: date, lay=tai.lay) -> list[Diem]:
    # Tháng 1 thì số mới nhất là của năm trước, và phải so với năm trước nữa.
    yeu_cau = {
        "seriesid": [_CHUOI[ma]],
        "startyear": str(hom_nay.year - 2),
        "endyear": str(hom_nay.year),
    }
    noi_dung = lay(URL[ma], dau_hieu='"status"', json_gui=yeu_cau)
    return phan_tich(noi_dung, ma, hom_nay.isoformat())
