"""Chặn ghi dữ liệu vào repo công khai mà chủ app chưa đồng ý."""

import json
import re
import subprocess
from collections.abc import Callable
from pathlib import Path
from urllib.parse import urlsplit

from macrostudy.chithem import moi_truong_git
from macrostudy.chuoi import LoiKhuonMau, la_chu

_CONG_KHAI = "Repo đang công khai. Dừng, không ghi gì."
_CHUA_XAC_NHAN = "Chưa xác nhận được repo là riêng tư. Dừng, không ghi gì."
_GIAY_CHO = 30


class LoiCongKhai(Exception):
    pass


class _LoiLenh(Exception):
    """Lỗi của git hoặc gh, lời đã viết sẵn cho người đọc."""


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
        try:
            dong_y = {ten.lower() for ten in doc_dong_y()}
        except LoiKhuonMau as loi:
            raise LoiCongKhai(f"{_CONG_KHAI} Không đọc được lời đồng ý: {loi}") from loi
        # GitHub không phân biệt chữ hoa, chữ thường trong tên repo.
        ten = thong_tin.get("full_name")
        if la_chu(ten) and ten.lower() in dong_y:
            return True
        raise LoiCongKhai(_CONG_KHAI)
    raise LoiCongKhai(f"{_CHUA_XAC_NHAN} Lý do: GitHub trả lời không rõ trường private.")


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
        raise _LoiLenh(f"Máy chưa có lệnh {lenh[0]}.") from loi
    except subprocess.TimeoutExpired as loi:
        raise _LoiLenh(f"{lenh[0]} không trả lời sau {_GIAY_CHO} giây.") from loi
    except subprocess.CalledProcessError as loi:
        dong = loi.stderr.strip().splitlines()
        chi_tiet = dong[0] if dong else f"mã thoát {loi.returncode}"
        raise _LoiLenh(f"{lenh[0]} báo lỗi: {chi_tiet}") from loi


def lay_tu_github(goc: Path | None = None) -> dict:
    """Hỏi GitHub về origin của repo ở `goc`; None là repo của thư mục hiện hành."""
    noi = () if goc is None else ("-C", str(goc))
    chu, ten = doc_chu_va_ten(_chay("git", *noi, "remote", "get-url", "origin"))
    tra_loi = _chay("gh", "api", f"repos/{chu}/{ten}")
    try:
        return json.loads(tra_loi)
    except json.JSONDecodeError as loi:
        raise _LoiLenh("gh trả lời không phải JSON.") from loi
