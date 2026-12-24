import math
from dataclasses import replace
from datetime import date

import pytest
import yaml

from macrostudy.chuoi import (
    Diem,
    LoiKhuonMau,
    LoiQuyen,
    MoTa,
    doc,
    doc_mo_ta,
    doc_yaml,
    ghi_them,
    moi_nhat,
    them_cuoi,
)

TIEU_DE = "ky,gia_tri,ngay_lay,nguon,trang_thai\n"

CPI = MoTa(
    ma="vn_cpi_yoy",
    ten="CPI Việt Nam so với cùng kỳ",
    don_vi="%",
    tan_suat="thang",
    kieu="thay_doi",
    quyen={"nso": "luu", "finhay": "chua_ro"},
    thap=-5.0,
    cao=30.0,
    buoc_bat_thuong=1.0,
    tre_cong_bo_ngay=7,
)
BRENT_CHUA_RO = replace(CPI, ma="brent", ten="Dầu Brent", quyen={"finhay": "chua_ro"})
CHI_XEM = replace(CPI, ma="chi_xem", ten="Chỉ được xem", quyen={"x": "chi_xem"})


def test_so_sua_lai_la_dong_moi(tmp_path):
    ghi_them(CPI, [Diem("2026-11", 3.14, "2026-12-06", "nso", "nhan")], tmp_path)
    ghi_them(CPI, [Diem("2026-11", 3.15, "2027-01-06", "nso", "nhan")], tmp_path)
    assert [d.gia_tri for d in doc("vn_cpi_yoy", tmp_path)] == [3.14, 3.15]
    assert moi_nhat(CPI, tmp_path).gia_tri == 3.15

def test_chay_lai_khong_tao_dong_trung(tmp_path):
    d = [Diem("2026-11", 3.14, "2026-12-06", "nso", "nhan")]
    assert ghi_them(CPI, d, tmp_path) == 1
    assert ghi_them(CPI, [replace(d[0], ngay_lay="2026-12-07")], tmp_path) == 0

def test_chua_ro_chi_ghi_mot_ky_moi_lan(tmp_path):
    # Finhay, SSI: không được chép lịch sử vào kho
    hai_ky = [Diem("2026-10", 78.0, "2026-12-24", "finhay", "nhan"),
              Diem("2026-11", 77.0, "2026-12-24", "finhay", "nhan")]
    with pytest.raises(LoiQuyen):
        ghi_them(BRENT_CHUA_RO, hai_ky, tmp_path)
    assert doc("brent", tmp_path) == []

def test_chi_xem_khong_ghi_gia_tri(tmp_path):
    with pytest.raises(LoiQuyen):
        ghi_them(CHI_XEM, [Diem("2026-11", 1.0, "2026-12-24", "x", "nhan")], tmp_path)

def test_mo_ta_thieu_quyen_bi_tu_choi(tmp_path):
    (tmp_path / "a.yaml").write_text("ma: a\nten: A\n")
    with pytest.raises(LoiKhuonMau, match="quyen"):
        doc_mo_ta(tmp_path)


# --- Đọc mô tả ---

MO_TA_DUNG = {
    "ma": "usd_vnd",
    "ten": "Tỷ giá USD",
    "don_vi": "đồng",
    "tan_suat": "ngay",
    "kieu": "muc",
    # Cố ý không theo thứ tự chữ cái: thứ tự này là thứ tự ưu tiên.
    "quyen": {"ssi": "chua_ro", "nso": "luu", "finhay": "chua_ro"},
    "thap": 15000,
    "cao": 40000,
    "buoc_bat_thuong": 500,
    "tre_cong_bo_ngay": 0,
}
KET_NOI_DUNG = {
    "cong_cu": "lay_ty_gia",
    "tham_so": {},
    "truong_ky": "trading_date",
    "truong": "sell",
    "loc": {"currency_name": "USD"},
    "dang_ngay": "%d/%m/%Y",
}


def ghi_mo_ta(thu_muc, ten_tep="a.yaml", bo=(), **sua):
    noi_dung = {k: v for k, v in (MO_TA_DUNG | sua).items() if k not in bo}
    (thu_muc / ten_tep).write_text(
        yaml.safe_dump(noi_dung, allow_unicode=True, sort_keys=False), encoding="utf-8"
    )


def loi_mo_ta(thu_muc):
    with pytest.raises(LoiKhuonMau) as loi:
        doc_mo_ta(thu_muc)
    return str(loi.value)


def test_doc_mo_ta_du_truong(tmp_path):
    ghi_mo_ta(tmp_path)
    ghi_mo_ta(tmp_path, "b.yaml", ma="ty_gia_2", lay_qua={"ssi": KET_NOI_DUNG})
    (tmp_path / "ghi_chu.md").write_text("không phải mô tả")
    assert doc_mo_ta(tmp_path) == {
        "usd_vnd": MoTa(**MO_TA_DUNG, lay_qua={}),
        "ty_gia_2": MoTa(**MO_TA_DUNG | {"ma": "ty_gia_2"}, lay_qua={"ssi": KET_NOI_DUNG}),
    }


