"""Kiểm bằng git rằng dữ liệu và dự báo chỉ được thêm, không bị sửa. Chỉ đọc repo."""

import io
import os
import shlex
import subprocess
from collections.abc import Collection, Iterable
from datetime import UTC, date, datetime, timedelta, timezone
from itertools import batched
from pathlib import Path

_DUOI = {"dulieu/": ".csv", "dubao/": ".jsonl", "kichban/": ".yaml"}
# Bài viết theo ngày: trong chính ngày đó còn viết lại được, qua ngày thì giữ nguyên.
_THEO_NGAY = {"lanchay/": ".json", "buctranh/": ".md", "bantin/": ".md"}
_GIO_VIET_NAM = timezone(timedelta(hours=7))
_BI_SUA = "Dữ liệu và dự báo chỉ được thêm, không được sửa. Dừng, không ghi gì."
_CHUA_KIEM_DUOC = "Chưa kiểm được dữ liệu và dự báo có bị sửa không. Dừng, không ghi gì. Lý do:"
_GIAY_CHO = 60
_SO_TEP_MOI_LO = 200
_BIEN_DOI_REPO = (
    "GIT_DIR",
    "GIT_WORK_TREE",
    "GIT_COMMON_DIR",
    "GIT_OBJECT_DIRECTORY",
    "GIT_INDEX_FILE",
    "GIT_NAMESPACE",
    "GIT_SHALLOW_FILE",
)


class LoiSuaLichSu(Exception):
    pass


def kiem_chi_them(goc: Path, duoc_sua: list[str], hom_nay: date | None = None) -> None:
    """Báo lỗi khi bản đang có hay một commit đổi phần đã có, và cả khi không kiểm được.

    `duoc_sua` là mã đầy đủ của các commit chủ app đã đồng ý. Không có `hom_nay` thì lấy ngày ở
    Việt Nam lúc này.
    """
    hom_nay = hom_nay or datetime.now(UTC).astimezone(_GIO_VIET_NAM).date()
    _kiem_goc(goc)
    if not _co_commit(goc):
        return
    chua_commit = [*_sua_ban_dang_co(goc), *_sua_bai_cu_dang_co(goc, hom_nay)]
    da_commit = [
        *_sua_o_commit_thuong(goc, duoc_sua),
        *_bot_dong_o_commit_gop(goc, duoc_sua),
        *_sua_bai_cu_o_commit(goc, duoc_sua),
    ]
    if not chua_commit and not da_commit:
        return
    dong = [_BI_SUA, *(f"- {loi}" for _, loi in chua_commit + da_commit)]
    if chua_commit:
        dong += _loi_ra_chua_commit(ten for ten, _ in chua_commit)
    if da_commit:
        dong += _loi_ra_da_commit(goc, (ma for ma, _ in da_commit))
    raise LoiSuaLichSu("\n".join(dong))


def la_ban_sao_nong(goc: Path) -> bool:
    """Bản sao chỉ có các commit gần đây, nên phần cũ hơn không kiểm được."""
    return _git(goc, "rev-parse", "--is-shallow-repository").strip() == b"true"


def _loi_ra_chua_commit(cac_ten: Iterable[str]) -> list[str]:
    return [
        "Phần chưa commit: đưa tệp về bản đã commit bằng lệnh dưới đây. Các dòng vừa thêm mà chưa"
        " commit cũng mất, nên sau đó làm lại bước đã thêm chúng.",
        f"  git checkout HEAD -- {shlex.join(cac_ten)}",
    ]


def _loi_ra_da_commit(goc: Path, cac_ma: Iterable[str]) -> list[str]:
    kiem_lai = [
        "Bản sao này thiếu các commit cũ nên có thể báo nhầm commit gộp: chạy"
        " git fetch --unshallow rồi kiểm lại trước đã."
    ]
    return [
        *(kiem_lai if la_ban_sao_nong(goc) else []),
        "Phần đã commit: báo chủ app và dừng ở đây. Chỉ khi chủ app đồng ý với lần sửa đó mới chép"
        " các dòng sau vào da_dong_y_sua trong cauhinh/app.yaml (đang là [] thì bỏ [] đi); không"
        " amend, rebase hay squash.",
        *dict.fromkeys(f'  - "{ma}"' for ma in cac_ma),
    ]


def moi_truong_git() -> dict[str, str]:
    """Biến môi trường để git chỉ đọc đúng repo được chỉ, với lịch sử thật của nó."""
    sach = {
        ten: gia_tri
        for ten, gia_tri in os.environ.items()
        if ten not in _BIEN_DOI_REPO and not (ten.startswith("GIT_") and ten.endswith("_PATHSPECS"))
    }
    # Để trống thì git cũng bỏ qua tệp .git/info/grafts, một cách khác để che bớt lịch sử.
    return sach | {"GIT_NO_REPLACE_OBJECTS": "1", "GIT_GRAFT_FILE": ""}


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


