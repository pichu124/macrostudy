import json
import os
import shutil
import subprocess

import pytest

from macrostudy.chuoi import LoiKhuonMau
from macrostudy.riengtu import (
    LoiCongKhai,
    bat_buoc_rieng_tu,
    doc_chu_va_ten,
    lay_tu_github,
)

CONG_KHAI = "Repo đang công khai. Dừng, không ghi gì."
CHUA_XAC_NHAN = "Chưa hỏi được GitHub repo này công khai hay riêng tư. Dừng, không ghi gì."


@pytest.fixture(autouse=True)
def khong_cho_giua_cac_lan_hoi(monkeypatch):
    da_cho = []
    monkeypatch.setattr("macrostudy.riengtu.sleep", da_cho.append)
    return da_cho


def test_cong_khai_thi_dung():
    with pytest.raises(LoiCongKhai):
        bat_buoc_rieng_tu(lambda: {"private": False})

def test_khong_hoi_duoc_cung_dung():
    def loi(): raise OSError("mất mạng")
    with pytest.raises(LoiCongKhai):
        bat_buoc_rieng_tu(loi)

def test_thieu_truong_private_cung_dung():
    with pytest.raises(LoiCongKhai):
        bat_buoc_rieng_tu(lambda: {})

def test_rieng_tu_thi_chay():
    assert bat_buoc_rieng_tu(lambda: {"private": True}) is False


def test_cong_khai_thi_noi_dang_cong_khai():
    with pytest.raises(LoiCongKhai) as loi:
        bat_buoc_rieng_tu(lambda: {"private": False})
    assert str(loi.value) == f"{CONG_KHAI} Repo này chưa có trong da_dong_y_cong_khai."


@pytest.mark.parametrize(
    "ket_qua",
    [
        {},
        {"private": "true"},
        {"private": "false"},
        {"private": 1},
        {"private": 0},
        {"private": None},
        None,
        [],
        "private",
    ],
)
def test_gia_tri_la_thi_noi_chua_xac_nhan_duoc(ket_qua):
    with pytest.raises(LoiCongKhai) as loi:
        bat_buoc_rieng_tu(lambda: ket_qua)
    assert str(loi.value).startswith(CHUA_XAC_NHAN)
    assert "đang công khai" not in str(loi.value)


# --- Repo công khai mà chủ app đã đồng ý ---


def repo(**sua):
    return lambda: {"private": False, "full_name": "chu/kho"} | sua


@pytest.mark.parametrize("ten", ["chu/kho", "Chu/Kho"])
def test_cong_khai_ma_chu_app_da_dong_y_thi_qua(ten):
    assert bat_buoc_rieng_tu(repo(), lambda: ["a/b", ten]) is True


def test_repo_rieng_tu_thi_khong_can_loi_dong_y():
    def khong_duoc_hoi():
        raise AssertionError("không cần đọc lời đồng ý")

    assert bat_buoc_rieng_tu(repo(private=True), khong_duoc_hoi) is False


@pytest.mark.parametrize("dong_y", [[], ["chu/khac"], ["khac/kho"], ["kho"], ["chu/kho2"]])
def test_loi_dong_y_chi_dung_cho_dung_repo_do(dong_y):
    with pytest.raises(LoiCongKhai) as loi:
        bat_buoc_rieng_tu(repo(), lambda: dong_y)
    assert str(loi.value).startswith(CONG_KHAI)
    assert "GitHub gọi repo này là chu/kho" in str(loi.value)
    assert "da_dong_y_cong_khai" in str(loi.value)


@pytest.mark.parametrize("ten", [None, "", 5, ["chu/kho"]])
def test_khong_biet_ten_repo_thi_loi_dong_y_khong_co_tac_dung(ten):
    with pytest.raises(LoiCongKhai):
        bat_buoc_rieng_tu(repo(full_name=ten), lambda: ["chu/kho"])


@pytest.mark.parametrize("rieng_tu", [None, 0, "false"])
def test_chua_ro_cong_khai_hay_rieng_tu_thi_van_dung_du_da_dong_y(rieng_tu):
    with pytest.raises(LoiCongKhai) as loi:
        bat_buoc_rieng_tu(repo(private=rieng_tu), lambda: ["chu/kho"])
    assert str(loi.value).startswith(CHUA_XAC_NHAN)