def test_giu_thu_tu_uu_tien_cua_quyen(tmp_path):
    ghi_mo_ta(tmp_path)
    assert list(doc_mo_ta(tmp_path)["usd_vnd"].quyen) == ["ssi", "nso", "finhay"]


def test_ket_noi_khong_bat_buoc_dang_ngay_va_he_so(tmp_path):
    toi_thieu = {
        "ssi": {
            "cong_cu": "x",
            "tham_so": {},
            "truong_ky": "d",
            "truong": "a.v",
            "loc": {"currency_name": "USD"},
        }
    }
    ghi_mo_ta(tmp_path, lay_qua=toi_thieu)
    assert doc_mo_ta(tmp_path)["usd_vnd"].lay_qua == toi_thieu


@pytest.mark.parametrize("he_so", [100, 0.001, 1])
def test_ket_noi_co_the_khai_he_so(tmp_path, he_so):
    ghi_mo_ta(tmp_path, lay_qua={"ssi": KET_NOI_DUNG | {"he_so": he_so}})
    assert doc_mo_ta(tmp_path)["usd_vnd"].lay_qua["ssi"]["he_so"] == he_so


THAM_SO_CO_NGAY = {
    "start_date": "{hom_nay-1}",
    "cac_khoang": [{"tu": "{hom_nay-366}", "den": "{hom_nay}"}, "{hom_nay-30}/{hom_nay-9}"],
    "symbol": "BZ",
}


def test_tham_so_duoc_viet_ngay_tinh_tu_hom_nay(tmp_path):
    ghi_mo_ta(tmp_path, lay_qua={"ssi": KET_NOI_DUNG | {"tham_so": THAM_SO_CO_NGAY}})
    assert doc_mo_ta(tmp_path)["usd_vnd"].lay_qua["ssi"]["tham_so"] == THAM_SO_CO_NGAY


@pytest.mark.parametrize(
    "chu",
    ["{hom_nay-0}", "{hom_nay-367}", "{hom_nay-1000}", "{hom_nay-07}", "{hom_nay-}", "{hom_nay+7}",
     "{hom_nay - 7}", "{ hom_nay }", "{hom_nay-1.5}", "{hom_nay-٣}", "{Hom_nay}", "{homnay}",
     "{hom_qua}", "{{hom_nay}}", "{hom_nay", "hom_nay}", "{}", "{", "}", "hom_nay",
     "{hom_nay} {ngay}", "{hom{hom_nay}_nay}"],
)  # fmt: skip
def test_ngay_trong_tham_so_viet_kieu_khac_thi_bi_tu_choi(tmp_path, chu):
    for tham_so in ({"tu": chu}, {"a": [{"b": ["x", chu]}]}, {chu: 1}):
        ghi_mo_ta(tmp_path, lay_qua={"ssi": KET_NOI_DUNG | {"tham_so": tham_so}})
        loi = loi_mo_ta(tmp_path)
        assert loi.startswith("a.yaml: ") and "tham_so" in loi and "{hom_nay-N}" in loi


def test_ngay_trong_tham_so_quen_ngoac_kep_thi_bi_tu_choi(tmp_path):
    """Không có ngoặc kép thì YAML hiểu {hom_nay-7} là một nhóm trường."""
    ghi_mo_ta(tmp_path, lay_qua={"ssi": KET_NOI_DUNG | {"tham_so": {"tu": "NGAY"}}})
    tep = tmp_path / "a.yaml"
    tep.write_text(tep.read_text("utf-8").replace("NGAY", "{hom_nay-7}"), "utf-8")
    assert "ngoặc kép" in loi_mo_ta(tmp_path)


def test_neu_ten_tep_va_moi_truong_thieu(tmp_path):
    ghi_mo_ta(tmp_path, "ty_gia.yaml", bo=("don_vi", "quyen", "thap", "tre_cong_bo_ngay"))
    loi = loi_mo_ta(tmp_path)
    assert "ty_gia.yaml" in loi
    assert "thiếu trường: don_vi, quyen, thap, tre_cong_bo_ngay" in loi


def test_khong_doi_lay_qua(tmp_path):
    (tmp_path / "a.yaml").write_text("ma: a\n")
    assert "lay_qua" not in loi_mo_ta(tmp_path)


def test_truong_la_bi_tu_choi(tmp_path):
    ghi_mo_ta(tmp_path, bat_buoc=True, ghi_chu="x")
    loi = loi_mo_ta(tmp_path)
    assert "a.yaml" in loi
    assert "trường lạ: bat_buoc, ghi_chu" in loi


