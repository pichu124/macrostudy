"""Chặn ghi dữ liệu vào repo công khai mà chủ app chưa đồng ý."""

import ipaddress
import json
import re
import subprocess
from collections.abc import Callable
from pathlib import Path
from time import sleep
from urllib.parse import urlsplit

from macrostudy.chithem import moi_truong_git
from macrostudy.chuoi import LoiKhuonMau, la_chu

_CONG_KHAI = "Repo đang công khai. Dừng, không ghi gì."
_CHUA_XAC_NHAN = "Chưa hỏi được GitHub repo này công khai hay riêng tư. Dừng, không ghi gì."
_GIAY_CHO = 30
# GitHub trục trặc thì chờ bấy nhiêu giây rồi hỏi lại, để một nhịp mất mạng không hỏng cả buổi.
_CHO_HOI_LAI = (10, 30)


class LoiCongKhai(Exception):
    pass


class _LoiLenh(Exception):
    """Lỗi của git hoặc gh, lời đã viết sẵn cho người đọc."""


class _ThieuLenh(_LoiLenh):
    pass


def bat_buoc_rieng_tu(
    lay: Callable[[], dict], doc_dong_y: Callable[[], list[str]] = lambda: []
) -> bool:
    """Trả True khi repo công khai mà chủ app đã đồng ý, False khi repo riêng tư.

    `doc_dong_y` trả các repo dạng "chủ/tên", chỉ được gọi khi GitHub nói rõ là công khai.
    """
    try:
        thong_tin = lay()
    except Exception as loi:
        # Lời lỗi của thư viện ngoài có thể chứa địa chỉ kèm token.
        ly_do = str(loi) if isinstance(loi, _LoiLenh) else f"{type(loi).__name__}: {loi}"
        ly_do = re.sub(r"\S+(://|@)\S+", "(địa chỉ đã ẩn)", ly_do)
        raise LoiCongKhai(f"{_CHUA_XAC_NHAN} Lý do: {ly_do[:200]}") from loi

    rieng_tu = thong_tin.get("private") if isinstance(thong_tin, dict) else None
    if rieng_tu is True:
        return False
    if rieng_tu is False:
        ten = thong_tin.get("full_name")
        # GitHub không phân biệt chữ hoa, chữ thường trong tên repo.
        if la_chu(ten) and ten.lower() in _doc_ten_da_dong_y(doc_dong_y):
            return True
        goi_la = f" GitHub gọi repo này là {ten}, tên này" if la_chu(ten) else " Repo này"
        raise LoiCongKhai(f"{_CONG_KHAI}{goi_la} chưa có trong da_dong_y_cong_khai.")
    raise LoiCongKhai(f"{_CHUA_XAC_NHAN} Lý do: GitHub trả lời không rõ trường private.")


def _doc_ten_da_dong_y(doc_dong_y: Callable[[], list[str]]) -> set[str]:
    try:
        return {ten.lower() for ten in doc_dong_y()}
    except Exception as loi:
        ly_do = str(loi) if isinstance(loi, LoiKhuonMau) else type(loi).__name__
        raise LoiCongKhai(f"{_CONG_KHAI} Không đọc được lời đồng ý: {ly_do}") from loi


def _kiem_may(dia_chi: str) -> None:
    """Máy chủ phải là GitHub, hay cổng nội bộ mà phiên trên mây dùng để tới GitHub."""
    may = dia_chi.strip()
    may = urlsplit(may).hostname or "" if "://" in may else may.partition(":")[0].split("@")[-1]
    may = may.lower()
    try:
        noi_bo = ipaddress.ip_address(may).is_private
    except ValueError:
        noi_bo = "." not in may
    if not (noi_bo or may == "github.com" or may.endswith(".github.com")):
        raise _LoiLenh("origin không trỏ tới GitHub, nên câu trả lời của GitHub không nói về nó.")


def doc_chu_va_ten(dia_chi: str) -> tuple[str, str]:
    """Lấy (owner, repo) từ địa chỉ của một remote git."""
    loi = ValueError("Không đọc được owner và repo từ địa chỉ của origin.")
    dia_chi = dia_chi.strip()
    if "://" in dia_chi:
        try:
            phan = urlsplit(dia_chi)
        except ValueError:
            # Lời lỗi của urlsplit có thể nhắc lại token trong địa chỉ.
            raise loi from None
        if phan.scheme not in ("http", "https", "ssh") or phan.query or phan.fragment:
            raise loi
        duong_dan = phan.path
    else:
        # Dạng git@may:owner/repo; đường dẫn trên đĩa thì không nhận.
        may, dau, duong_dan = dia_chi.partition(":")
        if not dau or "/" in may:
            raise loi

    doan = duong_dan.strip("/").split("/")
    if len(doan) < 2:
        raise loi
    chu, ten = doan[-2], doan[-1].removesuffix(".git")
    for phan_ten in (chu, ten):
        if not re.fullmatch(r"[A-Za-z0-9._-]+", phan_ten) or phan_ten in (".", ".."):
            raise loi
    return chu, ten


def _chay(*lenh: str) -> str:
    try:
        return subprocess.run(
            lenh,
            capture_output=True,
            text=True,
            check=True,
            timeout=_GIAY_CHO,
            env=moi_truong_git(),
        ).stdout
    except FileNotFoundError as loi:
        raise _ThieuLenh(f"Máy chưa có lệnh {lenh[0]}.") from loi
    except subprocess.TimeoutExpired as loi:
        raise _LoiLenh(f"{lenh[0]} không trả lời sau {_GIAY_CHO} giây.") from loi
    except subprocess.CalledProcessError as loi:
        dong = loi.stderr.strip().splitlines()
        chi_tiet = dong[0] if dong else f"mã thoát {loi.returncode}"
        raise _LoiLenh(f"{lenh[0]} báo lỗi: {chi_tiet}") from loi


def lay_tu_github(goc: Path | None = None) -> dict:
    """Hỏi GitHub về origin của repo ở `goc`; None là repo của thư mục hiện hành."""
    noi = () if goc is None else ("-C", str(goc))
    lay = _chay("git", *noi, "remote", "get-url", "origin")
    chu, ten = doc_chu_va_ten(lay)
    _kiem_may(lay)
    # Nơi đẩy lên có thể đặt khác nơi lấy về, mà dữ liệu thì ra ở nơi đẩy.
    for day in _chay("git", *noi, "remote", "get-url", "--push", "--all", "origin").splitlines():
        _kiem_may(day)
        if tuple(x.lower() for x in doc_chu_va_ten(day)) != (chu.lower(), ten.lower()):
            raise _LoiLenh("origin đẩy lên một repo khác với repo lấy về.")
    for giay in _CHO_HOI_LAI:
        try:
            return _hoi_github(chu, ten)
        except _ThieuLenh:
            raise
        except _LoiLenh:
            sleep(giay)
    return _hoi_github(chu, ten)


def _hoi_github(chu: str, ten: str) -> dict:
    tra_loi = _chay("gh", "api", f"repos/{chu}/{ten}")
    try:
        return json.loads(tra_loi)
    except json.JSONDecodeError as loi:
        raise _LoiLenh("gh trả lời không phải JSON.") from loi
