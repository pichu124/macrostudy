import json
import os
from dataclasses import asdict, replace
from datetime import date, timedelta
from itertools import product

import pytest

from macrostudy.chuoi import LoiKhuonMau
from macrostudy.phien import (
    DangChay,
    LanChay,
    bao_thieu,
    chu_nhat_bi_bo,
    da_chay_chu_nhat,
    da_lay,
    doc_dang_chay,
    doc_lan_chay,
    ghi_dang_chay,
    ghi_lan_chay,
    giu_giai_doan,
    ket_luan,
    lan_hoan_tat_truoc,
    nguon_bat_buoc,
    so_giai_doan,
)

CHU_NHAT = date(2026, 12, 27)
DOI_GIAI_DOAN = {"loai": "giai_doan_su_kien", "id": "vn-thue-xang"}
KHONG_DOC_DUOC = "có ở lần chạy trước, nay không đọc được"


def lan_chay(**sua):
    mac_dinh = {
        "ngay": "2026-12-27",
        "bat_buoc": ["vn_cpi_yoy", "brent"],
        "lay_duoc": ["vn_cpi_yoy", "brent"],
        "thieu": {},
        "thay_doi": [],
        "hoan_tat": True,
        "so_voi": "2026-12-20",
        "khoang_trong": [],
    }
    return LanChay(**mac_dinh | sua)


# --- Kết luận ---


def test_du_nguon_khong_thay_doi():
    assert ket_luan(lan_chay()) == "KHÔNG ĐỔI"

def test_lan_dau_thi_noi_la_chua_co_gi_de_so():
    """Chưa so với gì thì không được nói là không đổi."""
    lan_dau = lan_chay(so_voi=None)
    assert ket_luan(lan_dau) == "LẦN ĐẦU, CHƯA CÓ GÌ ĐỂ SO"
    for sua in ({"hoan_tat": False}, {"thieu": {"brent": "403"}}, {"lay_duoc": ["brent"]}):
        assert ket_luan(replace(lan_dau, **sua)) == "CHƯA ĐỦ DỮ LIỆU"

def test_thieu_nguon_khong_bao_gio_la_khong_doi():
    assert ket_luan(lan_chay(thieu={"vn_cpi_yoy": "trang lỗi"})) == "CHƯA ĐỦ DỮ LIỆU"

def test_co_thay_doi_va_thieu_nguon():
    lc = lan_chay(thieu={"brent": "403"}, thay_doi=[{"loai": "giai_doan_su_kien", "id": "vn-thue-xang"}])
    assert ket_luan(lc) == "CÓ THAY ĐỔI (thiếu 1 nguồn)"

def test_so_moi_khong_phai_la_thay_doi():
    with pytest.raises(LoiKhuonMau):
        lan_chay(thay_doi=[{"loai": "so_lieu_moi", "id": "vn_cpi_yoy"}])


def test_co_thay_doi_va_du_nguon():
    assert ket_luan(lan_chay(thay_doi=[DOI_GIAI_DOAN])) == "CÓ THAY ĐỔI"


def test_dem_moi_muc_thieu():
    thieu = {"brent": "403", "su_kien:vn-thue-xang": KHONG_DOC_DUOC, "buoc:su-kien": "chưa chạy"}
    assert ket_luan(lan_chay(thieu=thieu, thay_doi=[DOI_GIAI_DOAN])) == (
        "CÓ THAY ĐỔI (thiếu 3 nguồn)"
    )


@pytest.mark.parametrize(
    "lay_duoc, thieu, so_nguon",
    [
        (["brent"], {}, 1),
        ([], {}, 2),
        (["brent"], {"vn_cpi_yoy": "trang lỗi"}, 1),
        (["brent"], {"su_kien:vn-thue-xang": KHONG_DOC_DUOC}, 2),
    ],
)
def test_nguon_bat_buoc_khong_ai_nhac_toi_van_duoc_dem_la_thieu(lay_duoc, thieu, so_nguon):
    lc = lan_chay(lay_duoc=lay_duoc, thieu=thieu, thay_doi=[DOI_GIAI_DOAN])
    assert ket_luan(lc) == f"CÓ THAY ĐỔI (thiếu {so_nguon} nguồn)"


