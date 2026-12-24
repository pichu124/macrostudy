import json
import math
import unicodedata
from dataclasses import asdict, fields
from datetime import date
from itertools import permutations

import pytest

from macrostudy.chuoi import Diem, LoiKhuonMau, MoTa, ghi_them
from macrostudy.dubao import DuBao, cham, da_biet_truoc, dem_doc_lap, doc_du_bao, ghi

CONG_BO = date(2027, 1, 6)


def db(**sua):
    mac_dinh = {
        "id": "vn-cpi-2026-12",
        "ngay_ghi": "2026-12-27",
        "chuoi": "vn_cpi_yoy",
        "ky": "2026-12",
        "dieu_kien": ">",
        "nguong": 3.5,
        "xac_suat": 0.7,
        "xac_suat_nen": 0.5,
        "cach_tinh_nen": "Tỷ lệ tháng vượt ngưỡng trong 24 tháng gần nhất",
        "lan_cong_bo": "nso-2026-12",
        "the": "vn-cpi",
    }
    return DuBao(**mac_dinh | sua)


def ghi_so(thu_muc, ma, ky, *cac_dong):
    """Mỗi dòng là (giá trị, trạng thái, ngày lấy), ghi qua kho số thật."""
    mo_ta = MoTa(
        ma=ma,
        ten="Chuỗi giả để thử",
        don_vi="%",
        tan_suat="thang",
        kieu="thay_doi",
        quyen={"nso": "luu"},
        thap=-100,
        cao=100,
        buoc_bat_thuong=1,
        tre_cong_bo_ngay=8,
    )
    for gia_tri, trang_thai, ngay_lay in cac_dong:
        assert ghi_them(mo_ta, [Diem(ky, gia_tri, ngay_lay, "nso", trang_thai)], thu_muc) == 1


def ghi_hai_ban(thu_muc, ma, ky, hai_so):
    dau, sua = hai_so
    ghi_so(thu_muc, ma, ky, (dau, "nhan", "2027-01-10"), (sua, "nhan", "2027-02-07"))


def ghi_cho_xac_nhan(thu_muc, ma, ky, gia_tri):
    ghi_so(thu_muc, ma, ky, (gia_tri, "cho_xac_nhan", "2027-01-10"))


def test_ghi_sau_ngay_cong_bo_bi_tu_choi(tmp_path):
    with pytest.raises(LoiKhuonMau, match="trước khi có kết quả"):
        ghi(db(ngay_ghi="2027-01-06"), tmp_path / "d.jsonl", date(2027, 1, 6))

def test_khong_ghi_de_cung_ma(tmp_path):
    ghi(db(id="a"), tmp_path / "d.jsonl", date(2027, 1, 6))
    with pytest.raises(LoiKhuonMau, match="đã có"):
        ghi(db(id="a", xac_suat=0.9), tmp_path / "d.jsonl", date(2027, 1, 6))

def test_cham_theo_so_cong_bo_lan_dau(tmp_path):
    # công bố 3.4, sau sửa thành 3.6; ngưỡng > 3.5
    ghi_hai_ban(tmp_path, "vn_cpi_yoy", "2026-12", [3.4, 3.6])
    kq = cham([db(dieu_kien=">", nguong=3.5, xac_suat=0.7, xac_suat_nen=0.5)], tmp_path, "2027-02-07")[0]
    assert kq["dung"] is False and kq["so_dung_de_cham"] == 3.4
    assert kq["brier"] == pytest.approx(0.49) and kq["brier_nen"] == pytest.approx(0.25)

def test_so_cho_xac_nhan_chua_duoc_cham(tmp_path):
    ghi_cho_xac_nhan(tmp_path, "vn_cpi_yoy", "2026-12", 9.9)
    assert cham([db()], tmp_path, "2027-01-10") == []

def test_cung_mot_lan_cong_bo_tinh_la_mot():
    assert dem_doc_lap([db(id="a", lan_cong_bo="nso-2026-12"), db(id="b", lan_cong_bo="nso-2026-12")]) == 1


# --- Ghi ---


