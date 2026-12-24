"""Cục Dự trữ Liên bang Mỹ: lợi suất và lãi suất (H.15), chỉ số USD (H.10)."""

import csv
from collections.abc import Iterator
from datetime import date

from macrostudy import tai
from macrostudy.chuoi import Diem
from macrostudy.nguon._chung import KhongDocDuoc, lap_diem

_GOI = (
    "https://www.federalreserve.gov/datadownload/Output.aspx?rel={rel}&series={goi}"
    "&lastobs=10&from=&to=&filetype=csv&label=include&layout=seriescolumn&type=package"
)
_LOI_SUAT = _GOI.format(rel="H15", goi="bf17364827e38702b42a58cf8eaa3f78")
URL: dict[str, str] = {
    "us_2y": _LOI_SUAT,
    "us_10y": _LOI_SUAT,
    # Trung bình tuần; kỳ là ngày thứ Tư kết thúc tuần.
    "us_ls_fed": _GOI.format(rel="H15", goi="8e83f7f17c5cea4d190d85ae6737639f"),
    "usd_index": _GOI.format(rel="H10", goi="122e3bcb627e8e53f1bf72a1a09cfb81"),
}
_COT = {
    "us_2y": "RIFLGFCY02_N.B",
    "us_10y": "RIFLGFCY10_N.B",
    "us_ls_fed": "RIFSPFF_N.WW",
    "usd_index": "JRXWTFB_N.B",
}
_DAU_BANG = "Time Period"


def phan_tich(noi_dung: str, ma: str, ngay_lay: str) -> list[Diem]:
    return lap_diem("fed", URL[ma], _doc(noi_dung, _COT[ma]), ngay_lay)


def _doc(noi_dung: str, ma_cot: str) -> Iterator[tuple[str, float]]:
    hang = [h for h in csv.reader(noi_dung.splitlines()) if h]
    dau = [h[0] for h in hang].index(_DAU_BANG)
    cot = hang[dau].index(ma_cot)
    for h in hang[dau + 1 :]:
        if len(h) != len(hang[dau]):
            raise KhongDocDuoc("có dòng lệch số ô so với tiêu đề")
        if h[cot].strip() not in ("", "ND"):
            yield date.fromisoformat(h[0]).isoformat(), float(h[cot])


def lay_diem(ma: str, hom_nay: date, lay=tai.lay) -> list[Diem]:
    return phan_tich(lay(URL[ma], dau_hieu=_DAU_BANG), ma, hom_nay.isoformat())