def test_trung_ma_giua_hai_tep(tmp_path):
    ghi_mo_ta(tmp_path, "a.yaml")
    ghi_mo_ta(tmp_path, "b.yaml")
    loi = loi_mo_ta(tmp_path)
    assert "usd_vnd" in loi and "a.yaml" in loi and "b.yaml" in loi


@pytest.mark.parametrize(
    "truong, gia_tri",
    [
        ("ma", "USD"),
        ("ma", "usd-vnd"),
        ("ma", "../usd"),
        ("ma", "usd\n"),
        ("ma", ""),
        ("ma", 123),
        ("ten", ""),
        ("ten", 2026),
        ("don_vi", None),
        ("tan_suat", "tuan"),
        ("tan_suat", ["ngay"]),
        ("kieu", "ty_le"),
        ("quyen", {}),
        ("quyen", None),
        ("quyen", "luu"),
        ("quyen", {"nso": "cho_phep"}),
        ("quyen", {"nso": ["luu"]}),
        ("quyen", {False: "luu"}),
        ("thap", 40000),
        ("thap", 50000),
        ("thap", "15000"),
        ("thap", math.nan),
        ("cao", math.inf),
        ("cao", True),
        ("buoc_bat_thuong", 0),
        ("buoc_bat_thuong", -1),
        ("buoc_bat_thuong", math.nan),
        ("tre_cong_bo_ngay", -1),
        ("tre_cong_bo_ngay", 1.5),
        ("tre_cong_bo_ngay", True),
    ],
)
def test_gia_tri_sai_bi_tu_choi(tmp_path, truong, gia_tri):
    ghi_mo_ta(tmp_path, **{truong: gia_tri})
    loi = loi_mo_ta(tmp_path)
    assert loi.startswith("a.yaml: ")
    assert truong in loi


@pytest.mark.parametrize(
    "lay_qua, noi_ve",
    [
        (None, "lay_qua"),
        (["ssi"], "lay_qua"),
        ({"dnse": KET_NOI_DUNG}, "dnse"),
        ({"ssi": "lay_ty_gia"}, "ssi"),
        *(
            ({"ssi": {k: v for k, v in KET_NOI_DUNG.items() if k != thieu}}, f"thiếu {thieu}")
            for thieu in ("cong_cu", "tham_so", "truong_ky", "truong", "loc")
        ),
        ({"ssi": KET_NOI_DUNG | {"cong_cu": ""}}, "cong_cu"),
        ({"ssi": KET_NOI_DUNG | {"tham_so": None}}, "tham_so"),
        ({"ssi": KET_NOI_DUNG | {"truong": 1}}, "truong"),
        ({"ssi": KET_NOI_DUNG | {"truong": ["interests", "value"]}}, "truong"),
        ({"ssi": KET_NOI_DUNG | {"truong": "interests."}}, "truong"),
        ({"ssi": KET_NOI_DUNG | {"truong": "interests..value"}}, "truong"),
        ({"ssi": KET_NOI_DUNG | {"truong_ky": None}}, "truong_ky"),
        ({"ssi": KET_NOI_DUNG | {"loc": "USD"}}, "loc"),
        ({"ssi": KET_NOI_DUNG | {"loc": {}}}, "loc phải có ít nhất một mục"),
        ({"ssi": KET_NOI_DUNG | {"loc": {"ky_han": date(2026, 12, 1)}}}, "loc"),
        ({"ssi": KET_NOI_DUNG | {"loc": {"ky_han": None}}}, "loc"),
        ({"ssi": KET_NOI_DUNG | {"loc": {"ky_han": ["12"]}}}, "loc"),
        ({"ssi": KET_NOI_DUNG | {"loc": {12: "12"}}}, "loc"),
        ({"ssi": KET_NOI_DUNG | {"dang_ngay": None}}, "dang_ngay"),
        ({"ssi": KET_NOI_DUNG | {"dangngay": "%d"}}, "dangngay"),
        *(
            ({"ssi": KET_NOI_DUNG | {"he_so": he_so}}, "he_so phải là một con số lớn hơn 0")
            for he_so in (0, -100, "100", None, True, math.inf, math.nan, [100])
        ),
    ],
)
def test_lay_qua_sai_bi_tu_choi(tmp_path, lay_qua, noi_ve):
    ghi_mo_ta(tmp_path, lay_qua=lay_qua)
    loi = loi_mo_ta(tmp_path)
    assert loi.startswith("a.yaml: ")
    assert noi_ve in loi


