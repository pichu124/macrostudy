"""Bức tranh thế giới và kịch bản: khuôn, số có nguồn, xác suất, dấu hiệu, và ket-luan."""

import copy
import json
from datetime import date

import pytest
from test_lenh import LAN_DAU
from test_lenh import kho as kho  # fixture

from macrostudy.chuoi import LoiKhuonMau
from macrostudy.kichban import (
    TEN_NOI,
    DauHieu,
    Nguon,
    cac_ban,
    doc_kich_ban,
    loi_buc_tranh,
    loi_kich_ban,
    loi_so,
    xet_dau_hieu,
)

BUC_TRANH = "\n\n".join(
    f"## {ten}\nGiá đang tăng [gia/a1]. Chưa rõ còn kéo dài không."
    for ten in ("Thế giới", "Mỹ", "Việt Nam", "Các nền kinh tế lớn khác", "Chính trị")
)
COT = "ky,gia_tri,ngay_lay,nguon,trang_thai\n"


def dau_hieu(ma, **sua):
    return {"id": ma, "neu": "Dầu vượt mốc", "ngay_kiem": "2027-01-15"} | sua


def kich_ban(ma, loai, xac_suat):
    kb = {
        "id": ma,
        "loai": loai,
        "ten": f"Tên {ma}",
        "xac_suat": xac_suat,
        "dinh_nghia": "Đo được",
        "mo_ta": "Dầu cao",
        "vi_sao_xac_suat": "Ước đoán",
        "the": ["gia-dau"],
        "dau_hieu": [dau_hieu("a"), dau_hieu("b"), dau_hieu("c")],
        "bac_bo": "Dầu rẻ",
        "neu_xay_ra": dict.fromkeys(TEN_NOI, "Khó nói"),
    }
    return kb | ({"the": [], "dau_hieu": [], "neu_xay_ra": {}} if loai == "chua_luong" else {})


def bo_kich_ban(ngay, xac_suat=(40, 25, 15, 10, 10), **sua):
    loai = ("chinh", "chinh", "chinh", "xau_hiem", "chua_luong")
    ds = [kich_ban(f"kb{i}", *x) for i, x in enumerate(zip(loai, xac_suat, strict=True))]
    return {"ngay": ngay, "han": "2027-06-30", "kich_ban": ds} | sua


@pytest.fixture
def goc(kho):
    nhom = kho.goc / "docs/research/gia"
    nhom.mkdir(parents=True)
    (nhom / "the-01.md").write_text("---\nid: gia-dau\n---\n", "utf-8")
    bc = [
        {"id": "a1", "khang_dinh": "Dầu 87,99 USD", "trich_nguyen_van": "up 1,250 and 3.5 percent",
         "trang_thai": "da_mo_nguon"},
        {"id": "a2", "khang_dinh": "Dầu 90", "trich_nguyen_van": "", "trang_thai": "chi_thay_tom_tat"},
    ]  # fmt: skip
    (nhom / "bang-chung.json").write_text(json.dumps(bc), "utf-8")
    (nhom / "ket-qua.json").write_text(json.dumps({"so": [{"id": "S1", "gia_tri": -2.345}]}))
    return kho.goc


def ghi(kho, ngay, buc_tranh=BUC_TRANH, **sua):
    (kho.goc / "buctranh").mkdir(exist_ok=True)
    (kho.goc / f"buctranh/{ngay}.md").write_text(buc_tranh, "utf-8")
    kho.ghi_yaml(f"kichban/{ngay}.yaml", bo_kich_ban(ngay, **sua))


# --- Số có nguồn ---