@pytest.mark.parametrize(
    "loi_doc, noi",
    [
        (LoiKhuonMau("app.yaml: thiếu trường x"), "thiếu trường x"),
        (IsADirectoryError("/bi/mat/app.yaml"), "IsADirectoryError"),
        (RecursionError("bi mat"), "RecursionError"),
    ],
)
def test_khong_doc_duoc_loi_dong_y_thi_dung_va_noi_vi_sao(loi_doc, noi):
    def hong():
        raise loi_doc

    with pytest.raises(LoiCongKhai) as loi:
        bat_buoc_rieng_tu(repo(), hong)
    assert str(loi.value).startswith(CONG_KHAI) and noi in str(loi.value)
    assert "bi mat" not in str(loi.value) and "/bi/mat" not in str(loi.value)


@pytest.mark.parametrize("goc", [OSError("mất mạng"), ValueError("hỏng"), KeyError("x")])
def test_loi_khi_hoi_thi_giu_nguyen_nhan(goc):
    def loi():
        raise goc

    with pytest.raises(LoiCongKhai) as bat_duoc:
        bat_buoc_rieng_tu(loi)
    assert bat_duoc.value.__cause__ is goc
    assert str(bat_duoc.value).startswith(CHUA_XAC_NHAN)
    assert type(goc).__name__ in str(bat_duoc.value)


def test_loi_bao_khong_lo_dia_chi_co_token():
    def loi():
        raise OSError("không tới được https://bi-mat@github.com/o/r.git")

    with pytest.raises(LoiCongKhai) as bat_duoc:
        bat_buoc_rieng_tu(loi)
    assert "bi-mat" not in str(bat_duoc.value)
    assert "không tới được" in str(bat_duoc.value)


@pytest.mark.parametrize(
    "dia_chi",
    [
        "https://github.com/o/r",
        "https://github.com/o/r/",
        "https://github.com/o/r.git",
        "https://github.com/o/r.git/",
        "https://token@github.com/o/r.git",
        "git@github.com:o/r.git",
        "ssh://git@github.com/o/r.git",
        "http://x@127.0.0.1:1234/git/o/r",
        "https://github.com/o/r\n",
    ],
)
def test_doc_chu_va_ten(dia_chi):
    assert doc_chu_va_ten(dia_chi) == ("o", "r")


def test_ten_co_dau_cham_thi_giu_nguyen():
    assert doc_chu_va_ten("git@github.com:o-1/a.b_c.git") == ("o-1", "a.b_c")


@pytest.mark.parametrize(
    "dia_chi",
    [
        "",
        "https://bi-mat@github.com",
        "https://bi-mat@github.com/r.git",
        "git@github.com:r.git",
        "/home/bi-mat/r",
        "../bi-mat/r",
        "file:///home/bi-mat/r",
        "https://github.com/o/..",
        "https://github.com/o/r?bi-mat=1",
        "https://bi-mat@[github.com/o/r",
    ],
)
def test_dia_chi_khong_doc_duoc_thi_loi_ma_khong_lo(dia_chi):
    with pytest.raises(ValueError) as loi:
        doc_chu_va_ten(dia_chi)
    assert "bi-mat" not in str(loi.value)


@pytest.fixture
def kho_gia(tmp_path, monkeypatch):
    """Kho git thật; chỉ lệnh gh là giả, vì nó là ranh giới với GitHub."""
    kho = tmp_path / "kho"
    subprocess.run(["git", "init", "-q", str(kho)], check=True)
    thu_muc_lenh = tmp_path / "bin"
    thu_muc_lenh.mkdir()
    so_goi = tmp_path / "goi.txt"
    monkeypatch.chdir(kho)
    monkeypatch.setenv("PATH", f"{thu_muc_lenh}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")

    def dung(dia_chi=None, tra_ve="{}", ma_thoat=0, stderr=""):
        if dia_chi:
            subprocess.run(["git", "remote", "add", "origin", dia_chi], check=True)
        gh = thu_muc_lenh / "gh"
        (tmp_path / "tra_ve.txt").write_text(tra_ve, encoding="utf-8")
        (tmp_path / "stderr.txt").write_text(stderr, encoding="utf-8")
        gh.write_text(
            "#!/bin/sh\n"
            f'echo "$@" >> "{so_goi}"\n'
            f'cat "{tmp_path / "tra_ve.txt"}"\n'
            f'cat "{tmp_path / "stderr.txt"}" >&2\n'
            f"exit {ma_thoat}\n",
            encoding="utf-8",
        )
        gh.chmod(0o755)
        return so_goi

    return dung