@pytest.mark.parametrize(
    "noi_dung",
    [
        b"",
        b"- a\n- b\n",
        b"chi co chu\n",
        b"ma: [a\n",
        b"ma: a\n---\nma: b\n",
        b"ten: 2026-02-30\n",
        b"ten: \xff\xfe\n",
    ],
)
def test_tep_khong_phai_mapping_yaml(tmp_path, noi_dung):
    (tmp_path / "hong.yaml").write_bytes(noi_dung)
    assert loi_mo_ta(tmp_path).startswith("hong.yaml: ")


@pytest.mark.parametrize(
    "cu, moi, khoa, dong",
    [
        ("cao: 40000\n", "cao: 40000\ncao: 90000\n", "cao", 12),
        ("  nso: luu\n", "  nso: chua_ro\n  nso: luu\n", "nso", 9),
        ("  nso: luu\n", "  nso: luu\n  'nso': luu\n", "nso", 9),
        ("        name: USD\n", "        name: USD\n        name: EUR\n", "name", 20),
    ],
    ids=["cap_ngoai_cung", "trong_quyen", "khac_cach_viet", "cap_sau_nhat"],
)
def test_khoa_viet_hai_lan(tmp_path, cu, moi, khoa, dong):
    ket_noi = {
        "cong_cu": "x",
        "tham_so": {"loc": {"name": "USD"}},
        "truong_ky": "d",
        "truong": "v",
        "loc": {"ma": "USD"},
    }
    ghi_mo_ta(tmp_path, lay_qua={"ssi": ket_noi})
    tep = tmp_path / "a.yaml"
    dung = tep.read_text(encoding="utf-8")
    assert dung.count(cu) == 1
    doc_mo_ta(tmp_path)
    tep.write_text(dung.replace(cu, moi), encoding="utf-8")
    loi = loi_mo_ta(tmp_path)
    assert loi.startswith("a.yaml: ")
    assert f"{khoa} viết hai lần" in loi and f"dòng {dong}" in loi
    with pytest.raises(LoiKhuonMau, match="viết hai lần"):
        doc_yaml(tep)


def test_doc_yaml_cho_cung_ten_khoa_o_hai_noi(tmp_path):
    tep = tmp_path / "app.yaml"
    tep.write_text("a: &chung {ten: 1, muc: 2}\nb: {<<: *chung, ten: 3}\nc: [{ten: 4}, {ten: 5}]\n")
    assert doc_yaml(tep) == {
        "a": {"ten": 1, "muc": 2},
        "b": {"ten": 3, "muc": 2},
        "c": [{"ten": 4}, {"ten": 5}],
    }


@pytest.mark.parametrize("ten_tep", ["b.yml", "b.YML", "b.YAML", "b.Yaml"])
def test_duoi_tep_mo_ta_sai_thi_bao(tmp_path, ten_tep):
    ghi_mo_ta(tmp_path)
    ghi_mo_ta(tmp_path, ten_tep, ma="chuoi_khac")
    assert loi_mo_ta(tmp_path).startswith(f"{ten_tep}: ")


def test_khong_co_thu_muc_mo_ta_thi_bao(tmp_path):
    assert "khong_co" in loi_mo_ta(tmp_path / "khong_co")


# --- Kiểm từng điểm trước khi ghi ---

DUNG = Diem("2026-11", 3.14, "2026-12-06", "nso", "nhan")


@pytest.mark.parametrize(
    "tan_suat, ky",
    [
        ("ngay", "2026-12-23"),
        ("ngay", "2028-02-29"),
        ("thang", "2026-12"),
        ("quy", "2026-Q4"),
        ("nam", "2025"),
    ],
)
def test_ky_dung_dang_thi_ghi_duoc(tmp_path, tan_suat, ky):
    d = replace(DUNG, ky=ky, ngay_lay="2028-02-29")
    assert ghi_them(replace(CPI, tan_suat=tan_suat), [d], tmp_path) == 1
    assert doc(CPI.ma, tmp_path) == [d]


@pytest.mark.parametrize(
    "tan_suat, ky, ngay_dau, hom_truoc",
    [
        ("ngay", "2026-12-24", "2026-12-24", "2026-12-23"),
        ("thang", "2026-12", "2026-12-01", "2026-11-30"),
        ("quy", "2026-Q1", "2026-01-01", "2025-12-31"),
        ("quy", "2026-Q2", "2026-04-01", "2026-03-31"),
        ("quy", "2026-Q3", "2026-07-01", "2026-06-30"),
        ("quy", "2026-Q4", "2026-10-01", "2026-09-30"),
        ("nam", "2026", "2026-01-01", "2025-12-31"),
    ],
)
def test_ky_bat_dau_sau_ngay_lay_bi_tu_choi(tmp_path, tan_suat, ky, ngay_dau, hom_truoc):
    mo_ta = replace(CPI, tan_suat=tan_suat)
    with pytest.raises(LoiKhuonMau, match="sau ngay_lay"):
        ghi_them(mo_ta, [replace(DUNG, ky=ky, ngay_lay=hom_truoc)], tmp_path)
    assert doc(CPI.ma, tmp_path) == []
    # Kỳ đang diễn ra thì vẫn ghi được, kể cả ngay ngày đầu kỳ.
    assert ghi_them(mo_ta, [replace(DUNG, ky=ky, ngay_lay=ngay_dau)], tmp_path) == 1


