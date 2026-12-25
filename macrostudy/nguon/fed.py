"""Cục Dự trữ Liên bang Mỹ: lợi suất và lãi suất (H.15), chỉ số USD (H.10).

Đọc tệp XML nén ở trang của từng bản công bố. Địa chỉ CSV ngắn hơn (datadownload/Output.aspx)
ngừng chạy ngày 31/3/2027; Fed chỉ sang tệp này để thay.
"""

import re
from collections.abc import Iterator
from datetime import date

from macrostudy import tai
from macrostudy.chuoi import Diem
from macrostudy.nguon._chung import lap_diem

_TEP = "https://www.federalreserve.gov/releases/{ban}/data/FRB_{ban}_xml.zip"
URL: dict[str, str] = {
    "us_2y": _TEP.format(ban="h15"),
    "us_10y": _TEP.format(ban="h15"),
    # Trung bình tuần; kỳ là ngày thứ Tư kết thúc tuần.
    "us_ls_fed": _TEP.format(ban="h15"),
    "usd_index": _TEP.format(ban="h10"),
}
_MA_FED = {
    "us_2y": "RIFLGFCY02_N.B",
    "us_10y": "RIFLGFCY10_N.B",
    "us_ls_fed": "RIFSPFF_N.WW",
    "usd_index": "JRXWTFB_N.B",
}
_DAU_HIEU = "<frb:Obs "
_SO_KY = 10  # tệp có số từ hàng chục năm trước, xếp cũ trước


def phan_tich(noi_dung: str, ma: str, ngay_lay: str) -> list[Diem]:
    return lap_diem("fed", URL[ma], _doc(noi_dung, _MA_FED[ma]), ngay_lay)


def _doc(noi_dung: str, ma_fed: str) -> Iterator[tuple[str, float]]:
    dau = noi_dung.index(f'SERIES_NAME="{ma_fed}"')
    chuoi = noi_dung[dau : noi_dung.index("</kf:Series>", dau)]
    for the in re.findall(r"<frb:Obs [^>]*>", chuoi)[-_SO_KY:]:
        o = dict(re.findall(r'(\w+)="([^"]*)"', the))
        # Ngày nghỉ có trạng thái khác A và số -9999.
        if o["OBS_STATUS"] == "A":
            yield date.fromisoformat(o["TIME_PERIOD"]).isoformat(), float(o["OBS_VALUE"])


def lay_diem(ma: str, hom_nay: date, lay=tai.lay) -> list[Diem]:
    return phan_tich(lay(URL[ma], dau_hieu=_DAU_HIEU), ma, hom_nay.isoformat())