def test_chua_khai_nguon_nao_thi_chua_du_du_lieu():
    assert ket_luan(lan_chay(bat_buoc=[], lay_duoc=[])) == "CHƯA ĐỦ DỮ LIỆU"


def test_chua_hoan_tat_thi_khong_noi_khong_doi():
    assert ket_luan(lan_chay(hoan_tat=False)) == "CHƯA ĐỦ DỮ LIỆU"
    assert ket_luan(lan_chay(hoan_tat=False, thay_doi=[DOI_GIAI_DOAN])) == "CÓ THAY ĐỔI"


def test_nguon_bat_buoc_khong_ai_nhac_toi_thi_khong_noi_khong_doi():
    assert ket_luan(lan_chay(lay_duoc=["brent"])) == "CHƯA ĐỦ DỮ LIỆU"


def test_chi_mot_truong_hop_duoc_noi_khong_doi():
    lua_chon = {
        "bat_buoc": (["vn_cpi_yoy", "brent"], []),
        "lay_duoc": (["vn_cpi_yoy", "brent"], ["brent"], []),
        "thieu": ({}, {"brent": "403"}, {"buoc:tai": "chưa chạy"}),
        "thay_doi": ([], [DOI_GIAI_DOAN]),
        "hoan_tat": (True, False),
        "so_voi": ("2026-12-20", None),
    }
    khong_doi = []
    for gia_tri in product(*lua_chon.values()):
        lc = lan_chay(**dict(zip(lua_chon, gia_tri, strict=True)))
        if ket_luan(lc) == "KHÔNG ĐỔI":
            khong_doi.append(lc)
    assert khong_doi == [lan_chay()]


# --- Khuôn của một lần chạy ---


@pytest.mark.parametrize(
    "loai", ["xac_suat_kich_ban", "trang_thai_the", "giai_doan_su_kien", "ke_hoach"]
)
def test_bon_loai_thay_doi_duoc_nhan(loai):
    thay_doi = [{"loai": loai, "id": "x"}]
    assert lan_chay(thay_doi=thay_doi).thay_doi == thay_doi


@pytest.mark.parametrize(
    "muc",
    [
        {},
        {"loai": "giai_doan_su_kien"},
        {"loai": "giai_doan_su_kien", "id": ""},
        {"loai": "giai_doan_su_kien", "id": None},
        {"id": "vn-thue-xang"},
        {"loai": None, "id": "vn-thue-xang"},
        {"loai": ["ke_hoach"], "id": "vn-thue-xang"},
        "vn-thue-xang",
    ],
)
def test_thay_doi_sai_khuon_bi_tu_choi(muc):
    with pytest.raises(LoiKhuonMau):
        lan_chay(thay_doi=[DOI_GIAI_DOAN, muc])


@pytest.mark.parametrize(
    "ngay", ["2026-02-30", "27/12/2026", "2026-12", "20261227", "", "../2026-12-27", None, CHU_NHAT]
)
def test_ngay_khong_co_that_bi_tu_choi(ngay):
    with pytest.raises(LoiKhuonMau, match="ngay"):
        lan_chay(ngay=ngay)