def test_moi_dong_la_mot_du_bao_kem_ngay_cong_bo(tmp_path):
    tep = tmp_path / "dubao" / "dubao.jsonl"
    ghi(db(id="a"), tep, CONG_BO)
    ghi(db(id="b", the=None), tep, date(2027, 2, 6))
    chu = tep.read_text(encoding="utf-8")
    assert "Tỷ lệ tháng vượt ngưỡng" in chu
    assert chu.endswith("\n") and chu.count("\n") == 2
    assert [json.loads(dong) for dong in chu.splitlines()] == [
        asdict(db(id="a")) | {"ngay_cong_bo": "2027-01-06"},
        asdict(db(id="b", the=None)) | {"ngay_cong_bo": "2027-02-06"},
    ]


@pytest.mark.parametrize("cuoi_tep", [b"\n", b""])
def test_ghi_them_giu_nguyen_dong_cu(tmp_path, cuoi_tep):
    tep = tmp_path / "d.jsonl"
    ghi(db(id="a"), tep, CONG_BO)
    cu = tep.read_bytes().rstrip(b"\n")
    tep.write_bytes(cu + cuoi_tep)
    ghi(db(id="b"), tep, CONG_BO)
    assert tep.read_bytes().startswith(cu + b"\n{")
    assert [d.id for d, _ in doc_du_bao(tep)] == ["a", "b"]


def test_trung_ma_thi_tep_khong_doi(tmp_path):
    tep = tmp_path / "d.jsonl"
    ghi(db(id="a"), tep, CONG_BO)
    ghi(db(id="b"), tep, CONG_BO)
    truoc = tep.read_bytes()
    for ma in ("a", "b"):
        with pytest.raises(LoiKhuonMau, match=f"{ma} đã có"):
            ghi(db(id=ma, ky="2027-01"), tep, date(2027, 2, 6))
    assert tep.read_bytes() == truoc


@pytest.mark.parametrize("ma", ["vn-cpi-t12 ", "VN-CPI-T12", "vn-cpi-t12\u200b"])
def test_khong_ghi_lai_du_bao_cu_duoi_ma_trong_giong_het(tmp_path, ma):
    tep = tmp_path / "d.jsonl"
    ghi(db(id="vn-cpi-t12", xac_suat=0.7), tep, CONG_BO)
    truoc = tep.read_bytes()
    with pytest.raises(LoiKhuonMau, match="id phải"):
        ghi(db(id=ma, xac_suat=0.95), tep, CONG_BO)
    assert tep.read_bytes() == truoc


def test_ghi_truoc_ngay_cong_bo_mot_ngay_la_duoc(tmp_path):
    ghi(db(ngay_ghi="2027-01-05"), tmp_path / "d.jsonl", CONG_BO)
    assert len(doc_du_bao(tmp_path / "d.jsonl")) == 1


def test_ghi_sau_ngay_cong_bo_nhieu_ngay_cung_bi_tu_choi(tmp_path):
    with pytest.raises(LoiKhuonMau, match="trước khi có kết quả"):
        ghi(db(ngay_ghi="2027-01-20"), tmp_path / "d.jsonl", CONG_BO)


@pytest.mark.parametrize(
    "sua",
    [
        {"xac_suat": 0.05},
        {"xac_suat": 0.95},
        {"xac_suat_nen": 0},
        {"xac_suat_nen": 1},
        {"dieu_kien": "<"},
        {"nguong": 0},
        {"nguong": -2.5},
        {"ky": "2026"},
        {"ky": "2026-Q4"},
        {"ky": "2026-12-31"},
    ],
)
def test_gia_tri_o_bien_van_duoc_ghi_va_doc_lai_dung(tmp_path, sua):
    tep = tmp_path / "d.jsonl"
    ghi(db(**sua), tep, CONG_BO)
    assert doc_du_bao(tep) == [(db(**sua), CONG_BO)]


