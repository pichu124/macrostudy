import os
import shlex
import shutil
import subprocess
from datetime import date
from pathlib import Path

import pytest

from macrostudy.chithem import LoiSuaLichSu, kiem_chi_them, moi_truong_git
from macrostudy.chuoi import them_cuoi

CPI = "dulieu/vn_cpi_yoy.csv"
DU_BAO = "dubao/dubao.jsonl"


class Kho:
    """Repo git thật trong thư mục tạm."""

    def __init__(self, goc):
        self.goc = goc
        goc.mkdir()
        self.git("init", "-q", "-b", "main")

    def git(self, *lenh):
        lenh = ["git", "-C", str(self.goc), *lenh]
        return subprocess.run(lenh, check=True, capture_output=True, text=True).stdout.strip()

    def viet(self, ten, noi_dung):
        tep = self.goc / ten
        tep.parent.mkdir(parents=True, exist_ok=True)
        tep.write_bytes(noi_dung.encode("utf-8"))

    def commit(self, *lenh):
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", "thử", *lenh)
        return self.git("rev-parse", "HEAD")

    def viet_va_commit(self, ten, noi_dung):
        self.viet(ten, noi_dung)
        return self.commit()

    def kiem(self, *duoc_sua):
        kiem_chi_them(self.goc, list(duoc_sua))

    def loi(self, *duoc_sua):
        with pytest.raises(LoiSuaLichSu) as loi:
            self.kiem(*duoc_sua)
        return str(loi.value)


@pytest.fixture
def kho(tmp_path, monkeypatch):
    for bien in [b for b in os.environ if b.startswith("GIT_")]:
        monkeypatch.delenv(bien)
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    for vai in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{vai}_NAME", "Thử")
        monkeypatch.setenv(f"GIT_{vai}_EMAIL", "thu@example.com")
    return Kho(tmp_path / "kho")


# --- Bản đang có so với bản đã commit ---


@pytest.mark.parametrize("ten", [CPI, DU_BAO, "dulieu/lãi suất 12 tháng.csv"])
def test_chi_them_vao_cuoi_thi_qua(kho, ten):
    kho.viet_va_commit(ten, "a\nb\n")
    kho.kiem()
    kho.viet(ten, "a\nb\nc\n")
    kho.kiem()
    kho.viet_va_commit(ten, "a\nb\nc\n")
    kho.kiem()


@pytest.mark.parametrize("ten", [CPI, DU_BAO, "dulieu/lãi suất 12 tháng.csv"])
@pytest.mark.parametrize(
    "noi_dung", ["a\nB\n", "a\n", "", "b\na\n", "a\nx\nb\n", "x\na\nb\n", "a\r\nb\r\n", "a\nb"]
)
def test_sua_ban_da_commit_thi_dung_va_neu_ten_tep(kho, ten, noi_dung):
    kho.viet_va_commit(ten, "a\nb\n")
    kho.viet(ten, noi_dung)
    assert ten in kho.loi()


def test_lenh_khoi_phuc_in_san_chay_duoc_voi_ten_tep_co_dau_cach(kho):
    for ten in (CPI, "dulieu/lãi suất 12 tháng.csv"):
        kho.viet(ten, "a\nb\n")
    kho.commit()
    (kho.goc / CPI).unlink()
    kho.viet("dulieu/lãi suất 12 tháng.csv", "b\n")
    [lenh] = [d for d in kho.loi().splitlines() if "git checkout" in d]
    kho.git(*shlex.split(lenh)[1:])
    kho.kiem()


def test_xoa_tep_da_commit_thi_dung(kho):
    kho.viet_va_commit(CPI, "a\n")
    (kho.goc / CPI).unlink()
    assert CPI in kho.loi()
    shutil.rmtree(kho.goc / "dulieu")
    assert CPI in kho.loi()


def test_doi_ten_tep_chua_commit_thi_dung(kho):
    kho.viet_va_commit(CPI, "a\n")
    kho.git("mv", CPI, "dulieu/khac.csv")
    assert CPI in kho.loi()