@pytest.mark.parametrize(
    "truong, gia_tri",
    [
        ("hoan_tat", "false"),
        ("hoan_tat", 1),
        ("hoan_tat", None),
        ("bat_buoc", "brent"),
        ("bat_buoc", [1]),
        ("lay_duoc", None),
        ("thieu", None),
        ("thieu", ["brent"]),
        ("thieu", {"brent": None}),
        ("thieu", {1: "403"}),
        ("thay_doi", None),
        ("thay_doi", {}),
        ("so_voi", date(2026, 12, 20)),
        ("khoang_trong", None),
        ("giai_doan", None),
        ("giai_doan", {"vn-thue-xang": 3}),
        ("nhan", None),
        ("nhan", {"vn-thue-xang": None}),
        ("moc", {"vn-thue-xang": None}),
        ("trang_da_mo", None),
        ("trang_da_mo", [1]),
    ],
)
def test_truong_sai_kieu_bi_tu_choi_truoc_khi_ghi(truong, gia_tri):
    with pytest.raises(LoiKhuonMau, match=truong):
        lan_chay(**{truong: gia_tri})


# --- Ghi và đọc nhật ký ---


def test_ghi_roi_doc_lai_y_nguyen(tmp_path):
    lc = lan_chay(
        thieu={"brent": "trang lỗi"},
        thay_doi=[DOI_GIAI_DOAN | {"tu": None, "den": "de_xuat"}],
        khoang_trong=["2026-12-13"],
        giai_doan={"vn-thue-xang": "de_xuat"},
        nhan={"vn-thue-xang": "chưa có toàn văn"},
        moc={"vn-thue-xang": "hiệu lực 2027-01-01"},
        trang_da_mo=["quet:fed_fomc"],
    )
    tep = ghi_lan_chay(lc, tmp_path / "lanchay")
    assert tep == tmp_path / "lanchay" / "2026-12-27.json"
    assert doc_lan_chay(tep) == lc


def test_tep_co_moi_truong_va_ket_luan_doc_duoc_bang_mat(tmp_path):
    lc = lan_chay(thieu={"brent": "trang lỗi"})
    noi_dung = ghi_lan_chay(lc, tmp_path).read_text(encoding="utf-8")
    assert json.loads(noi_dung) == asdict(lc) | {"ket_luan": "CHƯA ĐỦ DỮ LIỆU"}
    assert "trang lỗi" in noi_dung and noi_dung.endswith("}\n")


def test_ban_chua_hoan_tat_khong_de_len_ban_hoan_tat(tmp_path):
    tep = ghi_lan_chay(lan_chay(thay_doi=[DOI_GIAI_DOAN]), tmp_path)
    truoc = tep.read_bytes()
    with pytest.raises(LoiKhuonMau, match="2026-12-27"):
        ghi_lan_chay(lan_chay(hoan_tat=False), tmp_path)
    assert tep.read_bytes() == truoc and os.listdir(tmp_path) == [tep.name]


@pytest.mark.parametrize("cu, moi", [(False, False), (False, True), (True, True)])
def test_cac_truong_hop_duoc_ghi_de(tmp_path, cu, moi):
    ghi_lan_chay(lan_chay(hoan_tat=cu), tmp_path)
    lc = lan_chay(hoan_tat=moi, thieu={"brent": "403"})
    assert doc_lan_chay(ghi_lan_chay(lc, tmp_path)) == lc


def test_ban_chua_hoan_tat_khong_de_len_ban_khong_doc_duoc(tmp_path):
    tep = tmp_path / "2026-12-27.json"
    tep.write_text('{"hoan_tat": true', encoding="utf-8")
    with pytest.raises(LoiKhuonMau, match="2026-12-27"):
        ghi_lan_chay(lan_chay(hoan_tat=False), tmp_path)
    assert tep.read_text(encoding="utf-8") == '{"hoan_tat": true'


def test_ghi_de_khong_viet_thang_vao_tep_cu(tmp_path):
    # Tên thứ hai của cùng một tệp: nếu viết thẳng vào tệp thì tên này cũng đổi theo.
    tep = ghi_lan_chay(lan_chay(hoan_tat=False), tmp_path / "lanchay")
    ban_cu = tmp_path / "ban_cu"
    os.link(tep, ban_cu)
    truoc = ban_cu.read_bytes()
    ghi_lan_chay(lan_chay(), tmp_path / "lanchay")
    assert ban_cu.read_bytes() == truoc != tep.read_bytes()
    assert os.listdir(tmp_path / "lanchay") == [tep.name]