@pytest.mark.parametrize(
    "cau, sai",
    [
        ("Dầu ở 88 USD [gia/a1].", ""),
        ("Dầu ở 87,99 USD [gia/a1].", ""),
        ("Dầu ở 87 USD [gia/a1].", "số 87 không thấy"),
        ("Tăng 1.250 đơn vị, tức 3,5% [gia/a1].", ""),
        ("Giảm 2,3% [gia/S1].", ""),
        ("Giảm 2,4% [gia/S1].", "số 2,4 không thấy"),
        ("Dầu ở 88 USD.", "không có mã nguồn"),
        ("Dầu ở 90 USD [gia/a2].", "không có mã [gia/a2]"),
        ("Giá tăng [gia/khong-co].", "không có mã [gia/khong-co]"),
        ("Giá tăng [../gia/a1].", "không có mã"),
        ("Tháng 11, quý 3 và ngày 26–27/1/2027 có họp.", ""),
        ("Từ 2025 tới 2026 giá tăng.", ""),
        ("Trái phiếu 10 năm, tháng 11/2026, sau 11 tháng.", ""),
        ("Nay ở 3.5%.", "không viết theo cách Việt Nam"),
        ("Thuế 77% [sk:vn-thue-gia].", "số 77 không thấy"),
        ("Có luật [sk:khong-co].", "không có mã"),
        ("Có luật [sk:../bangchung/ev-001].", "không có mã"),
        ("Dầu 70,1 [brent@2026-12-24].", ""),
        ("Dầu 70,1 [brent@2026-12-23].", "không có mã"),
    ],
)
def test_so_phai_thay_duoc_o_nguon(goc, cau, sai):
    (goc / "dulieu").mkdir(exist_ok=True)
    (goc / "dulieu/brent.csv").write_text(COT + "2026-12-24,70.1,2026-12-25,finhay,nhan\n")
    loi = loi_so(cau, Nguon(goc), "chỗ thử")
    assert (sai in loi[0]) if sai else loi == []


def test_moi_cau_tu_chiu_so_cua_minh(goc):
    loi = loi_so("Dầu tăng [gia/a1]. Nay ở 88 USD.", Nguon(goc), "x")
    assert len(loi) == 1 and "không có mã nguồn" in loi[0]


def test_buc_tranh(goc):
    nguon = Nguon(goc)
    assert loi_buc_tranh(BUC_TRANH, nguon) == []
    assert "theo thứ tự" in loi_buc_tranh(BUC_TRANH.replace("## Mỹ", "## Nga"), nguon)[0]
    assert "tới 5 câu" in loi_buc_tranh(BUC_TRANH.replace(" Chưa rõ", " A. B. C. D. E"), nguon)[0]
    assert "chưa dẫn" in loi_buc_tranh(BUC_TRANH.replace(" [gia/a1]", "", 1), nguon)[0]


# --- Kịch bản ---


def xet(kho, sua=lambda bo: None, truoc=None):
    bo = bo_kich_ban("2026-12-27")
    sua(bo)
    kho.ghi_yaml("kichban/2026-12-27.yaml", bo)
    return loi_kich_ban(doc_kich_ban(kho.goc / "kichban/2026-12-27.yaml"), truoc, kho.goc)


def dat(duong, gia_tri):
    """Hàm sửa một chỗ của bộ kịch bản."""

    def sua(bo):
        for buoc in duong[:-1]:
            bo = bo[buoc]
        bo[duong[-1]] = gia_tri

    return sua


KB = ("kich_ban", 0)