def test_tep_moi_chua_commit_thi_qua(kho):
    kho.viet_va_commit(CPI, "a\n")
    kho.viet("dulieu/brent.csv", "x\n")
    kho.viet(DU_BAO, "y\n")
    kho.kiem()


def test_tep_khac_duoc_sua_va_xoa(kho):
    for ten in ("CLAUDE.md", "sukien/x.yaml", "dulieu/ghi-chu.md", "dubao/ghi-chu.txt"):
        kho.viet(ten, "a\nb\n")
    kho.viet("dulieu/con/x.csv", "a\nb\n")
    kho.commit()
    kho.viet("dulieu/con/x.csv", "a\n")
    kho.viet_va_commit("sukien/x.yaml", "c\n")
    (kho.goc / "dulieu/ghi-chu.md").unlink()
    kho.commit()
    kho.viet("CLAUDE.md", "")
    (kho.goc / "dubao/ghi-chu.txt").unlink()
    kho.kiem()


def test_bao_het_cac_tep_vi_pham(kho):
    kho.viet(CPI, "a\n")
    kho.viet(DU_BAO, "a\n")
    kho.commit()
    kho.viet(CPI, "b\n")
    (kho.goc / DU_BAO).unlink()
    loi = kho.loi()
    assert CPI in loi and DU_BAO in loi


# --- Lịch sử ---


@pytest.mark.parametrize("ten", [CPI, DU_BAO, "dulieu/lãi suất 12 tháng.csv"])
@pytest.mark.parametrize("noi_dung", ["a\nB\n", "a\n", "b\na\n"])
def test_commit_bot_dong_thi_dung_va_neu_ma_commit(kho, ten, noi_dung):
    kho.viet_va_commit(ten, "a\nb\n")
    ma = kho.viet_va_commit(ten, noi_dung)
    kho.viet_va_commit(ten, noi_dung + "c\n")
    loi = kho.loi()
    assert ten in loi and ma in loi


@pytest.mark.parametrize("ten", [CPI, DU_BAO, "dulieu/lãi suất 12 tháng.csv"])
@pytest.mark.parametrize("noi_dung", ["a\nx\nb\n", "x\na\nb\n", "a\na\nb\n", "a\nxb\n"])
def test_commit_chen_vao_phan_da_co_thi_dung(kho, ten, noi_dung):
    kho.viet_va_commit(ten, "a\nb\n")
    ma = kho.viet_va_commit(ten, noi_dung)
    kho.viet_va_commit(ten, noi_dung + "c\n")
    loi = kho.loi()
    assert loi.count(ten) == loi.count(f"commit {ma} ") == loi.count(f'- "{ma}"') == 1
    kho.kiem(ma)


def test_commit_chen_o_nhanh_phu_thi_dung(kho):
    kho.viet_va_commit(CPI, "a\nb\n")
    kho.git("checkout", "-q", "-b", "phu")
    ma = kho.viet_va_commit(CPI, "a\nx\nb\n")
    ma_gop = gop(kho, "phu")
    loi = kho.loi()
    assert ma in loi and ma_gop not in loi


def test_them_vao_tep_thieu_xuong_dong_cuoi_thi_qua(kho):
    kho.viet_va_commit(CPI, "a\nb")
    them_cuoi(kho.goc / CPI, b"c\n")
    kho.kiem()
    kho.commit()
    kho.viet_va_commit(CPI, "a\nb\nc\nd\n")
    kho.kiem()


def test_tep_thieu_xuong_dong_cuoi_ma_khong_doi_thi_qua(kho):
    kho.viet_va_commit(CPI, "a\nb")
    kho.kiem()
    kho.viet_va_commit("CLAUDE.md", "x\n")
    kho.kiem()


def test_them_vao_tep_rong_da_commit_thi_qua(kho):
    kho.viet_va_commit(CPI, "")
    kho.viet(CPI, "a\n")
    kho.kiem()
    kho.commit()
    kho.kiem()