def test_ghi_hong_thi_khong_de_lai_tep_tam(tmp_path):
    (tmp_path / "2026-12-27.json").mkdir()
    with pytest.raises(OSError):
        ghi_lan_chay(lan_chay(), tmp_path)
    assert os.listdir(tmp_path) == ["2026-12-27.json"]


def sua_tep(tep, **sua):
    """Sửa tay vài trường của tệp JSON; giá trị `...` nghĩa là bỏ trường đó."""
    noi_dung = json.loads(tep.read_text(encoding="utf-8")) | sua
    noi_dung = {ten: gia_tri for ten, gia_tri in noi_dung.items() if gia_tri is not ...}
    tep.write_text(json.dumps(noi_dung), encoding="utf-8")


TEP_HONG = [b"", b"{", b"[]", b"null", b"{}", b"\xff\xfe", b"<html>l\xe1\xbb\x97i</html>"]


@pytest.mark.parametrize("noi_dung", TEP_HONG)
def test_nhat_ky_hong_thi_bao_loi_neu_ten_tep(tmp_path, noi_dung):
    tep = tmp_path / "2026-12-27.json"
    tep.write_bytes(noi_dung)
    with pytest.raises(LoiKhuonMau, match="2026-12-27.json"):
        doc_lan_chay(tep)


@pytest.mark.parametrize(
    "sua",
    [
        {"giai_doan": ...},
        {"hoan_tat": ...},
        {"ket_luan": ...},
        {"truong_la": 1},
        {"hoan_tat": "false"},
        {"hoan_tat": 1},
        {"bat_buoc": "brent"},
        {"bat_buoc": [1]},
        {"lay_duoc": None},
        {"thieu": ["brent"]},
        {"thieu": {"brent": None}},
        {"giai_doan": {"vn-thue-xang": 3}},
        {"nhan": ...},
        {"nhan": {"vn-thue-xang": 3}},
        {"moc": ...},
        {"trang_da_mo": ...},
        {"thay_doi": {}},
        {"thay_doi": ["vn-thue-xang"]},
        {"thay_doi": [{"loai": "so_lieu_moi", "id": "brent"}]},
        {"so_voi": 20261220},
        {"khoang_trong": None},
        {"ngay": "2026-02-30"},
        {"ngay": "2026-12-20"},
    ],
)
def test_nhat_ky_sua_tay_sai_khuon_thi_bao_loi_neu_ten_tep(tmp_path, sua):
    tep = ghi_lan_chay(lan_chay(), tmp_path)
    sua_tep(tep, **sua)
    with pytest.raises(LoiKhuonMau, match="2026-12-27.json"):
        doc_lan_chay(tep)


# --- So với lần trước ---


def test_chua_co_nhat_ky_nao_thi_khong_co_lan_truoc(tmp_path):
    assert lan_hoan_tat_truoc(tmp_path / "lanchay", CHU_NHAT) is None


def test_lay_lan_hoan_tat_gan_nhat_truoc_hom_nay(tmp_path):
    for ngay, hoan_tat in [
        ("2026-12-06", True),
        ("2026-12-13", True),
        ("2026-12-20", False),
        ("2026-12-27", True),
        ("2027-01-03", True),
    ]:
        ghi_lan_chay(lan_chay(ngay=ngay, hoan_tat=hoan_tat), tmp_path)
    (tmp_path / "ghi-chu.md").write_text("không phải nhật ký", encoding="utf-8")
    assert lan_hoan_tat_truoc(tmp_path, CHU_NHAT).ngay == "2026-12-13"
    assert lan_hoan_tat_truoc(tmp_path, date(2026, 12, 28)).ngay == "2026-12-27"
    assert lan_hoan_tat_truoc(tmp_path, date(2026, 12, 6)) is None