SAI = [
    *(("xac_suat", x) for x in (0.049, 0.951, 0, 1, 70, -0.5, math.nan, True, "0.7", None)),
    *(("xac_suat_nen", x) for x in (-0.01, 1.01, 50, math.nan, True, "0.5", None)),
    *(("nguong", x) for x in (math.nan, math.inf, -math.inf, True, "3.5", None, 10**400)),
    *(("dieu_kien", x) for x in (">=", "=", "", "> ", None, [">"])),
    *(
        (truong, x)
        for truong in ("id", "chuoi", "ky", "cach_tinh_nen", "lan_cong_bo")
        for x in ("", "  ", None, 5)
    ),
    *(("ngay_ghi", x) for x in ("", "2026-02-30", "27/12/2026", "2026-12", "20261227", None)),
    # Kho số không nhận kỳ như thế này, nên dự báo sẽ không bao giờ được chấm.
    *(("ky", x) for x in ("2026-13", "2026-12 ", "12/2026", "2026-Q5", "2026-02-30")),
    # Không mô tả nào có mã như thế này, nên cũng sẽ không bao giờ được chấm.
    *(
        ("chuoi", x)
        for x in (
            "vn_cpi_yoy ",
            " vn_cpi_yoy",
            "vn_cpi_yoy\n",
            "VN_CPI_YOY",
            "vn-cpi-yoy",
            "vn_cpi\0yoy",
            "vn_cpi_yoy\u200b",
            "../vn_cpi_yoy",
            "lạm_phát",
        )
    ),
    *(("the", x) for x in ("", "  ", 5)),
    # Trông như một mã khác đã có, nhưng máy coi là hai mã.
    *(
        (truong, x)
        for truong in ("id", "lan_cong_bo", "the")
        for x in (
            "vn-cpi ",
            " vn-cpi",
            "vn-cpi\n",
            "VN-CPI",
            "Vn-cpi",
            "vn-cpi\u200b",
            "vn\u2011cpi",
            "vn-\u0441pi",  # chữ "с" Nga
            "lạm-phát",
            unicodedata.normalize("NFD", "lạm-phát"),
        )
    ),
]


@pytest.mark.parametrize(("truong", "gia_tri"), SAI)
def test_gia_tri_sai_bi_tu_choi_va_khong_tao_tep(tmp_path, truong, gia_tri):
    with pytest.raises(LoiKhuonMau, match=rf"\b{truong} phải"):
        ghi(db(**{truong: gia_tri}), tmp_path / "dubao" / "d.jsonl", CONG_BO)
    assert list(tmp_path.iterdir()) == []


def test_neu_ma_va_moi_loi_trong_mot_lan(tmp_path):
    with pytest.raises(LoiKhuonMau) as loi:
        ghi(db(id="a1", xac_suat=70, nguong=math.nan), tmp_path / "d.jsonl", CONG_BO)
    assert all(chu in str(loi.value) for chu in ("a1", "xac_suat phải", "nguong phải"))


def test_khong_ghi_vao_tep_dang_hong(tmp_path):
    tep = tmp_path / "d.jsonl"
    ghi(db(id="a"), tep, CONG_BO)
    tep.write_bytes(tep.read_bytes() + b'{"id": "b", "ngay_g')
    truoc = tep.read_bytes()
    with pytest.raises(LoiKhuonMau, match="dòng 2"):
        ghi(db(id="c"), tep, CONG_BO)
    assert tep.read_bytes() == truoc


# --- Đọc ---


def test_doc_tep_chua_co(tmp_path):
    assert doc_du_bao(tmp_path / "dubao" / "d.jsonl") == []


def test_doc_lai_dung_thu_tu_va_ngay_cong_bo(tmp_path):
    tep = tmp_path / "d.jsonl"
    ghi(db(id="b"), tep, date(2027, 2, 6))
    ghi(db(id="a", the=None), tep, CONG_BO)
    assert doc_du_bao(tep) == [
        (db(id="b"), date(2027, 2, 6)),
        (db(id="a", the=None), CONG_BO),
    ]


def test_ky_tu_xuong_dong_trong_chu_khong_lam_vo_dong(tmp_path):
    tep = tmp_path / "d.jsonl"
    chu = "dòng một\ndòng hai\r\nba\u2028bốn\u0085năm"
    ghi(db(id="a", cach_tinh_nen=chu), tep, CONG_BO)
    ghi(db(id="b"), tep, CONG_BO)
    assert [d.cach_tinh_nen for d, _ in doc_du_bao(tep)] == [chu, db().cach_tinh_nen]


def dong_json(bo=(), **sua):
    noi_dung = asdict(db()) | {"ngay_cong_bo": "2027-01-06"} | sua
    return json.dumps({k: v for k, v in noi_dung.items() if k not in bo}).encode()