def test_dao_ngay_voi_thang_khong_che_so_that(tmp_path):
    lai_suat = replace(CPI, tan_suat="ngay")
    that = replace(DUNG, ky="2027-01-05", ngay_lay="2027-01-06")
    ghi_them(lai_suat, [that], tmp_path)
    with pytest.raises(LoiKhuonMau, match="2027-05-01"):
        ghi_them(lai_suat, [replace(that, ky="2027-05-01")], tmp_path)
    assert moi_nhat(CPI, tmp_path) == that


@pytest.mark.parametrize(
    "tan_suat, ky",
    [
        ("ngay", "2026-02-30"),
        ("ngay", "2026-12"),
        ("ngay", "20261223"),
        ("ngay", "2026-12-23T00:00"),
        ("thang", "2026-13"),
        ("thang", "2026-00"),
        ("thang", "2026-1"),
        ("thang", "2026-11-30"),
        ("thang", "2026-11\n"),
        ("thang", "٢٠٢٦-11"),
        ("quy", "2026-Q5"),
        ("quy", "2026-Q0"),
        ("quy", "2026-q1"),
        ("quy", "0000-Q1"),
        ("quy", "٢٠٢٦-Q1"),
        ("nam", "0000"),
        ("nam", "26"),
        ("nam", "٢٠٢٦"),
        ("nam", "2026-11"),
        ("nam", 2026),
    ],
)
def test_ky_sai_bi_tu_choi(tmp_path, tan_suat, ky):
    with pytest.raises(LoiKhuonMau, match="ky"):
        ghi_them(replace(CPI, tan_suat=tan_suat), [replace(DUNG, ky=ky)], tmp_path)
    assert doc(CPI.ma, tmp_path) == []


@pytest.mark.parametrize(
    "truong, gia_tri",
    [
        ("gia_tri", math.nan),
        ("gia_tri", math.inf),
        ("gia_tri", -math.inf),
        ("gia_tri", "3.14"),
        ("gia_tri", None),
        ("gia_tri", True),
        pytest.param("gia_tri", 10**400, id="so_nguyen_qua_lon"),
        ("ngay_lay", "2026-02-30"),
        ("ngay_lay", "06/12/2026"),
        ("ngay_lay", "2026-12"),
        ("ngay_lay", None),
        ("trang_thai", "chan"),
        ("trang_thai", ""),
    ],
)
def test_mot_diem_sai_thi_khong_ghi_diem_nao(tmp_path, truong, gia_tri):
    ghi_them(CPI, [replace(DUNG, ky="2026-10")], tmp_path)
    truoc = (tmp_path / "vn_cpi_yoy.csv").read_bytes()
    with pytest.raises(LoiKhuonMau, match=truong):
        ghi_them(CPI, [DUNG, replace(DUNG, ky="2026-12", **{truong: gia_tri})], tmp_path)
    assert (tmp_path / "vn_cpi_yoy.csv").read_bytes() == truoc


def test_ky_khac_tan_suat_voi_dong_da_luu(tmp_path):
    # Hai dạng kỳ trong một tệp thì không so được kỳ nào mới hơn.
    ghi_them(CPI, [DUNG], tmp_path)
    with pytest.raises(LoiKhuonMau, match="tan_suat"):
        ghi_them(replace(CPI, tan_suat="nam"), [replace(DUNG, ky="2026")], tmp_path)
    assert doc(CPI.ma, tmp_path) == [DUNG]


# --- Quyền lưu ---


def han_che(quyen):
    return replace(CPI, quyen={"nso": "luu", "finhay": quyen, "ssi": quyen})


def tu(nguon, ky, gia_tri=3.0, trang_thai="nhan", ngay_lay="2026-12-24"):
    return Diem(ky, gia_tri, ngay_lay, nguon, trang_thai)


@pytest.fixture(params=["chi_trich", "chua_ro"])
def mo_ta_han_che(request):
    return han_che(request.param)


def test_nguon_han_che_khong_ghi_hai_ky(tmp_path, mo_ta_han_che):
    hai_ky = [tu("finhay", "2026-10", ngay_lay="2026-12-23"), tu("finhay", "2026-11")]
    with pytest.raises(LoiQuyen, match="finhay"):
        ghi_them(mo_ta_han_che, hai_ky, tmp_path)
    assert doc(CPI.ma, tmp_path) == []