def test_chay_lai_trong_ngay_van_thay_thay_doi(tmp_path):
    ghi_lan_chay(lan_chay(ngay="2026-12-20", giai_doan={"vn-thue-xang": "de_xuat"}), tmp_path)
    nay = {"vn-thue-xang": "da_ban_hanh"}
    for _ in range(2):
        truoc = lan_hoan_tat_truoc(tmp_path, CHU_NHAT)
        thay_doi, thieu = so_giai_doan(truoc.giai_doan, nay)
        lc = lan_chay(thay_doi=thay_doi, thieu=thieu, giai_doan=nay)
        assert ket_luan(lc) == "CÓ THAY ĐỔI"
        ghi_lan_chay(lc, tmp_path)


@pytest.mark.parametrize("ngay_hong", ["2026-12-13", "2026-12-20"])
def test_nhat_ky_cu_hong_thi_khong_lang_le_bo_qua(tmp_path, ngay_hong):
    for ngay in ("2026-12-13", "2026-12-20"):
        ghi_lan_chay(lan_chay(ngay=ngay), tmp_path)
    (tmp_path / f"{ngay_hong}.json").write_text("{", encoding="utf-8")
    with pytest.raises(LoiKhuonMau, match=ngay_hong):
        lan_hoan_tat_truoc(tmp_path, CHU_NHAT)


@pytest.mark.parametrize(
    "ten", ["2026-12-20 (1).json", "2026-12-20.JSON", "2026-02-30.json", "moi.json"]
)
def test_nhat_ky_ten_la_thi_khong_lang_le_bo_qua(tmp_path, ten):
    ghi_lan_chay(lan_chay(ngay="2026-12-20"), tmp_path).rename(tmp_path / ten)
    with pytest.raises(LoiKhuonMau, match="tên tệp"):
        lan_hoan_tat_truoc(tmp_path, CHU_NHAT)


@pytest.mark.parametrize(
    "so_voi, hom_nay, bi_bo",
    [
        (None, date(2027, 1, 10), []),
        (date(2026, 12, 27), date(2027, 1, 3), []),
        (date(2026, 12, 27), date(2027, 1, 10), ["2027-01-03"]),
        (date(2026, 12, 20), date(2027, 1, 10), ["2026-12-27", "2027-01-03"]),
        (date(2026, 12, 28), date(2027, 1, 10), ["2027-01-03"]),
        # Chạy bù trong tuần thì tính cho Chủ nhật vừa rồi.
        (date(2026, 12, 26), date(2026, 12, 28), []),
        (date(2026, 12, 20), date(2026, 12, 28), []),
        (date(2026, 12, 20), date(2027, 1, 2), []),
        (date(2026, 12, 20), date(2027, 1, 4), ["2026-12-27"]),
        (date(2026, 12, 20), date(2027, 1, 3), ["2026-12-27"]),
        (date(2026, 12, 26), date(2026, 12, 27), []),
        (date(2026, 12, 27), date(2026, 12, 27), []),
        (date(2027, 1, 10), date(2026, 12, 27), []),
    ],
)
def test_chu_nhat_bi_bo(so_voi, hom_nay, bi_bo):
    assert chu_nhat_bi_bo(so_voi, hom_nay) == bi_bo


def test_lan_chay_dau_tien_khong_co_thay_doi():
    assert so_giai_doan(None, {"vn-thue-xang": "de_xuat"}) == ([], {})


def test_so_giai_doan_voi_lan_truoc():
    truoc = {"giu": "de_xuat", "doi": "de_xuat", "mat": "co_hieu_luc"}
    nay = {"moi": "tin_don", "doi": "da_ban_hanh", "giu": "de_xuat"}
    thay_doi, thieu = so_giai_doan(truoc, nay)
    assert sorted(thay_doi, key=lambda t: t["id"]) == [
        {"loai": "giai_doan_su_kien", "id": "doi", "tu": "de_xuat", "den": "da_ban_hanh"},
        {"loai": "giai_doan_su_kien", "id": "moi", "tu": None, "den": "tin_don"},
    ]
    assert thieu == {"su_kien:mat": KHONG_DOC_DUOC}