@pytest.mark.parametrize(
    "duong, gia_tri, loi",
    [
        (("han",), "2026-12-27", "han phải là ngày sau"),
        ((*KB, "loai"), "xau_hiem", "ba kịch bản chinh"),
        ((*KB, "id"), "kb1", "bị trùng"),
        ((*KB, "xac_suat"), 45, "cộng lại là 105"),
        ((*KB, "xac_suat"), 41, "bội của 5"),
        ((*KB, "xac_suat"), 40.0, "số nguyên"),
        ((*KB, "xac_suat"), True, "số nguyên"),
        ((*KB, "bac_bo"), " ", "bac_bo đang trống"),
        ((*KB, "mo_ta"), "Dầu trên 100 USD", "số 100 không có mã"),
        ((*KB, "the"), ["la"], "mã thẻ có trong docs/research"),
        ((*KB, "the"), [], "mã thẻ có trong docs/research"),
        ((*KB, "dau_hieu"), [dau_hieu("a")], "3 tới 5 dấu hiệu"),
        ((*KB, "dau_hieu", 0, "id"), "b", "dấu hiệu bị trùng"),
        ((*KB, "dau_hieu", 0, "ngay_kiem"), "2026-12-26", "ngay_kiem phải là ngày từ"),
        ((*KB, "dau_hieu", 0, "ngay_kiem"), "2027-07-01", "ngay_kiem phải là ngày từ"),
        ((*KB, "dau_hieu", 0, "chuoi"), "brent", "có chuoi thì phải có"),
        ((*KB, "neu_xay_ra", "vang"), "", "neu_xay_ra phải có đủ"),
        ((*KB, "neu_xay_ra", "vang"), "Tăng 5%", "số 5 không có mã"),
    ],
)
def test_kich_ban_sai(kho, goc, duong, gia_tri, loi):
    assert any(loi in muc for muc in xet(kho, dat(duong, gia_tri)))


def test_moc_kich_ban_tu_dat_thi_khong_can_nguon(kho, goc):
    def sua(bo):
        bo["kich_ban"][0] |= {"dinh_nghia": "Dầu trên 100 USD", "mo_ta": "Dầu quá 100 USD"}

    assert xet(kho, sua) == []


def test_kich_ban_dung_va_chua_luong_phai_du_10(kho, goc):
    assert xet(kho) == []

    def it(bo):
        bo["kich_ban"][4]["xac_suat"], bo["kich_ban"][3]["xac_suat"] = 5, 15

    assert xet(kho, it) == ["kịch bản kb4: phải ít nhất 10"]


@pytest.mark.parametrize(
    "sua", [dat(("la",), 1), dat((*KB, "la"), 1), dat(("ngay",), "2026-12-20")]
)
def test_sai_khuon(kho, goc, sua):
    with pytest.raises(LoiKhuonMau):
        xet(kho, sua)


def test_ky_cua_dau_hieu_khong_sau_ngay_kiem(kho, goc):
    may = {"chuoi": "brent", "dieu_kien": ">", "nguong": 100}
    dung = dat((*KB, "dau_hieu", 0), dau_hieu("a", ky="2027-01-15", **may))
    muon = dat((*KB, "dau_hieu", 0), dau_hieu("a", ky="2027-01-16", **may))
    assert xet(kho, dung) == [] and "nằm sau ngay_kiem" in xet(kho, muon)[0]


def test_doi_xac_suat(kho, goc):
    kho.ghi_yaml("kichban/2026-12-20.yaml", bo_kich_ban("2026-12-20"))
    truoc = doc_kich_ban(kho.goc / "kichban/2026-12-20.yaml")

    def doi(muc, **them):
        def sua(bo):
            bo["kich_ban"][0]["xac_suat"] -= muc
            bo["kich_ban"][1]["xac_suat"] += muc
            bo |= them

        return xet(kho, sua, truoc)

    assert ["phải ghi ly_do_doi" in x for x in doi(10)] == [True]
    assert doi(10, ly_do_doi="Dầu giảm") == []
    assert len(doi(15, ly_do_doi="Dầu giảm")) == 2
    assert doi(15, ly_do_doi="Dầu giảm", da_xay_ra=["kb0/a"]) == []
    assert "dấu hiệu của bản trước" in doi(15, ly_do_doi="Dầu giảm", da_xay_ra=["kb0/z"])[0]