def test_keo_dai_dong_cuoi_thieu_xuong_dong_thi_dung(kho):
    kho.viet_va_commit(CPI, "ky,gia_tri\n2026-11,3.1")
    kho.viet(CPI, "ky,gia_tri\n2026-11,3.14\n")
    assert f"{CPI}: phần đã commit bị sửa hoặc bớt" in kho.loi()
    ma = kho.commit()
    assert f"{CPI}: commit {ma}" in kho.loi()


def test_bao_het_cac_commit_va_tep_vi_pham_trong_lich_su(kho, monkeypatch):
    # Đọc theo lô nhỏ hơn số tệp để thấy lô nào cũng được xét.
    monkeypatch.setattr("macrostudy.chithem._SO_TEP_MOI_LO", 2)
    cac_ten = [f"dulieu/{so}.csv" for so in range(5)]
    for ten in cac_ten:
        kho.viet(ten, "a\nb\n")
    kho.commit()
    vi_pham = [(kho.viet_va_commit(ten, "a\nx\nb\n"), ten) for ten in cac_ten]
    loi = kho.loi()
    for ma, ten in vi_pham:
        assert f"{ten}: commit {ma} " in loi
    assert vi_pham[0][0] in kho.loi(*(ma for ma, _ in vi_pham[1:]))
    kho.kiem(*(ma for ma, _ in vi_pham))


def test_so_lan_goi_git_khong_tang_theo_so_commit(kho, monkeypatch):
    def dem():
        cac_lan = []
        that = subprocess.run
        with monkeypatch.context() as m:
            m.setattr(subprocess, "run", lambda *a, **k: cac_lan.append(a) or that(*a, **k))
            kho.kiem()
        return len(cac_lan)

    noi_dung = "a\n"
    kho.viet_va_commit(CPI, noi_dung)
    kho.viet_va_commit(CPI, noi_dung := noi_dung + "b\n")
    it_commit = dem()
    for _ in range(10):
        kho.viet_va_commit(CPI, noi_dung := noi_dung + "c\n")
    assert dem() == it_commit


def test_commit_xoa_tep_roi_them_lai_van_dung(kho):
    kho.viet_va_commit(CPI, "a\n")
    (kho.goc / CPI).unlink()
    ma = kho.commit()
    assert ma in kho.loi()
    kho.viet_va_commit(CPI, "a\n")
    assert ma in kho.loi()


def test_commit_doi_ten_tep_thi_dung_ke_ca_khi_git_duoc_dat_nhan_doi_ten(kho):
    kho.git("config", "diff.renames", "copies")
    kho.viet_va_commit(CPI, "a\nb\n")
    kho.git("mv", CPI, "dulieu/khac.csv")
    ma = kho.commit()
    loi = kho.loi()
    assert CPI in loi and ma in loi


def test_chu_app_dong_y_thi_qua_dung_commit_do(kho):
    kho.viet_va_commit(CPI, "a\nb\n")
    mot = kho.viet_va_commit(CPI, "a\nB\n")
    kho.kiem(mot)
    hai = kho.viet_va_commit(CPI, "A\nB\n")
    loi = kho.loi(mot)
    assert hai in loi and mot not in loi
    kho.kiem(hai, mot)


def test_ma_commit_viet_tat_khong_duoc_nhan(kho):
    kho.viet_va_commit(CPI, "a\nb\n")
    ma = kho.viet_va_commit(CPI, "a\n")
    assert ma in kho.loi(ma[:12])


def test_dong_y_mot_commit_khong_cho_sua_ban_dang_co(kho):
    kho.viet_va_commit(CPI, "a\nb\n")
    ma = kho.viet_va_commit(CPI, "a\n")
    kho.viet(CPI, "b\n")
    assert CPI in kho.loi(ma)


def tach_nhanh(kho):
    """Hai nhánh cùng thêm một dòng vào một tệp, đang gộp dở vì trùng chỗ."""
    kho.viet_va_commit(CPI, "a\n")
    kho.git("checkout", "-q", "-b", "phu")
    kho.viet_va_commit(CPI, "a\nphu\n")
    kho.git("checkout", "-q", "main")
    kho.viet_va_commit(CPI, "a\nchinh\n")
    gop = subprocess.run(["git", "-C", str(kho.goc), "merge", "-q", "phu"], capture_output=True)
    assert gop.returncode == 1