def test_lan_truoc_khong_co_su_kien_nao_khac_lan_dau_tien():
    thay_doi, thieu = so_giai_doan({}, {"moi": "tin_don"})
    assert [t["id"] for t in thay_doi] == ["moi"] and thieu == {}


def test_su_kien_bien_mat_thi_chua_du_du_lieu():
    thay_doi, thieu = so_giai_doan({"vn-thue-xang": "de_xuat"}, {})
    assert ket_luan(lan_chay(thay_doi=thay_doi, thieu=thieu)) == "CHƯA ĐỦ DỮ LIỆU"


def chay_cac_tuan(thu_muc, *cac_tuan):
    """Mỗi tuần là (giai đoạn đọc được, danh sách đồng ý bỏ), so với nhật ký trên đĩa."""
    cac_lan = []
    for so_tuan, (nay, da_dong_y_bo) in enumerate(cac_tuan):
        hom_nay = CHU_NHAT + timedelta(weeks=so_tuan)
        lan_truoc = lan_hoan_tat_truoc(thu_muc, hom_nay)
        truoc = lan_truoc.giai_doan if lan_truoc else None
        thay_doi, thieu = so_giai_doan(truoc, nay, da_dong_y_bo)
        lc = lan_chay(
            ngay=hom_nay.isoformat(),
            thay_doi=thay_doi,
            thieu=thieu,
            giai_doan=giu_giai_doan(truoc, nay, da_dong_y_bo),
        )
        ghi_lan_chay(lc, thu_muc)
        cac_lan.append(lc)
    return cac_lan


DE_XUAT = {"vn-thue-xang": "de_xuat"}
DA_BAN_HANH = {"vn-thue-xang": "da_ban_hanh"}


def test_su_kien_mat_ba_tuan_thi_tuan_nao_cung_bao_thieu(tmp_path):
    cac_lan = chay_cac_tuan(tmp_path, (DE_XUAT, []), *[({}, [])] * 3, (DE_XUAT, []))
    assert [ket_luan(lc) for lc in cac_lan] == [
        "KHÔNG ĐỔI", *["CHƯA ĐỦ DỮ LIỆU"] * 3, "KHÔNG ĐỔI"
    ]
    for lc in cac_lan[1:4]:
        assert lc.thieu == {"su_kien:vn-thue-xang": KHONG_DOC_DUOC}
    assert [lc.thay_doi for lc in cac_lan] == [[]] * 5


def test_su_kien_mat_ba_tuan_roi_quay_lai_voi_giai_doan_khac(tmp_path):
    lc = chay_cac_tuan(tmp_path, (DE_XUAT, []), *[({}, [])] * 3, (DA_BAN_HANH, []))[-1]
    assert lc.thay_doi == [DOI_GIAI_DOAN | {"tu": "de_xuat", "den": "da_ban_hanh"}]
    assert ket_luan(lc) == "CÓ THAY ĐỔI"


def test_dong_y_bo_su_kien_thi_het_bao(tmp_path):
    bo = ["su_kien:vn-thue-xang"]
    con_lai = {"us-thue-quan": "de_xuat"}
    cac_lan = chay_cac_tuan(
        tmp_path, (DE_XUAT | con_lai, []), (con_lai, []), (con_lai, bo), (con_lai, bo)
    )
    assert [ket_luan(lc) for lc in cac_lan] == [
        "KHÔNG ĐỔI", "CHƯA ĐỦ DỮ LIỆU", "KHÔNG ĐỔI", "KHÔNG ĐỔI"
    ]
    assert cac_lan[-1].giai_doan == con_lai