def test_nguon_han_che_khong_chep_lich_su_tu_cu_den_moi(tmp_path, mo_ta_han_che):
    ghi_them(mo_ta_han_che, [tu("finhay", "2026-09")], tmp_path)
    for ky in ("2026-10", "2026-11"):
        with pytest.raises(LoiQuyen, match="2026-12-24"):
            ghi_them(mo_ta_han_che, [tu("finhay", ky)], tmp_path)
    assert [d.ky for d in doc(CPI.ma, tmp_path)] == ["2026-09"]


def test_nguon_han_che_khong_ghi_ky_khac_voi_ngay_lay_cu(tmp_path, mo_ta_han_che):
    ghi_them(mo_ta_han_che, [tu("finhay", "2026-10", ngay_lay="2026-11-24")], tmp_path)
    ghi_them(mo_ta_han_che, [tu("finhay", "2026-11")], tmp_path)
    with pytest.raises(LoiQuyen, match="2026-11-24"):
        ghi_them(mo_ta_han_che, [tu("finhay", "2026-11", 9.0, ngay_lay="2026-11-24")], tmp_path)


def test_nguon_han_che_moi_lan_mot_gia_tri(tmp_path, mo_ta_han_che):
    nhieu_so = [tu("finhay", "2026-11", float(so)) for so in range(12)]
    with pytest.raises(LoiQuyen, match="finhay"):
        ghi_them(mo_ta_han_che, nhieu_so, tmp_path)
    assert doc(CPI.ma, tmp_path) == []
    # Cùng một số viết hai lần thì không phải là hai giá trị.
    lap_lai = [tu("finhay", "2026-11", 3.0), tu("finhay", "2026-11", 3)]
    assert ghi_them(mo_ta_han_che, lap_lai, tmp_path) == 1


def test_nguon_han_che_khong_ghi_lui_qua_nhieu_lan_goi(tmp_path, mo_ta_han_che):
    ghi_them(mo_ta_han_che, [tu("finhay", "2026-11", ngay_lay="2026-12-23")], tmp_path)
    with pytest.raises(LoiQuyen, match="2026-10"):
        ghi_them(mo_ta_han_che, [tu("finhay", "2026-10")], tmp_path)
    assert [d.ky for d in doc(CPI.ma, tmp_path)] == ["2026-11"]


def test_dong_cho_xac_nhan_cung_chan_ghi_lui(tmp_path, mo_ta_han_che):
    cho = tu("finhay", "2026-11", trang_thai="cho_xac_nhan", ngay_lay="2026-12-23")
    ghi_them(mo_ta_han_che, [cho], tmp_path)
    with pytest.raises(LoiQuyen, match="2026-10"):
        ghi_them(mo_ta_han_che, [tu("finhay", "2026-10")], tmp_path)


def test_nguon_han_che_duoc_ghi_ky_moi_va_sua_ky_dang_co(tmp_path, mo_ta_han_che):
    for d in (
        tu("finhay", "2026-10", 1.0, "cho_xac_nhan"),
        tu("finhay", "2026-10", 1.0, "nhan"),
        tu("finhay", "2026-11", 2.0, ngay_lay="2026-12-25"),
        tu("finhay", "2026-11", 2.5, ngay_lay="2026-12-25"),
    ):
        assert ghi_them(mo_ta_han_che, [d], tmp_path) == 1


def test_gioi_han_tinh_rieng_tung_nguon(tmp_path, mo_ta_han_che):
    ghi_them(mo_ta_han_che, [tu("nso", "2026-12"), tu("finhay", "2026-11")], tmp_path)
    # nso và finhay đã có kỳ mới hơn, nhưng ssi thì chưa có gì.
    lan_hai = [tu("ssi", "2026-10"), tu("finhay", "2026-12", ngay_lay="2026-12-25")]
    assert ghi_them(mo_ta_han_che, lan_hai, tmp_path) == 2


def test_nguon_luu_duoc_ghi_ca_lich_su(tmp_path):
    lich_su = [tu("nso", f"2026-{thang:02}", float(thang)) for thang in (11, 3, 7)]
    assert ghi_them(CPI, lich_su, tmp_path) == 3
    assert ghi_them(CPI, [tu("nso", "2026-01")], tmp_path) == 1


@pytest.mark.parametrize("nguon", ["fred", ""])
def test_nguon_khong_co_trong_quyen(tmp_path, nguon):
    with pytest.raises(LoiQuyen):
        ghi_them(CPI, [DUNG, tu(nguon, "2026-11")], tmp_path)
    assert list(tmp_path.iterdir()) == []


def test_muc_quyen_la_thi_khong_ghi(tmp_path):
    with pytest.raises(LoiQuyen):
        ghi_them(replace(CPI, quyen={"nso": "khong_ro"}), [DUNG], tmp_path)
    assert list(tmp_path.iterdir()) == []


