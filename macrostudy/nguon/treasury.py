"""Bộ Tài chính Mỹ: lợi suất trái phiếu theo ngày, mỗi năm một tệp."""

import csv
from collections.abc import Iterator
from datetime import date, datetime

from macrostudy import tai
from macrostudy.chuoi import Diem
from macrostudy.nguon._chung import KhongDocDuoc, lap_diem

_TEP_NAM = (
    "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/"
    "daily-treasury-rates.csv/{nam}/all?type=daily_treasury_yield_curve"
    "&field_tdr_date_value={nam}&page&_format=csv"
)
_DAU_HIEU = "10 Yr"
_COT = {"us_2y": "2 Yr", "us_10y": "10 Yr"}
URL: dict[str, str] = dict.fromkeys(_COT, _TEP_NAM)


def phan_tich(noi_dung: str, ma: str, ngay_lay: str) -> list[Diem]:
    return lap_diem("treasury", URL[ma], _doc(noi_dung, _COT[ma]), ngay_lay)


def _doc(noi_dung: str, cot: str) -> Iterator[tuple[str, float]]:
    for hang in csv.DictReader(noi_dung.splitlines()):
        # DictReader để ô thừa dưới khóa None, ô thiếu thành giá trị None.
        if None in hang or None in hang.values():
            raise KhongDocDuoc("có dòng lệch số ô so với tiêu đề")
        if hang[cot].strip():
            ngay = datetime.strptime(hang["Date"], "%m/%d/%Y").date()
            yield ngay.isoformat(), float(hang[cot])


def lay_diem(ma: str, hom_nay: date, lay=tai.lay) -> list[Diem]:
    def tai_nam(nam: int) -> str:
        return lay(URL[ma].format(nam=nam), dau_hieu=_DAU_HIEU)

    # Phiên giao dịch đầu năm muộn nhất là 4/1, nên tới 5/1 tệp mới có thể chưa có hoặc còn trống.
    # Sau đó, hoặc khi tải hỏng, mà lùi về tệp năm trước thì số cũ bị coi là số mới nhất.
    dau_nam = (hom_nay.month, hom_nay.day) <= (1, 5)
    try:
        noi_dung = tai_nam(hom_nay.year)
    except tai.ThieuNguon as loi:
        if not (dau_nam and loi.ma_http == 404):
            raise
        noi_dung = tai_nam(hom_nay.year - 1)
    else:
        if dau_nam and _chi_co_tieu_de(noi_dung):
            noi_dung = tai_nam(hom_nay.year - 1)
    return phan_tich(noi_dung, ma, hom_nay.isoformat())


def _chi_co_tieu_de(noi_dung: str) -> bool:
    return noi_dung.startswith("Date,") and len(noi_dung.strip().splitlines()) == 1