@pytest.mark.parametrize(
    ("dong", "ly_do"),
    [
        (b"", "JSON"),
        (b"{", "JSON"),
        (dong_json() + dong_json(id="khac"), "JSON"),
        (b'{"id": "\xff"}', "JSON"),
        (b"[]", "trường"),
        (b"null", "trường"),
        (dong_json(ghi_chu="x"), "ghi_chu"),
        *((dong_json(bo=(f.name,)), f.name) for f in fields(DuBao)),
        (dong_json(bo=("ngay_cong_bo",)), "ngay_cong_bo"),
        (dong_json(ngay_cong_bo="2027-02-30"), "ngay_cong_bo"),
        (dong_json(ngay_cong_bo=None), "ngay_cong_bo"),
        # Dòng sửa tay sau khi có kết quả.
        (dong_json(ngay_ghi="2027-01-06"), "trước khi có kết quả"),
        (dong_json(xac_suat=0.99), "xac_suat"),
        (dong_json(nguong=math.nan), "nguong"),
        (dong_json()[:-1] + b', "xac_suat": 0.9}', "xac_suat viết hai lần"),
        (dong_json(id="a", xac_suat=0.9), "a đã có ở dòng 1"),
        (dong_json(id="A", xac_suat=0.9), "id phải"),
        (dong_json(lan_cong_bo="NSO-2026-12"), "lan_cong_bo phải"),
        (dong_json(the="vn-cpi "), "the phải"),
        (dong_json(chuoi="vn_cpi\0yoy"), "chuoi phải"),
    ],
)
def test_dong_hong_bao_ten_tep_so_dong_va_ly_do(tmp_path, dong, ly_do):
    tep = tmp_path / "d.jsonl"
    ghi(db(id="a"), tep, CONG_BO)
    tep.write_bytes(tep.read_bytes() + dong + b"\n" + dong_json(id="c") + b"\n")
    with pytest.raises(LoiKhuonMau, match=f"d.jsonl dòng 2: .*{ly_do}"):
        doc_du_bao(tep)


# --- Chấm ---


@pytest.mark.parametrize(
    ("dieu_kien", "so", "dung"),
    [
        (">", 3.6, True),
        (">", 3.5, False),
        (">", 3.4, False),
        ("<", 3.4, True),
        ("<", 3.5, False),
        ("<", 3.6, False),
        ("<", 0.0, True),
    ],
)
def test_bang_nguong_la_sai_o_ca_hai_chieu(tmp_path, dieu_kien, so, dung):
    ghi_so(tmp_path, "vn_cpi_yoy", "2026-12", (so, "nhan", "2027-01-10"))
    [kq] = cham([db(dieu_kien=dieu_kien, xac_suat=0.8, xac_suat_nen=0.4)], tmp_path, "2027-01-10")
    assert kq == {
        "id": "vn-cpi-2026-12",
        "dung": dung,
        "brier": pytest.approx(0.04 if dung else 0.64),
        "brier_nen": pytest.approx(0.36 if dung else 0.16),
        "so_dung_de_cham": so,
        "ngay_cham": "2027-01-10",
    }


def test_cham_bang_dong_nhan_dau_tien_du_truoc_do_co_so_cho_xac_nhan(tmp_path):
    ghi_so(
        tmp_path,
        "vn_cpi_yoy",
        "2026-12",
        (9.9, "cho_xac_nhan", "2027-01-10"),
        (3.4, "nhan", "2027-01-17"),
        (3.6, "nhan", "2027-02-07"),
    )
    [kq] = cham([db()], tmp_path, "2027-02-07")
    assert kq["so_dung_de_cham"] == 3.4


def test_chi_cham_dung_chuoi_dung_ky(tmp_path):
    ghi_so(tmp_path, "vn_cpi_yoy", "2026-11", (9.0, "nhan", "2026-12-06"))
    ghi_so(tmp_path, "vn_cpi_yoy", "2026-12", (3.6, "nhan", "2027-01-10"))
    ds = [
        db(id="ky-sau", ky="2027-01"),
        db(id="chuoi-khac", chuoi="us_cpi_yoy"),
        db(id="du-so"),
    ]
    kq = cham(ds, tmp_path, "2027-01-10")
    assert [(k["id"], k["so_dung_de_cham"]) for k in kq] == [("du-so", 3.6)]


@pytest.mark.parametrize(
    "cac_dong",
    [
        [(3.6, "nhan", "2026-12-26")],
        [(3.6, "nhan", "2026-12-27")],
        [(3.6, "cho_xac_nhan", "2026-12-26"), (3.6, "nhan", "2027-01-10")],
    ],
    ids=["hom_truoc", "cung_ngay", "cho_xac_nhan_roi_moi_nhan"],
)
def test_da_biet_so_roi_moi_ghi_thi_khong_cham(tmp_path, cac_dong):
    ghi_so(tmp_path, "vn_cpi_yoy", "2026-12", *cac_dong)
    du_bao = db(ngay_ghi="2026-12-27")
    assert da_biet_truoc(du_bao, tmp_path) is True
    assert cham([du_bao], tmp_path, "2027-01-10") == []


