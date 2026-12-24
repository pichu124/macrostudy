"""World Bank: tăng trưởng GDP theo năm."""

import json
from collections.abc import Iterator
from datetime import date, datetime

from macrostudy import tai
from macrostudy.chuoi import Diem
from macrostudy.nguon._chung import KhongDocDuoc, lap_diem

_CHI_SO = "NY.GDP.MKTP.KD.ZG"
_NUOC = {"vn_gdp_nam": "VNM", "us_gdp_nam": "USA", "tg_gdp_nam": "WLD"}
URL: dict[str, str] = {
    ma: f"https://api.worldbank.org/v2/country/{nuoc}/indicator/{_CHI_SO}?format=json&per_page=10"
    for ma, nuoc in _NUOC.items()
}


def phan_tich(noi_dung: str, ma: str, ngay_lay: str) -> list[Diem]:
    return lap_diem("worldbank", URL[ma], _doc(noi_dung, _NUOC[ma]), ngay_lay)


def _doc(noi_dung: str, nuoc: str) -> Iterator[tuple[str, float]]:
    _, cac_nam = json.loads(noi_dung)
    for nam in cac_nam:
        if (nam["countryiso3code"], nam["indicator"]["id"]) != (nuoc, _CHI_SO):
            raise KhongDocDuoc("số của nước hoặc chỉ số khác")
        if nam["value"] is not None:
            yield f"{datetime.strptime(nam['date'], '%Y').year:04}", float(nam["value"])


def lay_diem(ma: str, hom_nay: date, lay=tai.lay) -> list[Diem]:
    return phan_tich(lay(URL[ma], dau_hieu=_CHI_SO), ma, hom_nay.isoformat())