def _chi_noi_them(cu: bytes, moi: bytes) -> bool:
    """Phần thêm phải bắt đầu ở dòng mới: nối vào dòng cuối dở dang (3.1 thành 3.14) là sửa số."""
    if cu and not cu.endswith(b"\n") and moi != cu:
        cu += b"\n"
    return moi.startswith(cu)


def _sua_ban_dang_co(goc: Path) -> list[tuple[str, str]]:
    """Trả (tên tệp, lời báo)."""
    vi_pham = []
    for muc in _git(goc, "ls-tree", "-z", "HEAD", *_DUOI).split(b"\0")[:-1]:
        thong_tin, ten = muc.split(b"\t", 1)
        thu_muc = ten[: ten.index(b"/") + 1].decode()
        if not ten.endswith(_DUOI[thu_muc].encode()):
            continue
        ten_tep = _doc_ten(ten)
        da_commit = _git(goc, "cat-file", "blob", thong_tin.split()[2].decode())
        try:
            dang_co = (goc / os.fsdecode(ten)).read_bytes()
        except OSError:
            loi = f"{ten_tep}: đã commit mà nay không còn hoặc không mở được"
            vi_pham.append((ten_tep, loi))
            continue
        if not _chi_noi_them(da_commit, dang_co):
            vi_pham.append((ten_tep, f"{ten_tep}: phần đã commit bị sửa hoặc bớt"))
    return vi_pham


def _ngay_cua_bai(ten: bytes) -> date | None:
    """Ngày trong tên một bài viết theo ngày; None khi không phải bài như vậy."""
    thu_muc, _, tep = ten.decode("utf-8", "replace").partition("/")
    duoi = _THEO_NGAY.get(f"{thu_muc}/", "")
    if not duoi or not tep.endswith(duoi):
        return None
    try:
        return date.fromisoformat(tep.removesuffix(duoi))
    except ValueError:
        return None


def _sua_bai_cu_dang_co(goc: Path, hom_nay: date) -> list[tuple[str, str]]:
    """Bài của những ngày trước `hom_nay` mà khác bản đã commit. Trả (tên tệp, lời báo)."""
    vi_pham = []
    for muc in _git(goc, "ls-tree", "-z", "HEAD", *_THEO_NGAY).split(b"\0")[:-1]:
        thong_tin, ten = muc.split(b"\t", 1)
        ngay = _ngay_cua_bai(ten)
        if ngay is None or ngay >= hom_nay:
            continue
        ten_tep = _doc_ten(ten)
        try:
            dang_co = (goc / os.fsdecode(ten)).read_bytes()
        except OSError:
            loi = f"{ten_tep}: đã commit mà nay không còn hoặc không mở được"
            vi_pham.append((ten_tep, loi))
            continue
        if dang_co != _git(goc, "cat-file", "blob", thong_tin.split()[2].decode()):
            vi_pham.append((ten_tep, f"{ten_tep}: bài của ngày cũ đã commit mà bị sửa"))
    return vi_pham


def _sua_bai_cu_o_commit(goc: Path, duoc_sua: list[str]) -> list[tuple[str, str]]:
    """Commit sửa hay xóa một bài sau ngày của bài đó. Trả (mã commit, lời báo)."""
    vi_pham = []
    ma, ngay_commit = "", date.min
    ra = _git(
        goc, "log", "--full-history", "--no-renames", "--no-merges", "--diff-filter=MD", "-z",
        "--format=%H %ct", "--no-show-signature", "--raw", "--no-abbrev", "HEAD", "--", *_THEO_NGAY,
    )  # fmt: skip
    cac_muc = iter(ra.split(b"\0")[:-1])
    for muc in cac_muc:
        if b":" not in muc:
            ma, luc = muc.decode().split()
            ngay_commit = datetime.fromtimestamp(int(luc), _GIO_VIET_NAM).date()
            continue
        ten = next(cac_muc)
        ngay = _ngay_cua_bai(ten)
        if ngay is not None and ngay < ngay_commit and ma not in duoc_sua:
            vi_pham.append((ma, f"{_doc_ten(ten)}: commit {ma} sửa hoặc xóa bài của ngày cũ"))
    return vi_pham


def co_sua_chua_commit(goc: Path, ten: str) -> bool:
    """Tệp đã có trong commit cuối, và bản đang có khác bản đó."""
    if _chay_git(goc, "cat-file", "-e", f"HEAD:{ten}").returncode != 0:
        return False
    return _chay_git(goc, "diff", "--quiet", "HEAD", "--", ten).returncode != 0