def test_lay_tu_github_hoi_dung_repo_cua_origin(kho_gia):
    so_goi = kho_gia("git@github.com:o/r.git", json.dumps({"private": True}))
    assert lay_tu_github() == {"private": True}
    assert so_goi.read_text().splitlines() == ["api repos/o/r"]
    assert bat_buoc_rieng_tu(lay_tu_github) is False


def test_gh_bao_loi_thi_dung(kho_gia):
    kho_gia("https://bi-mat@github.com/o/r.git", '{"private": true}', ma_thoat=1)
    with pytest.raises(LoiCongKhai) as loi:
        bat_buoc_rieng_tu(lay_tu_github)
    assert str(loi.value).startswith(CHUA_XAC_NHAN)
    assert "bi-mat" not in str(loi.value)


@pytest.mark.parametrize("so_lan_hong, qua", [(1, True), (2, True), (3, False)])
def test_gh_truc_trac_thoang_qua_thi_hoi_lai(
    kho_gia, tmp_path, khong_cho_giua_cac_lan_hoi, so_lan_hong, qua
):
    so_goi = kho_gia("https://github.com/o/r")
    (tmp_path / "bin" / "gh").write_text(
        f'#!/bin/sh\necho "$@" >> "{so_goi}"\n'
        f'[ "$(wc -l < "{so_goi}")" -gt {so_lan_hong} ] || {{ echo "mất mạng" >&2; exit 1; }}\n'
        """echo '{"private": true}'\n""",
        encoding="utf-8",
    )
    if qua:
        assert lay_tu_github() == {"private": True}
    else:
        assert ly_do_khi_hoi_github() == "gh báo lỗi: mất mạng"
    assert len(so_goi.read_text().splitlines()) == min(so_lan_hong + 1, 3)
    assert khong_cho_giua_cac_lan_hoi == [10, 30][:so_lan_hong]


def test_gh_tra_ve_khong_phai_json_thi_dung(kho_gia):
    kho_gia("https://github.com/o/r", "<html>lỗi</html>")
    with pytest.raises(LoiCongKhai):
        bat_buoc_rieng_tu(lay_tu_github)


def test_khong_co_origin_thi_dung_va_khong_goi_gh(kho_gia):
    so_goi = kho_gia(None, '{"private": true}')
    with pytest.raises(LoiCongKhai):
        bat_buoc_rieng_tu(lay_tu_github)
    assert not so_goi.exists()


def ly_do_khi_hoi_github():
    with pytest.raises(LoiCongKhai) as loi:
        bat_buoc_rieng_tu(lay_tu_github)
    dau, _, ly_do = str(loi.value).partition(" Lý do: ")
    assert dau == CHUA_XAC_NHAN
    return ly_do


@pytest.mark.parametrize(
    "stderr, ma_thoat, ly_do",
    [
        ("gh: Not Found (HTTP 404)\n", 1, "gh báo lỗi: gh: Not Found (HTTP 404)"),
        ("\nplease run: gh auth login\nchi tiết\n", 4, "gh báo lỗi: please run: gh auth login"),
        ("", 2, "gh báo lỗi: mã thoát 2"),
    ],
)
def test_gh_bao_loi_thi_noi_ly_do(kho_gia, stderr, ma_thoat, ly_do):
    kho_gia("https://github.com/o/r", ma_thoat=ma_thoat, stderr=stderr)
    assert ly_do_khi_hoi_github() == ly_do


