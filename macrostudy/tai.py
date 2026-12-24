"""Tải trang công khai. Không lấy được nội dung đúng thì luôn là ThieuNguon."""

import time
import unicodedata
from urllib.parse import urlsplit

import requests

_TIEU_DE = {"User-Agent": "macrostudy/1.0"}
_THOI_HAN = 30  # giây
# ChunkedEncodingError là đường truyền đứt giữa chừng, khi đang nhận nội dung.
_LOI_KET_NOI = (
    requests.ConnectionError,
    requests.Timeout,
    requests.exceptions.ChunkedEncodingError,
)


class ThieuNguon(Exception):
    def __init__(self, nguon: str, ly_do: str):
        super().__init__(f"{nguon}: {ly_do}")
        self.nguon = nguon
        self.ly_do = ly_do


def ten_may_chu(url: str) -> str:
    return urlsplit(url).hostname or url


def lay(
    url: str,
    dau_hieu: str,
    *,
    json_gui: dict | None = None,
    thu: int = 3,
    cho: float = 2.0,
    phien=requests,
) -> str:
    """Nội dung trang. `dau_hieu` là chuỗi chắc chắn có trong nội dung đúng."""
    may_chu = ten_may_chu(url)
    for lan in range(1, thu + 1):
        if lan > 1:
            time.sleep(cho)
        loi_goc = None
        try:
            tra_loi = phien.request(
                "GET" if json_gui is None else "POST",
                url,
                json=json_gui,
                headers=_TIEU_DE,
                timeout=_THOI_HAN,
            )
        except _LOI_KET_NOI as loi:
            ly_do, loi_goc = f"không kết nối được ({type(loi).__name__})", loi
            continue
        except requests.RequestException as loi:
            raise ThieuNguon(may_chu, f"không tải được ({type(loi).__name__})") from loi
        ma = tra_loi.status_code
        if ma == 429 or ma >= 500:
            ly_do = f"máy chủ trả mã {ma}"
            continue
        if not 200 <= ma < 300:
            raise ThieuNguon(may_chu, f"máy chủ trả mã {ma}")
        noi_dung = _doc_chu(tra_loi)
        if _nfc(dau_hieu) not in _nfc(noi_dung):
            raise ThieuNguon(may_chu, f"trả mã {ma} nhưng là trang lỗi, dài {len(noi_dung)} ký tự")
        return noi_dung
    raise ThieuNguon(may_chu, f"{ly_do}, đã thử {thu} lần") from loi_goc


def _doc_chu(tra_loi: requests.Response) -> str:
    # Khi đầu trang không khai, `requests` đoán ISO-8859-1 và làm hỏng chữ Việt.
    if "charset=" not in tra_loi.headers.get("Content-Type", "").lower():
        tra_loi.encoding = "utf-8"
    return tra_loi.text


def _nfc(chu: str) -> str:
    return unicodedata.normalize("NFC", chu)