def test_dong_y_bo_phai_dung_ma_cua_su_kien_do(tmp_path):
    bo = ["vn-thue-xang", "su_kien:vn-thue", "su_kien:us-thue-quan"]
    lc = chay_cac_tuan(tmp_path, (DE_XUAT, []), ({}, bo))[-1]
    assert lc.thieu == {"su_kien:vn-thue-xang": KHONG_DOC_DUOC} and lc.giai_doan == DE_XUAT


def test_su_kien_da_dong_y_bo_ma_van_doc_duoc_thi_van_so(tmp_path):
    bo = ["su_kien:vn-thue-xang"]
    lc = chay_cac_tuan(tmp_path, (DE_XUAT, bo), (DA_BAN_HANH, bo))[-1]
    assert lc.thay_doi == [DOI_GIAI_DOAN | {"tu": "de_xuat", "den": "da_ban_hanh"}]
    assert lc.giai_doan == DA_BAN_HANH


@pytest.mark.parametrize(
    "khai_bao, da_dong_y_bo, truoc, mong_doi",
    [
        (["a", "b"], [], None, ["a", "b"]),
        (["b", "a"], [], ["a", "b"], ["b", "a"]),
        (["c"], [], ["a", "c", "b"], ["c", "a", "b"]),
        (["c"], ["a"], ["a", "c", "b"], ["c", "b"]),
        (["a"], ["a"], ["a"], ["a"]),
        (["a", "a"], [], ["b", "b"], ["a", "b"]),
        ([], [], ["a"], ["a"]),
        ([], [], None, []),
    ],
)
def test_nguon_bat_buoc(khai_bao, da_dong_y_bo, truoc, mong_doi):
    lan_truoc = None if truoc is None else lan_chay(bat_buoc=truoc)
    assert nguon_bat_buoc(khai_bao, da_dong_y_bo, lan_truoc) == mong_doi


def test_nguon_bi_bo_khong_dong_y_thi_nhieu_tuan_sau_van_con():
    truoc = lan_chay(bat_buoc=["a", "b"])
    for _ in range(3):
        truoc = lan_chay(bat_buoc=nguon_bat_buoc(["a"], [], truoc), lay_duoc=["a"])
        assert ket_luan(truoc) == "CHƯA ĐỦ DỮ LIỆU"


# --- Trạng thái đang chạy ---


def test_chua_co_trang_thai_thi_bat_dau_tu_trong(tmp_path):
    trong = DangChay("2026-12-27", [], [], {}, {})
    assert doc_dang_chay(tmp_path / "tam" / "dang_chay.json", CHU_NHAT) == trong


def test_trang_thai_ghi_roi_doc_lai_trong_ngay(tmp_path):
    tep = tmp_path / "tam" / "dang_chay.json"
    dc = DangChay("2026-12-27", ["tai"], ["brent"], {"vn_cpi_yoy": "lỗi"}, {"x": "de_xuat"})
    dc.nhan["x"] = "chưa có toàn văn"
    dc.moc["x"] = "hiệu lực 2027-01-01"
    dc.trang_da_mo.append("quet:fed_fomc")
    ghi_dang_chay(dc, tep)
    assert doc_dang_chay(tep, CHU_NHAT) == dc
    assert os.listdir(tep.parent) == [tep.name]


@pytest.mark.parametrize("hom_nay", [date(2026, 12, 26), date(2026, 12, 28)])
def test_trang_thai_cua_ngay_khac_thi_bo(tmp_path, hom_nay):
    tep = tmp_path / "dang_chay.json"
    dc = DangChay("2026-12-27", ["tai", "su-kien"], ["brent"], {"a": "lỗi"}, {"x": "de_xuat"})
    ghi_dang_chay(dc, tep)
    assert doc_dang_chay(tep, hom_nay) == DangChay(hom_nay.isoformat(), [], [], {}, {})