@pytest.mark.parametrize("noi_dung", ["a\nchinh\n", "a\nphu\n", "a\n"])
def test_commit_gop_lam_mat_dong_cua_mot_nhanh_thi_dung(kho, noi_dung):
    tach_nhanh(kho)
    ma = kho.viet_va_commit(CPI, noi_dung)
    kho.viet_va_commit(CPI, noi_dung + "moi\n")
    loi = kho.loi()
    assert loi.count(CPI) == loi.count(f"commit gộp {ma} ") == loi.count(f'- "{ma}"') == 1
    kho.kiem(ma)


def test_commit_gop_giu_du_dong_hai_nhanh_thi_qua(kho):
    tach_nhanh(kho)
    kho.viet_va_commit(CPI, "a\nchinh\nphu\n")
    kho.kiem()


def test_bot_dong_o_nhanh_phu_roi_tra_lai_van_dung(kho):
    kho.viet_va_commit(CPI, "a\nb\n")
    kho.git("checkout", "-q", "-b", "phu")
    ma = kho.viet_va_commit(CPI, "a\n")
    kho.viet_va_commit(CPI, "a\nb\n")
    kho.git("checkout", "-q", "main")
    kho.viet_va_commit("CLAUDE.md", "x\n")
    kho.git("merge", "-q", "--no-ff", "--no-edit", "phu")
    assert ma in kho.loi()


def gop(kho, nhanh, *lenh):
    kho.git("checkout", "-q", "main")
    kho.git("merge", "-q", "--no-ff", "--no-edit", *lenh, nhanh)
    return kho.git("rev-parse", "HEAD")


@pytest.mark.parametrize("ten", [CPI, DU_BAO, "dulieu/lãi suất 12 tháng.csv"])
@pytest.mark.parametrize("noi_dung", ["a\nB\n", "a\n", None])
def test_dong_y_mot_commit_thi_gop_nhanh_do_khong_bi_bao_lai(kho, ten, noi_dung):
    kho.viet_va_commit(ten, "a\nb\n")
    kho.git("branch", "cu")
    kho.git("checkout", "-q", "-b", "sua")
    if noi_dung is None:
        (kho.goc / ten).unlink()
    else:
        kho.viet(ten, noi_dung)
    ma = kho.commit()
    kho.viet_va_commit("cauhinh/app.yaml", ma)
    ma_gop = gop(kho, "sua")
    kho.kiem(ma)
    loi = kho.loi()
    assert ma in loi and ma_gop not in loi

    kho.git("checkout", "-q", "cu")
    kho.viet_va_commit("CLAUDE.md", "x\n")
    gop(kho, "cu")
    kho.kiem(ma)


def test_commit_gop_bo_du_lieu_cua_nhanh_phu_thi_dung(kho):
    kho.viet_va_commit(CPI, "a\n")
    kho.git("checkout", "-q", "-b", "phu")
    kho.viet_va_commit(CPI, "a\nphu\n")
    ma = gop(kho, "phu", "-s", "ours")
    assert ma in kho.loi()


def test_commit_gop_tu_bot_dong_thi_dung(kho):
    kho.viet_va_commit(CPI, "a\nb\n")
    kho.git("checkout", "-q", "-b", "phu")
    kho.viet_va_commit("CLAUDE.md", "x\n")
    gop(kho, "phu", "--no-commit")
    ma = kho.viet_va_commit(CPI, "a\n")
    assert f"commit gộp {ma}" in kho.loi()


def test_commit_gop_doi_tep_git_coi_la_nhi_phan_thi_dung(kho):
    kho.viet(".gitattributes", "*.csv binary\n")
    kho.viet_va_commit(CPI, "a\nb\n")
    kho.git("checkout", "-q", "-b", "phu")
    kho.viet_va_commit("CLAUDE.md", "x\n")
    gop(kho, "phu", "--no-commit")
    ma = kho.viet_va_commit(CPI, "a\n")
    assert f"commit gộp {ma}" in kho.loi()