def test_stderr_duoc_che_dia_chi_va_cat_ngan(kho_gia):
    stderr = "gh: https://bi-mat@github.com/o/r " + "x" * 500
    kho_gia("https://github.com/o/r", ma_thoat=1, stderr=stderr)
    ly_do = ly_do_khi_hoi_github()
    assert "bi-mat" not in ly_do
    assert ly_do.startswith("gh báo lỗi: gh: (địa chỉ đã ẩn) xxx")
    assert len(ly_do) == 200


def test_may_khong_co_gh_thi_noi_ly_do(
    kho_gia, tmp_path, monkeypatch, khong_cho_giua_cac_lan_hoi
):
    kho_gia("https://github.com/o/r")
    chi_co_git = tmp_path / "chi_co_git"
    chi_co_git.mkdir()
    (chi_co_git / "git").symlink_to(shutil.which("git"))
    monkeypatch.setenv("PATH", str(chi_co_git))
    assert ly_do_khi_hoi_github() == "Máy chưa có lệnh gh."
    assert khong_cho_giua_cac_lan_hoi == []


def test_gh_khong_tra_loi_thi_noi_ly_do(kho_gia, tmp_path, monkeypatch):
    kho_gia("https://github.com/o/r")
    (tmp_path / "bin" / "gh").write_text("#!/bin/sh\nexec sleep 10\n", encoding="utf-8")
    monkeypatch.setattr("macrostudy.riengtu._GIAY_CHO", 1)
    assert ly_do_khi_hoi_github() == "gh không trả lời sau 1 giây."


def test_gh_tra_ve_khong_phai_json_thi_noi_ly_do(kho_gia):
    kho_gia("https://github.com/o/r", "<html>lỗi</html>")
    assert ly_do_khi_hoi_github() == "gh trả lời không phải JSON."


def test_hoi_repo_cua_thu_muc_duoc_chi_khong_phai_thu_muc_hien_hanh(kho_gia, tmp_path, monkeypatch):
    so_goi = kho_gia("https://github.com/o/dung", '{"private": true}')
    khac = tmp_path / "khac"
    subprocess.run(["git", "init", "-q", str(khac)], check=True)
    subprocess.run(
        ["git", "-C", str(khac), "remote", "add", "origin", "https://github.com/o/khac"], check=True
    )
    monkeypatch.chdir(khac)
    lay_tu_github(tmp_path / "kho")
    # GIT_DIR trỏ sang một repo riêng tư khác không được làm repo này qua cửa.
    monkeypatch.setenv("GIT_DIR", str(khac / ".git"))
    lay_tu_github(tmp_path / "kho")
    assert so_goi.read_text().splitlines() == ["api repos/o/dung"] * 2


def test_thu_muc_khong_phai_repo_thi_dung(kho_gia, tmp_path):
    so_goi = kho_gia("https://github.com/o/r", '{"private": true}')
    for goc in (tmp_path, tmp_path / "khong-co"):
        with pytest.raises(LoiCongKhai, match="git báo lỗi"):
            bat_buoc_rieng_tu(lambda goc=goc: lay_tu_github(goc))
    assert not so_goi.exists()


@pytest.mark.parametrize(
    "day, qua", [("https://github.com/O/R.git", True), ("https://github.com/o/khac", False)]
)
def test_noi_day_len_phai_la_cung_repo(kho_gia, day, qua):
    so_goi = kho_gia("https://github.com/o/r", '{"private": true}')
    subprocess.run(["git", "remote", "set-url", "--push", "origin", day], check=True)
    if qua:
        assert lay_tu_github() == {"private": True}
    else:
        assert "repo khác" in ly_do_khi_hoi_github() and not so_goi.exists()


@pytest.mark.parametrize(
    "dia_chi, qua",
    [
        ("http://x@127.0.0.1:8080/git/o/r", True),
        ("http://local_proxy/o/r", True),
        ("ssh://git@ssh.github.com:443/o/r.git", True),
        ("https://gitlab.com/o/r", False),
        ("git@github.com.vidu.org:o/r.git", False),
    ],
)
def test_chi_nhan_github_hoac_cong_noi_bo(kho_gia, dia_chi, qua):
    kho_gia(dia_chi, '{"private": true}')
    if qua:
        assert lay_tu_github() == {"private": True}
    else:
        assert "không trỏ tới GitHub" in ly_do_khi_hoi_github()