@pytest.mark.parametrize(
    "ngay, sua, ket",
    [
        ("2027-01-14", {}, "chua_toi"),
        ("2027-01-15", {"chuoi": ""}, "tu_xem"),
        ("2027-01-15", {"ky": "2027-01-14"}, "chua_co_so"),
        ("2027-01-15", {}, "co"),
        ("2027-01-15", {"nguong": 101.5}, "khong"),
        ("2027-01-15", {"dieu_kien": "<"}, "khong"),
        ("2027-01-15", {"ky": "2027-01-13"}, "chua_co_so"),
    ],
)
def test_xet_dau_hieu(tmp_path, ngay, sua, ket):
    hang = [
        "2027-01-13,300,2027-01-15,finhay,cho_xac_nhan",
        "2027-01-15,101,2027-01-15,finhay,nhan",
        "2027-01-15,102,2027-01-16,finhay,nhan",
    ]
    (tmp_path / "brent.csv").write_text(COT + "\n".join(hang) + "\n")
    goc = {"chuoi": "brent", "ky": "2027-01-15", "dieu_kien": ">", "nguong": 100}
    dh = DauHieu(**dau_hieu("a", **goc) | sua)
    assert xet_dau_hieu(dh, tmp_path, date.fromisoformat(ngay)) == ket


def test_cac_ban_bo_qua_ban_cua_ngay_sau(tmp_path):
    for ten in ("2026-12-20.yaml", "2027-01-03.yaml", "ghi-chu.txt"):
        (tmp_path / ten).touch()
    assert [t.stem for t in cac_ban(tmp_path, ".yaml", date(2026, 12, 27))] == ["2026-12-20"]
    (tmp_path / "moi.yaml").touch()
    with pytest.raises(LoiKhuonMau):
        cac_ban(tmp_path, ".yaml", date(2026, 12, 27))


# --- Lệnh ---


def viet_tep(kho, ten, chu):
    tep = kho.goc / ten
    tep.parent.mkdir(exist_ok=True)
    tep.write_text(chu, "utf-8")


def test_lenh_kich_ban(kho, goc):
    kq = kho.lenh("kich-ban")
    assert kq.ma_thoat == 1 and len(kq.dong("LỖI, ")) == 2
    ghi(kho, "2026-12-27")
    kq = kho.lenh("kich-ban")
    assert kq.ma_thoat == 0 and "40% Tên kb0" in kq.chu
    kho.ngay("2027-01-15")
    assert len(kho.lenh("kich-ban").dong("Dấu hiệu ")) == 12
    kho.ngay("2027-06-30")
    assert kho.lenh("kich-ban").dong("Kịch bản đã hết hạn")


def test_ket_luan_ke_xac_suat_doi_dung_mot_lan(kho, goc):
    ghi(kho, "2026-12-20")
    assert kho.da_chay("2026-12-20").ket_luan == LAN_DAU
    ghi(kho, "2026-12-27", xac_suat=(30, 35, 15, 10, 10), ly_do_doi="Dầu giảm")
    kq = kho.da_chay("2026-12-27")
    assert kq.ket_luan == "CÓ THAY ĐỔI" and kq.lan_chay.thieu == {}
    assert kq.lan_chay.thay_doi[0] == {
        "loai": "xac_suat_kich_ban", "id": "kb0", "tu": 40, "den": 30
    }  # fmt: skip
    assert kq.dong("Thay đổi, kịch bản kb0 (Tên kb0): từ 40% sang 30%")
    assert kho.da_chay("2027-01-03").ket_luan == "KHÔNG ĐỔI"


def test_kich_ban_dau_tien_khong_phai_la_thay_doi(kho, goc):
    kho.da_chay("2026-12-20")
    ghi(kho, "2026-12-27")
    assert kho.da_chay("2026-12-27").ket_luan == "KHÔNG ĐỔI"


def test_kich_ban_hong_thi_khong_noi_la_khong_doi(kho, goc):
    ghi(kho, "2026-12-20")
    kho.da_chay("2026-12-20")
    ghi(kho, "2026-12-27", xac_suat=(20, 45, 15, 10, 10), ly_do_doi="Đổi quá tay")
    kq = kho.da_chay("2026-12-27")
    assert kq.ket_luan == "CHƯA ĐỦ DỮ LIỆU" and "quá 10 điểm" in kq.lan_chay.thieu["kich_ban"]