def test_commit_gop_ba_nhanh_lam_bot_dong_thi_van_bao(kho):
    kho.viet_va_commit(CPI, "a\nb\n")
    kho.git("branch", "phu")
    kho.git("checkout", "-q", "-b", "sua")
    ma = kho.viet_va_commit(CPI, "a\n")
    kho.git("checkout", "-q", "phu")
    kho.viet_va_commit("CLAUDE.md", "x\n")
    kho.git("checkout", "-q", "main")
    kho.viet_va_commit("README.md", "x\n")
    ma_gop = gop(kho, "sua", "phu")
    assert ma_gop in kho.loi(ma)


def test_ban_sao_nong_khong_thay_cho_tach_nhanh_thi_van_bao_commit_gop(kho, tmp_path):
    for lan in range(3):
        kho.viet_va_commit("CLAUDE.md", f"{lan}\n")
    kho.viet_va_commit(CPI, "a\nb\n")
    kho.git("checkout", "-q", "-b", "sua")
    ma = kho.viet_va_commit(CPI, "a\n")
    kho.viet_va_commit("cauhinh/app.yaml", ma)
    ma_gop = gop(kho, "sua")

    def sao(sau):
        dich = tmp_path / f"nong{sau}"
        kho.git("clone", "-q", "--depth", str(sau), kho.goc.as_uri(), str(dich))
        assert (dich / ".git" / "shallow").exists()
        return dich

    with pytest.raises(LoiSuaLichSu, match=ma_gop) as loi:
        kiem_chi_them(sao(2), [ma])
    assert "git fetch --unshallow" in str(loi.value)
    kiem_chi_them(sao(4), [ma])


def test_nhanh_khac_chua_gop_thi_khong_xet(kho):
    kho.viet_va_commit(CPI, "a\nb\n")
    kho.git("checkout", "-q", "-b", "phu")
    kho.viet_va_commit(CPI, "a\n")
    kho.git("checkout", "-q", "main")
    kho.kiem()


def test_tep_git_coi_la_nhi_phan_thi_khong_lot_qua(kho):
    kho.viet(".gitattributes", "*.csv binary\n")
    kho.viet_va_commit(CPI, "a\nb\n")
    ma = kho.viet_va_commit(CPI, "a\n")
    assert ma in kho.loi()


def test_ban_sao_nong_van_kiem_duoc(kho, tmp_path):
    kho.viet_va_commit(CPI, "a\nb\n")
    kho.viet_va_commit(CPI, "a\n")
    kho.viet_va_commit(CPI, "a\nc\n")
    ma = kho.viet_va_commit(CPI, "a\nC\n")
    kho.viet_va_commit(CPI, "a\nC\nd\n")

    def sao(sau):
        dich = tmp_path / f"nong{sau}"
        kho.git("clone", "-q", "--depth", str(sau), kho.goc.as_uri(), str(dich))
        assert (dich / ".git" / "shallow").exists()
        return dich

    kiem_chi_them(sao(1), [])
    ba = sao(3)
    with pytest.raises(LoiSuaLichSu, match=ma):
        kiem_chi_them(ba, [])
    kiem_chi_them(ba, [ma])


# --- Kiểm đúng repo này, với lịch sử thật của nó ---


@pytest.fixture
def kho_bi_sua(kho):
    """Repo có một commit bớt dòng, rồi một commit chỉ thêm. Trả (kho, commit xấu, commit cuối)."""
    kho.viet_va_commit(CPI, "a\nb\n")
    ma = kho.viet_va_commit(CPI, "a\n")
    return kho, ma, kho.viet_va_commit(CPI, "a\nc\n")