@pytest.mark.parametrize("noi_dung", TEP_HONG)
def test_trang_thai_hong_thi_bao_loi_neu_ten_tep(tmp_path, noi_dung):
    tep = tmp_path / "dang_chay.json"
    tep.write_bytes(noi_dung)
    with pytest.raises(LoiKhuonMau, match="dang_chay.json"):
        doc_dang_chay(tep, CHU_NHAT)


def test_trang_thai_ghi_boi_ban_cu_van_doc_duoc(tmp_path):
    tep = tmp_path / "dang_chay.json"
    ghi_dang_chay(DangChay("2026-12-27", ["tai"], ["brent"]), tep)
    sua_tep(tep, da_hoi=..., bi_tu_choi=...)
    assert doc_dang_chay(tep, CHU_NHAT) == DangChay("2026-12-27", ["tai"], ["brent"])


@pytest.mark.parametrize(
    "sua", [{"buoc": "tai"}, {"lay_duoc": ...}, {"thieu": []}, {"la": 1}, {"nhan": 1}]
)
def test_trang_thai_sai_khuon_thi_bao_loi(tmp_path, sua):
    tep = tmp_path / "dang_chay.json"
    ghi_dang_chay(DangChay("2026-12-27"), tep)
    sua_tep(tep, **sua)
    with pytest.raises(LoiKhuonMau, match="dang_chay.json"):
        doc_dang_chay(tep, CHU_NHAT)


def test_mot_ma_khong_nam_o_ca_hai_ben():
    dc = DangChay("2026-12-27")
    bao_thieu(dc, "brent", "403")
    da_lay(dc, "vn_cpi_yoy")
    da_lay(dc, "brent")
    da_lay(dc, "brent")
    assert (dc.lay_duoc, dc.thieu) == (["vn_cpi_yoy", "brent"], {})
    bao_thieu(dc, "brent", "403")
    bao_thieu(dc, "brent", "số vô lý")
    assert (dc.lay_duoc, dc.thieu) == (["vn_cpi_yoy"], {"brent": "số vô lý"})


def test_hai_trang_thai_moi_khong_dung_chung_danh_sach():
    da_lay(DangChay("2026-12-27"), "brent")
    assert DangChay("2026-12-27").lay_duoc == []


# --- Lần chạy của Chủ nhật ---


@pytest.mark.parametrize(
    "lan, hom_nay, da_chay",
    [
        ("2026-12-27", date(2026, 12, 27), True),
        ("2026-12-27", date(2026, 12, 28), True),
        ("2026-12-27", date(2027, 1, 2), True),
        ("2026-12-27", date(2027, 1, 3), False),
        ("2026-12-28", date(2026, 12, 28), True),
        ("2026-12-26", date(2026, 12, 27), False),
        ("2026-12-26", date(2026, 12, 28), False),
        ("2026-12-29", date(2026, 12, 28), False),
    ],
)
def test_da_chay_chu_nhat(tmp_path, lan, hom_nay, da_chay):
    ghi_lan_chay(lan_chay(ngay=lan), tmp_path)
    assert da_chay_chu_nhat(tmp_path, hom_nay) is da_chay


def test_chua_hoan_tat_thi_chu_nhat_chua_chay(tmp_path):
    assert not da_chay_chu_nhat(tmp_path / "lanchay", CHU_NHAT)
    ghi_lan_chay(lan_chay(hoan_tat=False), tmp_path)
    assert not da_chay_chu_nhat(tmp_path, date(2026, 12, 28))
    ghi_lan_chay(lan_chay(ngay="2026-12-28"), tmp_path)
    assert da_chay_chu_nhat(tmp_path, date(2026, 12, 28))


def test_nhat_ky_chu_nhat_hong_thi_bao_loi(tmp_path):
    (tmp_path / "2026-12-27.json").write_text("{", encoding="utf-8")
    with pytest.raises(LoiKhuonMau, match="2026-12-27"):
        da_chay_chu_nhat(tmp_path, date(2026, 12, 28))