# --- Dòng trùng ---


def test_quay_lai_gia_tri_cu_van_la_dong_moi(tmp_path):
    for gia_tri in (3.14, 3.15, 3.14):
        assert ghi_them(CPI, [replace(DUNG, gia_tri=gia_tri)], tmp_path) == 1
    assert [d.gia_tri for d in doc(CPI.ma, tmp_path)] == [3.14, 3.15, 3.14]


def test_trung_trong_mot_lan_goi(tmp_path):
    sua = replace(DUNG, gia_tri=3.15)
    assert ghi_them(CPI, [DUNG, DUNG, sua, sua, DUNG], tmp_path) == 3
    assert [d.gia_tri for d in doc(CPI.ma, tmp_path)] == [3.14, 3.15, 3.14]


def test_doi_trang_thai_hay_nguon_la_dong_moi(tmp_path):
    ghi_them(CPI, [replace(DUNG, trang_thai="cho_xac_nhan")], tmp_path)
    assert ghi_them(CPI, [DUNG], tmp_path) == 1
    assert ghi_them(CPI, [replace(DUNG, nguon="finhay")], tmp_path) == 1
    # Dòng của finhay ghi sau không làm dòng của nso thành "mới".
    assert ghi_them(CPI, [DUNG], tmp_path) == 0


def test_so_nguyen_ghi_lai_khong_thanh_dong_moi(tmp_path):
    lon = 2**53 + 1
    assert ghi_them(CPI, [replace(DUNG, gia_tri=lon)], tmp_path) == 1
    assert ghi_them(CPI, [replace(DUNG, gia_tri=lon)], tmp_path) == 0


# --- moi_nhat ---


def test_sua_ky_cu_khong_che_ky_moi(tmp_path):
    ghi_them(CPI, [replace(DUNG, ky="2026-10"), DUNG], tmp_path)
    ghi_them(CPI, [replace(DUNG, ky="2026-10", gia_tri=9.0)], tmp_path)
    assert moi_nhat(CPI, tmp_path) == DUNG


def test_moi_nhat_bo_qua_so_cho_xac_nhan(tmp_path):
    cho = replace(DUNG, trang_thai="cho_xac_nhan")
    ghi_them(CPI, [cho], tmp_path)
    assert moi_nhat(CPI, tmp_path) is None
    ghi_them(CPI, [DUNG, replace(cho, gia_tri=9.0), replace(cho, ky="2026-12")], tmp_path)
    assert moi_nhat(CPI, tmp_path) == DUNG


@pytest.mark.parametrize("dao", [False, True])
def test_nhieu_nguon_cung_ky_thi_dung_so_cua_nguon_dung_truoc_trong_quyen(tmp_path, dao):
    nso, finhay = DUNG, replace(DUNG, nguon="finhay", gia_tri=4.0)
    for d in (finhay, nso) if dao else (nso, finhay):
        ghi_them(CPI, [d], tmp_path)
    assert moi_nhat(CPI, tmp_path) == nso
    assert moi_nhat(replace(CPI, quyen=dict(reversed(CPI.quyen.items()))), tmp_path) == finhay
    # Nguồn đã bị bỏ khỏi quyen thì đứng cuối.
    assert moi_nhat(replace(CPI, quyen={"finhay": "chua_ro"}), tmp_path) == finhay
    # Cùng một nguồn thì lấy dòng ghi sau cùng; kỳ mới hơn thì nguồn nào cũng thắng.
    sua = replace(nso, gia_tri=3.2, ngay_lay="2027-01-06")
    ghi_them(CPI, [sua], tmp_path)
    assert moi_nhat(CPI, tmp_path) == sua
    ky_moi = replace(finhay, ky="2026-12", ngay_lay="2027-01-07")
    ghi_them(CPI, [ky_moi], tmp_path)
    assert moi_nhat(CPI, tmp_path) == ky_moi


def test_chuoi_chua_co_tep(tmp_path):
    assert doc("chua_co", tmp_path / "chua_co") == []
    assert moi_nhat(CPI, tmp_path) is None


# --- Tệp ---


def test_noi_dung_tep_va_tao_thu_muc(tmp_path):
    thu_muc = tmp_path / "kho" / "dulieu"
    ghi_them(CPI, [DUNG, replace(DUNG, ky="2026-12", gia_tri=3)], thu_muc)
    assert (thu_muc / "vn_cpi_yoy.csv").read_bytes().decode() == (
        TIEU_DE + "2026-11,3.14,2026-12-06,nso,nhan\n2026-12,3.0,2026-12-06,nso,nhan\n"
    )


@pytest.mark.parametrize("so", [0.1 + 0.2, 26345.123456, 1e-7])
def test_so_doc_ra_dung_y_so_ghi_vao(tmp_path, so):
    ghi_them(CPI, [replace(DUNG, gia_tri=so)], tmp_path)
    assert doc(CPI.ma, tmp_path)[0].gia_tri == so