def _sua_o_commit_thuong(goc: Path, duoc_sua: list[str]) -> list[tuple[str, str]]:
    """Nội dung ở mỗi commit phải bắt đầu bằng đúng nội dung ở commit cha.

    Trả (mã commit, lời báo).
    """
    vi_pham = []
    da_doi = []  # (mã commit, chỗ để báo, mã nội dung ở commit cha, mã nội dung ở commit)
    ma = ""
    cac_muc = iter(_lich_su(goc, "--no-merges", "--raw", "--no-abbrev"))
    for muc in cac_muc:
        if b":" not in muc:
            ma = muc.decode()
            continue
        _, _, cu, moi, viec = muc.split()
        noi = f"{_doc_ten(next(cac_muc))}: commit {ma}"
        if viec == b"A" or ma in duoc_sua:
            continue
        if viec == b"D":
            vi_pham.append((ma, f"{noi} xóa hoặc đổi tên tệp"))
        else:
            da_doi.append((ma, noi, cu, moi))
    for lo in batched(da_doi, _SO_TEP_MOI_LO):
        noi_dung = _doc_noi_dung(goc, {ma_tep for _, _, *cac_ma in lo for ma_tep in cac_ma})
        vi_pham += [
            (ma, f"{noi} sửa, bớt hoặc chèn vào phần đã có")
            for ma, noi, cu, moi in lo
            if not _chi_noi_them(noi_dung[cu], noi_dung[moi])
        ]
    return vi_pham


def _bot_dong_o_commit_gop(goc: Path, duoc_sua: list[str]) -> list[tuple[str, str]]:
    """Gộp hai nhánh cùng thêm dòng là chèn hợp lệ, nên commit gộp chỉ bị xét việc bớt dòng.

    Trả (mã commit, lời báo).
    """
    vi_pham = []
    ma = ""
    # Mặc định `git log` không so commit gộp với từng nhánh cha.
    for muc in _lich_su(goc, "--merges", "--diff-merges=separate", "--numstat"):
        if b"\t" not in muc:
            ma = muc.decode()
            continue
        _, bot, ten = muc.split(b"\t", 2)
        if bot == b"0" or ma in duoc_sua or _chi_nhan_ban_cua_mot_nhanh(goc, ma, ten):
            continue
        viec = "đổi mà git không đếm được dòng" if bot == b"-" else "bớt dòng"
        vi_pham.append((ma, f"{_doc_ten(ten)}: commit gộp {ma} {viec}"))
    return list(dict.fromkeys(vi_pham))


def _lich_su(goc: Path, *cach_xem: str) -> list[bytes]:
    # Mặc định `git log` bỏ qua nhánh phụ không đổi kết quả cuối, và coi đổi tên là không đổi gì.
    xet_het = ("--full-history", "--no-renames")
    khuon_in = ("-z", "--format=%H", "--no-show-signature")
    cac_tep = (f":(glob){thu_muc}*{duoi}" for thu_muc, duoi in _DUOI.items())
    ra = _git(goc, "log", *xet_het, *khuon_in, *cach_xem, "HEAD", "--", *cac_tep)
    return ra.split(b"\0")[:-1]


def _doc_noi_dung(goc: Path, cac_ma: Collection[bytes]) -> dict[bytes, bytes]:
    """Đọc một lượt nhiều tệp theo mã nội dung của chúng trong git."""
    nhap = b"".join(ma + b"\n" for ma in cac_ma)
    ra = io.BytesIO(_git(goc, "cat-file", "--batch", "--buffer", nhap=nhap))
    noi_dung = {}
    for ma in cac_ma:
        _, loai, *co = ra.readline().split()
        if loai != b"blob":
            raise LoiSuaLichSu(f"{_CHUA_KIEM_DUOC} git không đọc được nội dung {ma.decode()}.")
        noi_dung[ma] = ra.read(int(co[0]))
        ra.read(1)  # dấu xuống dòng git thêm sau mỗi tệp
    return noi_dung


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


def _git(goc: Path, *lenh: str, nhap: bytes | None = None) -> bytes:
    kq = _chay_git(goc, *lenh, nhap=nhap)
    if kq.returncode != 0:
        dong = kq.stderr.decode("utf-8", "replace").strip().splitlines()
        chi_tiet = dong[0] if dong else f"mã thoát {kq.returncode}"
        raise LoiSuaLichSu(f"{_CHUA_KIEM_DUOC} git báo lỗi: {chi_tiet}")
    return kq.stdout


def _chay_git(
    goc: Path, *lenh: str, nhap: bytes | None = None
) -> subprocess.CompletedProcess[bytes]:
    try:
        return subprocess.run(
            ["git", "-C", str(goc), *lenh],
            input=nhap,
            capture_output=True,
            timeout=_GIAY_CHO,
            env=moi_truong_git(),
        )
    except OSError as loi:
        raise LoiSuaLichSu(f"{_CHUA_KIEM_DUOC} máy không chạy được lệnh git.") from loi
    except subprocess.TimeoutExpired as loi:
        raise LoiSuaLichSu(
            f"{_CHUA_KIEM_DUOC} git không trả lời sau {_GIAY_CHO} giây."
        ) from loi