def test_kich_ban_da_commit_thi_khong_duoc_sua(kho, goc):
    ghi(kho, "2026-12-20")
    kho.commit()
    sua = copy.deepcopy(bo_kich_ban("2026-12-20", xac_suat=(35, 30, 15, 10, 10)))
    kho.ghi_yaml("kichban/2026-12-20.yaml", sua)
    assert "chỉ được thêm, không được sửa" in kho.lenh("an-toan").chu


@pytest.mark.parametrize("da_xay_ra, loi", [([], "quá 10 điểm"), (["kb0/a"], "")])
def test_hai_bo_giua_hai_lan_chay_thi_hai_lenh_noi_nhu_nhau(kho, goc, da_xay_ra, loi):
    ghi(kho, "2026-12-20")
    kho.da_chay("2026-12-20")
    ghi(kho, "2026-12-23", xac_suat=(30, 35, 15, 10, 10), ly_do_doi="Dầu giảm")
    assert kho.ngay("2026-12-23") is None and kho.lenh("kich-ban").ma_thoat == 0
    ghi(kho, "2026-12-26", xac_suat=(20, 45, 15, 10, 10), ly_do_doi="Dầu giảm nữa",
        da_xay_ra=da_xay_ra)  # fmt: skip
    kho.ngay("2026-12-27")
    kq = kho.lenh("kich-ban")
    lan = kho.da_chay("2026-12-27")
    assert (kq.ma_thoat == 1) == bool(loi) and loi in kq.chu
    if loi:
        assert loi in lan.lan_chay.thieu["kich_ban"]
    else:
        assert lan.ket_luan == "CÓ THAY ĐỔI" and lan.lan_chay.thay_doi[0]["den"] == 20


def test_dau_hieu_cua_bo_giua_hai_lan_chay_van_tinh(kho, goc):
    ghi(kho, "2026-12-20")
    kho.da_chay("2026-12-20")
    ghi(kho, "2026-12-23", xac_suat=(20, 45, 15, 10, 10), ly_do_doi="Dầu giảm", da_xay_ra=["kb0/a"])
    ghi(kho, "2026-12-26", xac_suat=(20, 45, 15, 10, 10))
    lan = kho.da_chay("2026-12-27")
    assert lan.ket_luan == "CÓ THAY ĐỔI" and lan.lan_chay.xac_suat["kb0"] == 20


def test_bo_mang_ngay_cu_them_sau_lan_chay_van_la_thay_doi(kho, goc):
    ghi(kho, "2026-12-18")
    lan = kho.da_chay("2026-12-20")
    assert lan.lan_chay.xac_suat == {"kb0": 40, "kb1": 25, "kb2": 15, "kb3": 10, "kb4": 10}
    ghi(kho, "2026-12-20", xac_suat=(30, 35, 15, 10, 10), ly_do_doi="Dầu giảm")
    kq = kho.da_chay("2026-12-27")
    assert kq.ket_luan == "CÓ THAY ĐỔI" and kq.lan_chay.thay_doi[0]["tu"] == 40
    assert kho.da_chay("2027-01-03").ket_luan == "KHÔNG ĐỔI"


def test_an_toan_bao_som_dong_hong_chua_commit(kho, goc):
    viet_tep(kho, "dubao/dubao.jsonl", "")
    ghi(kho, "2026-12-20")
    kho.commit()
    assert kho.lenh("an-toan").ma_thoat == 0
    viet_tep(kho, "dubao/dubao.jsonl", "{hỏng\n")
    viet_tep(kho, "dulieu/brent.csv", "ky,sai\n")
    kq = kho.lenh("an-toan")
    assert kq.ma_thoat == 1 and "dubao.jsonl dòng 1" in kq.chu and "brent.csv" in kq.chu
    assert "git checkout HEAD -- dubao/dubao.jsonl" in kq.chu
