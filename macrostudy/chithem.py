"""Kiểm bằng git rằng dữ liệu và dự báo chỉ được thêm, không bị sửa. Chỉ đọc repo."""

import os
import subprocess
from pathlib import Path

_DUOI = {"dulieu/": ".csv", "dubao/": ".jsonl"}
_BI_SUA = "Dữ liệu và dự báo chỉ được thêm, không được sửa. Dừng, không ghi gì."
_CHUA_KIEM_DUOC = "Chưa kiểm được dữ liệu và dự báo có bị sửa không. Dừng, không ghi gì. Lý do:"
_GIAY_CHO = 60


class LoiSuaLichSu(Exception):
    pass


def kiem_chi_them(goc: Path, duoc_sua: list[str]) -> None:
    """Báo lỗi khi bản đang có hay một commit làm mất dòng cũ, và cả khi không kiểm được.

    `duoc_sua` là mã đầy đủ của các commit chủ app đã đồng ý.
    """
    _kiem_goc(goc)
    if not _co_commit(goc):
        return
    vi_pham = [*_sua_ban_dang_co(goc), *_sua_trong_lich_su(goc, duoc_sua)]
    if vi_pham:
        raise LoiSuaLichSu("\n- ".join([_BI_SUA, *vi_pham]))


def _kiem_goc(goc: Path) -> None:
    dau_repo = os.fsdecode(_git(goc, "rev-parse", "--show-toplevel").removesuffix(b"\n"))
    if not goc.samefile(dau_repo):
        raise LoiSuaLichSu(f"{_CHUA_KIEM_DUOC} {goc} không phải thư mục gốc của repo git.")


def _co_commit(goc: Path) -> bool:
    if _chay_git(goc, "rev-parse", "--verify", "--quiet", "HEAD").returncode == 0:
        return True
    # Repo mới tạo thì không có nhánh nào để liệt kê, cũng không có gì để cảnh báo.
    nhanh = _chay_git(goc, "for-each-ref")
    if nhanh.returncode != 0 or nhanh.stdout or nhanh.stderr:
        raise LoiSuaLichSu(f"{_CHUA_KIEM_DUOC} repo đã có lịch sử nhưng không đọc được HEAD.")
    return False


def _sua_ban_dang_co(goc: Path) -> list[str]:
    vi_pham = []
    for muc in _git(goc, "ls-tree", "-z", "HEAD", *_DUOI).split(b"\0")[:-1]:
        thong_tin, ten = muc.split(b"\t", 1)
        thu_muc = ten[: ten.index(b"/") + 1].decode()
        if not ten.endswith(_DUOI[thu_muc].encode()):
            continue
        da_commit = _git(goc, "cat-file", "blob", thong_tin.split()[2].decode())
        try:
            dang_co = (goc / os.fsdecode(ten)).read_bytes()
        except OSError:
            vi_pham.append(f"{_doc_ten(ten)}: đã commit mà nay không còn hoặc không mở được")
            continue
        if not dang_co.startswith(da_commit):
            vi_pham.append(f"{_doc_ten(ten)}: phần đã commit bị sửa hoặc bớt")
    return vi_pham


def _sua_trong_lich_su(goc: Path, duoc_sua: list[str]) -> list[str]:
    # Mặc định `git log` không xét commit gộp, bỏ qua nhánh phụ không đổi kết quả cuối,
    # và coi đổi tên tệp là không bớt dòng nào.
    xet_het = ("--full-history", "--diff-merges=separate", "--no-renames")
    khuon_in = ("-z", "--numstat", "--format=%H", "--no-show-signature")
    cac_tep = (f":(glob){thu_muc}*{duoi}" for thu_muc, duoi in _DUOI.items())
    ra = _git(goc, "log", *xet_het, *khuon_in, "HEAD", "--", *cac_tep)
    vi_pham = []
    ma = ""
    for muc in ra.split(b"\0"):
        if b"\t" not in muc:
            ma = muc.decode()
            continue
        _, bot, ten = muc.split(b"\t", 2)
        if bot == b"0" or ma in duoc_sua or _chi_nhan_ban_cua_mot_nhanh(goc, ma, ten):
            continue
        viec = "đổi mà git không đếm được dòng" if bot == b"-" else "bớt dòng"
        vi_pham.append(f"{_doc_ten(ten)}: commit {ma} {viec}")
    return list(dict.fromkeys(vi_pham))


def _chi_nhan_ban_cua_mot_nhanh(goc: Path, ma: str, ten: bytes) -> bool:
    """Commit gộp lấy nguyên tệp của một nhánh, còn nhánh kia chưa đổi tệp từ chỗ tách.

    Dòng bị bớt khi đó là do một commit trên nhánh được lấy, và commit ấy đã được xét riêng.
    """
    cac_cha = _git(goc, "rev-parse", f"{ma}^@").decode().split()
    if len(cac_cha) != 2:
        return False
    # Bản sao nông có thể không còn chỗ tách nhánh: khi đó vẫn báo commit gộp.
    cho_tach = _chay_git(goc, "merge-base", *cac_cha).stdout.decode().strip()
    if not cho_tach:
        return False
    gop, mot, hai, goc_chung = (
        _git(goc, "ls-tree", "-z", commit, os.fsdecode(ten)) for commit in (ma, *cac_cha, cho_tach)
    )
    return (gop == hai and mot == goc_chung) or (gop == mot and hai == goc_chung)


def _doc_ten(ten: bytes) -> str:
    return ten.decode("utf-8", "replace")


def _git(goc: Path, *lenh: str) -> bytes:
    kq = _chay_git(goc, *lenh)
    if kq.returncode != 0:
        dong = kq.stderr.decode("utf-8", "replace").strip().splitlines()
        chi_tiet = dong[0] if dong else f"mã thoát {kq.returncode}"
        raise LoiSuaLichSu(f"{_CHUA_KIEM_DUOC} git báo lỗi: {chi_tiet}")
    return kq.stdout


def _chay_git(goc: Path, *lenh: str) -> subprocess.CompletedProcess[bytes]:
    try:
        return subprocess.run(
            ["git", "-C", str(goc), *lenh], capture_output=True, timeout=_GIAY_CHO
        )
    except OSError as loi:
        raise LoiSuaLichSu(f"{_CHUA_KIEM_DUOC} máy không chạy được lệnh git.") from loi
    except subprocess.TimeoutExpired as loi:
        raise LoiSuaLichSu(
            f"{_CHUA_KIEM_DUOC} git không trả lời sau {_GIAY_CHO} giây."
        ) from loi
