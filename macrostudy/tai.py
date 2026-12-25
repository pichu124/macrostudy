"""Tải trang công khai. Không lấy được nội dung đúng thì luôn là ThieuNguon."""

import io
import time
import unicodedata
import zipfile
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
    """`ma_http` là mã của lần trả lời cuối; None khi lỗi không đến từ một mã trả lời."""

    def __init__(self, nguon: str, ly_do: str, ma_http: int | None = None):
        super().__init__(f"{nguon}: {ly_do}")
        self.nguon = nguon
        self.ly_do = ly_do
        self.ma_http = ma_http


def ten_may_chu(url: str) -> str:
    try:
        return urlsplit(url).hostname or url
    except ValueError:
        return url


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
        ma = loi_goc = None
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
        except Exception as loi:
            # `requests` không bọc hết: địa chỉ chuyển hướng hỏng ra ValueError, UnicodeError.
            raise ThieuNguon(may_chu, f"không tải được ({type(loi).__name__})") from loi
        ma = tra_loi.status_code
        if ma == 429 or ma >= 500:
            ly_do = f"máy chủ trả mã {ma}"
            continue
        if not 200 <= ma < 300:
            raise ThieuNguon(may_chu, f"máy chủ trả mã {ma}", ma)
        try:
            noi_dung = _doc_chu(tra_loi)
        except Exception as loi:
            raise ThieuNguon(may_chu, f"không giải mã được ({type(loi).__name__})", ma) from loi
        if _nfc(dau_hieu) in _nfc(noi_dung):
            return noi_dung
        ly_do = f"trả mã {ma} nhưng là trang lỗi, dài {len(noi_dung)} ký tự"
    raise ThieuNguon(may_chu, f"{ly_do}, đã thử {thu} lần", ma) from loi_goc


def _doc_chu(tra_loi: requests.Response) -> str:
    if tra_loi.content.startswith(b"PK"):
        # Tệp nén: số liệu ở tệp *_data.xml, các tệp khác chỉ mô tả khuôn dạng.
        with zipfile.ZipFile(io.BytesIO(tra_loi.content)) as goi:
            (ten,) = [t for t in goi.namelist() if t.endswith("_data.xml")]
            return goi.read(ten).decode("utf-8")
    # Khi đầu trang không khai, `requests` đoán ISO-8859-1 và làm hỏng chữ Việt.
    if "charset=" not in tra_loi.headers.get("Content-Type", "").lower():
        tra_loi.encoding = "utf-8"
    return tra_loi.text


def _nfc(chu: str) -> str:
    return unicodedata.normalize("NFC", chu)