@pytest.mark.parametrize(
    "bien, gia_tri",
    [
        ("GIT_DIR", "{khac}/.git"),
        ("GIT_WORK_TREE", "{khac}"),
        ("GIT_COMMON_DIR", "{khac}/.git"),
        ("GIT_OBJECT_DIRECTORY", "{khac}/.git/objects"),
        ("GIT_INDEX_FILE", "{khac}/.git/index"),
        ("GIT_NAMESPACE", "khac"),
        ("GIT_LITERAL_PATHSPECS", "1"),
        ("GIT_GLOB_PATHSPECS", "1"),
        ("GIT_NOGLOB_PATHSPECS", "1"),
        ("GIT_ICASE_PATHSPECS", "1"),
        ("GIT_SHALLOW_FILE", "{cat}"),
        ("GIT_GRAFT_FILE", "{cat}"),
    ],
)
def test_bien_moi_truong_git_khong_doi_duoc_ket_qua(
    kho_bi_sua, tmp_path, monkeypatch, bien, gia_tri
):
    kho, ma, cuoi = kho_bi_sua
    khac = Kho(tmp_path / "khac")
    khac.viet_va_commit("CLAUDE.md", "x\n")
    cat = tmp_path / "cat"  # nói rằng commit cuối không có cha
    cat.write_text(f"{cuoi}\n", encoding="utf-8")
    monkeypatch.setenv(bien, gia_tri.format(khac=khac.goc, cat=cat))
    assert ma in kho.loi()
    kho.kiem(ma)


def test_lich_su_bi_git_replace_che_van_thay(kho_bi_sua):
    kho, ma, cuoi = kho_bi_sua
    kho.git("replace", "--graft", cuoi)
    assert ma in kho.loi()


def test_lich_su_bi_tep_grafts_che_van_thay(kho_bi_sua):
    kho, ma, cuoi = kho_bi_sua
    kho.viet(".git/info/grafts", f"{cuoi}\n")
    assert ma in kho.loi()


def test_moi_truong_git_giu_cac_bien_khac(monkeypatch):
    monkeypatch.setenv("GIT_DIR", "/khac/.git")
    monkeypatch.setenv("GIT_SSL_CAINFO", "/chung_chi.pem")
    sach = moi_truong_git()
    assert "GIT_DIR" not in sach and sach["GIT_NO_REPLACE_OBJECTS"] == "1"
    assert sach["GIT_SSL_CAINFO"] == "/chung_chi.pem" and sach["PATH"] == os.environ["PATH"]
    assert os.environ["GIT_DIR"] == "/khac/.git"


def test_ban_sao_tu_doi_xuong_dong_khong_bi_bao_nham(kho, tmp_path):
    shutil.copy(Path(__file__).parents[1] / ".gitattributes", kho.goc)
    for ten in (CPI, DU_BAO, "dulieu/lãi suất 12 tháng.csv"):
        kho.viet(ten, "a\nb\n")
    kho.commit()
    dich = tmp_path / "ban_sao"
    kho.git("clone", "-q", "-c", "core.autocrlf=true", kho.goc.as_uri(), str(dich))
    kiem_chi_them(dich, [])


# --- Khi không có gì để kiểm, và khi không kiểm được ---


def test_repo_chua_co_commit_nao_thi_qua(kho):
    kho.kiem()
    kho.viet(CPI, "a\n")
    kho.kiem()


def test_chua_co_hai_thu_muc_thi_qua(kho):
    kho.viet_va_commit("CLAUDE.md", "x\n")
    kho.kiem()


def test_khong_phai_repo_git_thi_bao_loi(kho, tmp_path):
    (tmp_path / "thuong").mkdir()
    for goc in (tmp_path / "thuong", tmp_path / "khong_co"):
        with pytest.raises(LoiSuaLichSu, match="Chưa kiểm được"):
            kiem_chi_them(goc, [])


def test_thu_muc_con_cua_repo_thi_bao_loi(kho):
    kho.viet_va_commit("con/dulieu/x.csv", "a\n")
    with pytest.raises(LoiSuaLichSu, match="Chưa kiểm được"):
        kiem_chi_them(kho.goc / "con", [])


def test_nhanh_moi_khong_noi_voi_lich_su_cu_thi_bao_loi(kho):
    kho.viet_va_commit(CPI, "a\n")
    kho.git("checkout", "-q", "--orphan", "moi")
    kho.viet(CPI, "b\n")
    assert "Chưa kiểm được" in kho.loi()