def test_so_lay_sau_ngay_ghi_mot_ngay_thi_cham(tmp_path):
    ghi_so(tmp_path, "vn_cpi_yoy", "2026-12", (3.6, "nhan", "2026-12-28"))
    du_bao = db(ngay_ghi="2026-12-27")
    assert da_biet_truoc(du_bao, tmp_path) is False
    assert [k["so_dung_de_cham"] for k in cham([du_bao], tmp_path, "2027-01-10")] == [3.6]


@pytest.mark.parametrize(
    ("chuoi", "ky"), [("vn_cpi_yoy", "2026-11"), ("us_cpi_yoy", "2026-12")]
)
def test_biet_so_cua_ky_khac_hay_chuoi_khac_thi_van_cham(tmp_path, chuoi, ky):
    ghi_so(tmp_path, chuoi, ky, (9.0, "nhan", "2026-12-20"))
    assert da_biet_truoc(db(), tmp_path) is False
    ghi_so(tmp_path, "vn_cpi_yoy", "2026-12", (3.6, "nhan", "2027-01-10"))
    assert da_biet_truoc(db(), tmp_path) is False
    assert [k["so_dung_de_cham"] for k in cham([db()], tmp_path, "2027-01-10")] == [3.6]


def test_du_bao_khong_cham_duoc_khong_can_du_bao_khac(tmp_path):
    ghi_so(tmp_path, "vn_cpi_yoy", "2026-12", (3.6, "nhan", "2027-01-10"))
    ghi_so(tmp_path, "us_cpi_yoy", "2026-12", (3.1, "nhan", "2026-12-20"))
    ds = [
        db(id="da-biet", chuoi="us_cpi_yoy"),
        db(id="cham-duoc"),
        db(id="chua-co-so", ky="2027-01"),
        db(id="ghi-sau-khi-co-so", ngay_ghi="2027-01-10"),
        db(id="cham-duoc-nua", nguong=4.0),
    ]
    kq = cham(ds, tmp_path, "2027-01-10")
    assert [(k["id"], k["dung"]) for k in kq] == [("cham-duoc", True), ("cham-duoc-nua", False)]


def test_tep_so_lieu_hong_thi_bao_loi_chu_khong_bo_qua(tmp_path):
    (tmp_path / "vn_cpi_yoy.csv").write_text("hỏng\n", encoding="utf-8")
    with pytest.raises(LoiKhuonMau, match="vn_cpi_yoy.csv"):
        cham([db()], tmp_path, "2027-01-10")


# --- Đếm độc lập ---


def rieng(ma, **sua):
    """Dự báo không dính với dự báo nào khác, trừ khi `sua` làm cho dính."""
    return db(**{"id": ma, "lan_cong_bo": f"lan-{ma}", "the": f"the-{ma}"} | sua)


def test_khong_co_du_bao_nao():
    assert dem_doc_lap([]) == 0


def test_khac_lan_cong_bo_va_khac_the_la_doc_lap():
    assert dem_doc_lap([rieng("a"), rieng("b"), rieng("c")]) == 3


def test_cung_the_cung_ky_tinh_la_mot():
    assert dem_doc_lap([rieng("a", the="x"), rieng("b", the="x")]) == 1


def test_cung_the_khac_ky_van_doc_lap():
    assert dem_doc_lap([rieng("a", the="x"), rieng("b", the="x", ky="2027-01")]) == 2


def test_cung_khong_co_the_thi_khong_dinh_nhau():
    assert dem_doc_lap([rieng("a", the=None), rieng("b", the=None)]) == 2


def test_gop_bac_cau_theo_moi_thu_tu():
    # a dính b vì cùng lần công bố, b dính c vì cùng thẻ, c dính d vì cùng lần công bố.
    chuoi_dinh = [
        rieng("a", lan_cong_bo="L1"),
        rieng("b", lan_cong_bo="L1", the="x"),
        rieng("c", lan_cong_bo="L2", the="x"),
        rieng("d", lan_cong_bo="L2"),
    ]
    for ds in permutations([*chuoi_dinh, rieng("e")]):
        assert dem_doc_lap(list(ds)) == 2
