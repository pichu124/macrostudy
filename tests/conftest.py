import io

import pytest
import requests
from requests.adapters import HTTPAdapter
from urllib3 import HTTPResponse


class _MayChuGia(HTTPAdapter):
    """Đứng thay đường mạng; phần còn lại của `requests` là thật."""

    def __init__(self):
        super().__init__()
        self.cho_san = []
        self.yeu_cau = []
        self.thoi_han = []

    def send(self, request, timeout=None, **_):
        self.yeu_cau.append(request)
        self.thoi_han.append(timeout)
        if not self.cho_san:
            # Không dùng assert: `lay` bắt mọi Exception nên sẽ nuốt mất.
            pytest.fail(f"gọi mạng ngoài dự tính: {request.url}")
        ket_qua = self.cho_san.pop(0)
        if isinstance(ket_qua, Exception):
            raise ket_qua
        ma, than, tieu_de = ket_qua
        tho = HTTPResponse(io.BytesIO(than), tieu_de, ma, preload_content=False)
        return self.build_response(request, tho)


class GiaLap(requests.Session):
    def __init__(self):
        super().__init__()
        self.trust_env = False
        self.may_chu = _MayChuGia()
        self.mount("https://", self.may_chu)

    def tra(self, ma, noi_dung, loai="text/html"):
        than = noi_dung if isinstance(noi_dung, bytes) else noi_dung.encode("utf-8")
        self.may_chu.cho_san.append((ma, than, {"Content-Type": loai} if loai else {}))

    def tra_loi(self, loi):
        self.may_chu.cho_san.append(loi)

    @property
    def so_lan(self):
        return len(self.may_chu.yeu_cau)

    @property
    def tieu_de(self):
        return self.may_chu.yeu_cau[-1].headers

    @property
    def yeu_cau(self):
        return self.may_chu.yeu_cau

    @property
    def thoi_han(self):
        return self.may_chu.thoi_han


@pytest.fixture
def gia_lap():
    return GiaLap()