def test_ghi_tu_generator(tmp_path):
    hai_ky = [replace(DUNG, ky="2026-10"), DUNG]
    assert ghi_them(CPI, (d for d in hai_ky), tmp_path) == 2
    assert doc(CPI.ma, tmp_path) == hai_ky


def test_khong_co_gi_moi_thi_khong_dung_vao_tep(tmp_path):
    thu_muc = tmp_path / "dulieu"
    assert ghi_them(CPI, [], thu_muc) == 0
    assert not thu_muc.exists()


def test_ghi_them_giu_nguyen_phan_cu(tmp_path):
    tep = tmp_path / "vn_cpi_yoy.csv"
    ghi_them(CPI, [DUNG], tmp_path)
    truoc = tep.read_bytes()
    ghi_them(CPI, [replace(DUNG, gia_tri=3.15)], tmp_path)
    assert tep.read_bytes() == truoc + b"2026-11,3.15,2026-12-06,nso,nhan\n"


@pytest.mark.parametrize("cu", ["", "2026-10,3.0,2026-11-06,nso,nhan"])
def test_tep_khong_ket_thuc_bang_xuong_dong(tmp_path, cu):
    tep = tmp_path / "vn_cpi_yoy.csv"
    truoc = (TIEU_DE + cu).removesuffix("\n")
    tep.write_text(truoc)
    assert ghi_them(CPI, [DUNG], tmp_path) == 1
    assert tep.read_text() == truoc + "\n2026-11,3.14,2026-12-06,nso,nhan\n"
    assert doc(CPI.ma, tmp_path)[-1] == DUNG


@pytest.mark.parametrize(
    "noi_dung",
    [
        b"",
        b"ky,gia_tri\n",
        b"gia_tri,ky,ngay_lay,nguon,trang_thai\n",
        b"\xef\xbb\xbf" + TIEU_DE.encode(),
        TIEU_DE.encode() + b"2026-10,3.0,2026-11-06,ns",
        TIEU_DE.encode() + b"2026-10,3.0,2026-11-06,nso,nhan,them\n",
        TIEU_DE.encode() + b"2026-10,abc,2026-11-06,nso,nhan\n",
        TIEU_DE.encode() + b"2026-10,nan,2026-11-06,nso,nhan\n",
        TIEU_DE.encode() + b"2026-13,3.0,2026-11-06,nso,nhan\n",
        TIEU_DE.encode() + b"2026-10,3.0,06/11/2026,nso,nhan\n",
        TIEU_DE.encode() + b"2027-05,3.0,2027-01-06,nso,nhan\n",
        TIEU_DE.encode() + b"2026-10,3.0,2026-11-06,nso,chan\n",
        TIEU_DE.encode() + b'2026-10,3.0,2026-11-06,"nso,nhan\n',
        TIEU_DE.encode() + b'2026-10,3.0,2026-11-06,"nso"x,nhan\n',
        TIEU_DE.encode() + b"2026-10,3.0,2026-11-06,\xff,nhan\n",
    ],
)
def test_tep_hong_thi_bao_va_khong_ghi(tmp_path, noi_dung):
    tep = tmp_path / "vn_cpi_yoy.csv"
    tep.write_bytes(noi_dung)
    with pytest.raises(LoiKhuonMau, match="vn_cpi_yoy.csv"):
        doc(CPI.ma, tmp_path)
    with pytest.raises(LoiKhuonMau, match="vn_cpi_yoy.csv"):
        ghi_them(CPI, [DUNG], tmp_path)
    assert tep.read_bytes() == noi_dung


def test_dong_hong_thi_neu_so_dong(tmp_path):
    (tmp_path / "vn_cpi_yoy.csv").write_text(
        TIEU_DE + "2026-10,3.0,2026-11-06,nso,nhan\n2026-11,abc,2026-12-06,nso,nhan\n"
    )
    with pytest.raises(LoiKhuonMau, match="dòng 3"):
        doc(CPI.ma, tmp_path)


@pytest.mark.parametrize(
    "cu, moi",
    [(None, b"b\n"), (b"", b"b\n"), (b"a\n", b"a\nb\n"), (b"a", b"a\nb\n")],
    ids=["chua_co_tep", "tep_rong", "du_xuong_dong", "thieu_xuong_dong"],
)
def test_them_cuoi_khong_dinh_vao_dong_cu(tmp_path, cu, moi):
    tep = tmp_path / "kho" / "a.jsonl"
    if cu is not None:
        tep.parent.mkdir()
        tep.write_bytes(cu)
    them_cuoi(tep, b"b\n")
    assert tep.read_bytes() == moi