def test_nhanh_hong_khong_bi_coi_la_chua_co_commit(kho):
    kho.viet_va_commit(CPI, "a\n")
    (kho.goc / ".git/refs/heads/main").write_text("hỏng\n", encoding="utf-8")
    assert "Chưa kiểm được" in kho.loi()


def test_thieu_doi_tuong_git_thi_bao_loi(kho):
    kho.viet_va_commit(CPI, "a\n")
    blob = kho.git("rev-parse", f"HEAD:{CPI}")
    (kho.goc / ".git/objects" / blob[:2] / blob[2:]).unlink()
    assert "Chưa kiểm được" in kho.loi()


def test_thieu_ban_cu_cua_tep_thi_bao_loi(kho):
    kho.viet_va_commit(CPI, "a\n")
    blob = kho.git("rev-parse", f"HEAD:{CPI}")
    kho.viet_va_commit(CPI, "a\nb\n")
    (kho.goc / ".git/objects" / blob[:2] / blob[2:]).unlink()
    assert "Chưa kiểm được" in kho.loi()


def test_may_khong_co_git_thi_bao_loi(kho, tmp_path, monkeypatch):
    kho.viet_va_commit(CPI, "a\n")
    monkeypatch.setenv("PATH", str(tmp_path))
    assert "Chưa kiểm được" in kho.loi()


def test_git_khong_tra_loi_thi_bao_loi(kho, tmp_path, monkeypatch):
    lenh = tmp_path / "bin"
    lenh.mkdir()
    (lenh / "git").write_text("#!/bin/sh\nexec sleep 10\n", encoding="utf-8")
    (lenh / "git").chmod(0o755)
    monkeypatch.setenv("PATH", f"{lenh}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setattr("macrostudy.chithem._GIAY_CHO", 0.2)
    assert "Chưa kiểm được" in (loi := kho.loi()) and "không trả lời" in loi


def test_kiem_khong_doi_gi_trong_repo(kho):
    def chup():
        cac_tep = [t for t in kho.goc.rglob("*") if t.is_file()]
        return {t: (t.read_bytes(), t.stat().st_mtime_ns) for t in cac_tep}

    kho.viet_va_commit(CPI, "a\nb\n")
    ma = kho.viet_va_commit(CPI, "a\n")
    kho.viet(CPI, "a\nc\n")
    truoc = chup()
    kho.kiem(ma)
    kho.loi()
    assert chup() == truoc


# --- Bài viết theo ngày ---

NHAT_KY = "lanchay/2020-01-05.json"
GIO_TRUA = "2020-01-0{}T12:00:00+07:00"


@pytest.mark.parametrize("ten", [NHAT_KY, "buctranh/2020-01-05.md", "bantin/2020-01-05.md"])
def test_bai_cua_ngay_cu_khong_duoc_sua_con_hom_nay_thi_duoc(kho, monkeypatch, ten):
    monkeypatch.setenv("GIT_COMMITTER_DATE", GIO_TRUA.format(5))
    kho.viet_va_commit(ten, "a\n")
    kho.viet(ten, "b\n")
    kiem_chi_them(kho.goc, [], date(2020, 1, 5))
    with pytest.raises(LoiSuaLichSu, match="bài của ngày cũ"):
        kiem_chi_them(kho.goc, [], date(2020, 1, 6))
    (kho.goc / ten).unlink()
    with pytest.raises(LoiSuaLichSu, match="không còn"):
        kiem_chi_them(kho.goc, [], date(2020, 1, 6))


@pytest.mark.parametrize("ngay, qua", [(5, True), (6, False)])
def test_commit_sua_bai_cu_thi_bao_ma_commit(kho, monkeypatch, ngay, qua):
    monkeypatch.setenv("GIT_COMMITTER_DATE", GIO_TRUA.format(5))
    kho.viet_va_commit(NHAT_KY, "a\n")
    monkeypatch.setenv("GIT_COMMITTER_DATE", GIO_TRUA.format(ngay))
    ma = kho.viet_va_commit(NHAT_KY, "b\n")
    if qua:
        kho.kiem()
    else:
        assert ma in kho.loi()
        kho.kiem(ma)
