"""Dựng trang từ bản sao nội dung thật của repo: đủ phần, không lộ mã, hỏng thì nói rõ chỗ hỏng."""

import json
import re
import shutil
from datetime import date
from pathlib import Path

import pytest
import yaml

from macrostudy.chuoi import LoiKhuonMau
from macrostudy.trang import _cau_dau, _duong, _Trang, dung, viet_ngay, viet_so

REPO = Path(__file__).parent.parent
NGAY = date(2026, 12, 25)
CAN = ("docs/research", "sukien", "bangchung", "cauhinh", "dulieu", "dubao", "lanchay", "kichban")


@pytest.fixture
def goc(tmp_path):
    for ten in (*CAN, "buctranh", "bantin", "trang", "lich"):
        shutil.copytree(REPO / ten, tmp_path / ten)
    # Chỉ giữ bản viết ngày 25/12/2026, để bản mới hằng tuần không làm đổi kết quả kiểm.
    for ten in ("kichban", "buctranh", "bantin", "lanchay"):
        for tep in (tmp_path / ten).iterdir():
            if tep.stem != "2026-12-25":
                tep.unlink()
    return tmp_path


def lam(goc, ngay=NGAY):
    dung(goc, ngay, goc / "tam/trang.html")
    return (goc / "tam/trang.html").read_text("utf-8")


def than(trang):
    """Phần người đọc thấy: bỏ mã lệnh và khuôn hình."""
    return re.sub(r"<(script|style)\b.*?</\1>", "", trang, flags=re.S)


def nguon(trang):
    i = re.search(r'"[^"]+/[a-zA-Z0-9_-]+": ?\{"t":', trang).start() - 1
    return json.JSONDecoder().raw_decode(trang[i:].replace("<\\/", "</"))[0]


def viet(goc, ten, chu):
    (goc / ten).write_text(chu, "utf-8")


def sua(goc, ten, cu, moi):
    chu = (goc / ten).read_text("utf-8")
    assert cu in chu
    viet(goc, ten, chu.replace(cu, moi, 1))


def test_du_phan_khong_lo_ma_va_noi_nao_cung_toi_duoc(goc):
    trang = lam(goc)
    chu = than(trang)
    assert "{{" not in trang
    assert not re.search(r"\[(?:sk:|[a-z0-9_-]+[/@])[^\]]*\]", chu)
    cho = set(re.findall(r'<main id="v-([a-z0-9-]+)"', trang))
    assert {"hom-nay", "ban-do", "xang-2027", "nghien-cuu", "su-kien"} <= cho
    assert set(re.findall(r'href="#([a-z0-9-]+)"', chu)) <= cho
    ds = re.search(r"const (?:V|MOI|CAC)\w*=\[([^\]]+)\]", trang)
    if ds:
        assert set(re.findall(r"[\"']([a-z0-9-]+)[\"']", ds[1])) == cho


def test_moi_so_nho_deu_co_nguon(goc):
    trang = lam(goc)
    ma = {x for ds in re.findall(r'data-n="([^"]+)"', than(trang)) for x in ds.split()}
    assert ma and ma <= nguon(trang).keys()


def test_kich_ban_hien_dung_phan_tram_va_dau_hieu(goc):
    bo = yaml.safe_load((goc / "kichban/2026-12-25.yaml").read_text("utf-8"))
    chu = than(lam(goc))
    for kb in bo["kich_ban"]:
        assert chu.count(f'<b class="lon">{kb["xac_suat"]}%</b>') >= 2
        assert f'id="kb-{kb["id"]}"' in chu
    assert "chưa tới ngày" in chu and "Để suy nghĩ, chưa phải kế hoạch" in chu


def test_dau_hieu_da_xay_ra_thi_noi_ra(goc):
    dong = "2027-02-26,120,2027-02-27,finhay,nhan\n"
    with (goc / "dulieu/brent.csv").open("a", encoding="utf-8") as f:
        f.write(dong)
    chu = than(lam(goc, date(2027, 2, 28)))
    assert "1 dấu hiệu đã xảy ra" in chu
    assert "không xảy ra" in chu


def test_moc_da_qua_thi_khong_con_o_sap_toi(goc):
    truoc, sau = (than(lam(goc, d)) for d in (NGAY, date(2027, 1, 4)))
    assert "<time>3/1/2027</time>" in truoc and "<time>3/1/2027</time>" not in sau
    assert "<time>5/1/2027</time>" in sau


def test_lich_ghep_moc_va_su_kien(goc):
    truoc, sau = (
        than(lam(goc, d)).split('id="v-lich"')[1].split("</main>")[0] for d in (NGAY, date(2027, 3, 1))
    )
    assert "Fed họp xong lần cuối trong năm" in truoc and "Hết hạn: Thuế giá trị gia tăng" in truoc
    assert "Nghỉ Tết Nguyên đán" in truoc and "Nghỉ Tết Nguyên đán" not in sau
    assert "Tháng 2/2027" not in sau and "Tháng 3/2027" in sau


def test_lich_tro_toi_su_kien_khong_co_thi_bao(goc):
    sua(goc, "lich/moc.yaml", "  us-232-do-go: {", "  khong-co-dau: {")
    with pytest.raises(LoiKhuonMau, match="khong-co-dau"):
        lam(goc)


@pytest.mark.parametrize(
    ("lc", "mong"),
    [
        (None, "Chưa có lần chạy hằng tuần nào được ghi"),
        ({"hoan_tat": False, "thieu": {}, "thay_doi": []}, "chưa chạy xong"),
        ({"hoan_tat": True, "thieu": {"brent": "x"}, "thay_doi": []}, "thiếu 1 nguồn"),
        ({"hoan_tat": True, "thieu": {}, "thay_doi": [{}, {}]}, "có 2 thay đổi"),
        ({"hoan_tat": True, "thieu": {}, "thay_doi": []}, "không có thay đổi"),
    ],
)
def test_dong_trang_thai_theo_nhat_ky(goc, lc, mong):
    if lc is None:
        shutil.rmtree(goc / "lanchay")
    else:
        (goc / "lanchay/2026-12-20.json").write_text(json.dumps({"ngay": "2026-12-20"} | lc))
        viet(goc, "lanchay/2026-12-25.json", json.dumps({"ngay": "2026-12-25"} | lc))
    assert mong in than(lam(goc))


def test_du_bao_da_cham_thi_noi_so_that_va_vi_sao(goc):
    ma = [json.loads(x)["id"] for x in (goc / "dubao/dubao.jsonl").read_text("utf-8").splitlines()]
    diem = [
        {"id": ma[0], "dung": True, "brier": 0.09, "brier_nen": 0.0841, "so_dung_de_cham": 5.02},
        {"id": ma[1], "dung": False, "brier": 0.09, "brier_nen": 0.5625, "so_dung_de_cham": 2.71},
    ]
    viet(goc, "dubao/cham.jsonl", "".join(json.dumps(d) + "\n" for d in diem))
    viet(goc, "dubao/giai-thich.yaml", f"{ma[0]}: Lợi suất đi ngang <cả tuần>.\n")
    chu = than(lam(goc))
    assert "Đã chấm 2 dự báo: app đoán gần hơn mức nền 1 lần, xa hơn 1 lần." in chu
    assert "chưa kết luận được" in chu
    assert "Đã chấm: xảy ra, số thật 5,02%" in chu
    assert "không xảy ra, số thật 2,71%" in chu
    assert "Lợi suất đi ngang &lt;cả tuần&gt;." in chu
    assert chu.count("Chưa viết vì sao đoán gần hay xa.") == 1
    viet(goc, "dubao/giai-thich.yaml", f"{ma[2]}: Chưa có số.\n")
    with pytest.raises(LoiKhuonMau, match="chưa chấm"):
        lam(goc)


def test_lan_chay_dau_thi_khong_noi_la_khong_doi(goc):
    lc = {"ngay": "2026-12-25", "hoan_tat": True, "thieu": {}, "thay_doi": []}
    viet(goc, "lanchay/2026-12-25.json", json.dumps(lc))
    chu = than(lam(goc))
    assert "lần đầu, chưa có gì để so" in chu and "không có thay đổi" not in chu


def test_giai_doan_chuoi_so_va_nguon_la_van_dung_duoc(goc):
    tep = next((goc / "sukien").glob("*.yaml"))
    sk = yaml.safe_load(tep.read_text("utf-8")) | {"giai_doan": "la_lam", "ten": "Tên lạ lắm"}
    viet(goc, f"sukien/{tep.name}", yaml.safe_dump(sk, allow_unicode=True))
    cu = yaml.safe_load((goc / "cauhinh/chuoi/brent.yaml").read_text("utf-8"))
    viet(goc, "cauhinh/chuoi/moi.yaml", yaml.safe_dump(cu | {"ma": "moi", "ten": "Chuỗi mới"}))
    viet(
        goc,
        "dulieu/moi.csv",
        "ky,gia_tri,ngay_lay,nguon,trang_thai\n2026-12-24,5,x,nguon-la,nhan\n",
    )
    chu = than(lam(goc))
    assert "Khác" in chu and "Tên lạ lắm" in chu and "Chuỗi mới" in chu and "nguon-la" in chu


def test_chu_co_dau_ngoac_nhon_khong_thanh_the_html(goc):
    sua(
        goc, "bantin/2026-12-25.md", "## Đáng để ý\n", "## Đáng để ý\n\n<script>alert(1)</script>\n"
    )
    assert "<script>alert(1)" not in lam(goc)


@pytest.mark.parametrize(
    ("ten", "cu", "moi", "loi"),
    [
        ("bantin/2026-12-25.md", "[brent@2026-12-24]", "[brent@1999-01-01]", "chưa có số brent"),
        ("bantin/2026-12-25.md", "[brent@2026-12-24]", "[sk:khong-co]", "không có sự kiện"),
        ("bantin/2026-12-25.md", "[brent@2026-12-24]", "[a/b]", "không có nguồn"),
        ("bantin/2026-12-25.md", "- **3/1/2027:**", "- Ngày 3/1:", "phải có dạng"),
        ("bantin/2026-12-25.md", "# ", "", "dòng đầu"),
        ("trang/khuon.html", "{{MOC}}", "", "MOC"),
    ],
)
def test_hong_thi_noi_ro_cho_hong(goc, ten, cu, moi, loi):
    sua(goc, ten, cu, moi)
    with pytest.raises(LoiKhuonMau, match=loi):
        lam(goc)
    assert not (goc / "tam/trang.html").exists()


@pytest.mark.parametrize("ten", ["bantin", "buctranh", "kichban"])
def test_thieu_ban_viet_thi_noi_thieu_gi(goc, ten):
    shutil.rmtree(goc / ten)
    with pytest.raises(LoiKhuonMau, match=ten):
        lam(goc)


def test_them_the_ma_quen_bang_ten_thi_bao(goc):
    tep = next((goc / "docs/research").glob("*/the-*.md"))
    chu = tep.read_text("utf-8")
    viet(goc, f"docs/research/{tep.parent.name}/the-moi.md", re.sub(r"(?m)^id: .*", "id: moi", chu))
    with pytest.raises(LoiKhuonMau, match="moi"):
        lam(goc)


def test_viet_so_va_ngay_kieu_viet_nam():
    assert viet_so(1571.11) == "1.571,11" and viet_so(-0.5) == "−0,5"
    assert viet_ngay("2026-12-24") == "24/12/2026"
    assert (viet_ngay("2026-Q3"), viet_ngay("2026-11")) == ("quý 3/2026", "tháng 11/2026")


def test_bai_nganh_co_muc_rieng(goc):
    thu_muc = goc / "docs/research/nganh-vi-du"
    thu_muc.mkdir()
    (thu_muc / "bang-chung.json").write_text("[]", "utf-8")
    viet(goc, "docs/research/nganh-vi-du/nganh-vi-du.md", "# Ngành ví dụ\n\n## Sống nhờ gì\n\nKhách.\n")
    trang = lam(goc)
    assert '<main id="v-nganh-vi-du">' in trang
    muc = re.search(r"<h2>Từng ngành ở Việt Nam</h2>.*?</section>", trang, re.S)[0]
    assert '<a href="#nganh-vi-du">Ngành ví dụ</a>' in muc


def test_moi_ngay_chi_hien_mot_lan_va_nut_nhay_deu_toi_duoc(goc):
    trang = lam(goc)
    for phan in re.findall(r'<main id="v-(?:hom-nay|lich)">.*?</main>', trang, re.S):
        cac_ngay = re.findall(r'data-ngay="([^"]+)"', phan)
        assert cac_ngay and len(cac_ngay) == len(set(cac_ngay))
    ma = set(re.findall(r'id="([^"]+)"', trang))
    assert set(re.findall(r'data-toi="([^"]+)"', than(trang))) <= ma


def test_dai_so_dau_trang_lay_so_moi_nhat_va_bo_so_chua_co(goc):
    viet(goc, "dulieu/brent.csv", "ky,gia_tri,ngay_lay,nguon,trang_thai\n"
         "2026-12-23,70,2026-12-25,finhay,nhan\n2026-12-24,71.5,2026-12-25,finhay,nhan\n")  # fmt: skip
    (goc / "dulieu/vnindex.csv").unlink()
    dai = _Trang(goc, NGAY)._so_chinh()
    assert "<b>71,5</b>" in dai and "24/12/2026" in dai and "VN-Index" not in dai


def test_cau_dau_khong_cat_giua_so_va_khong_mat_chu():
    chu = "Thuế xăng dầu còn 1.900 đồng một lít. Áp dụng từ 1/1/2027. Chưa ký."
    assert _cau_dau(chu) == ("Thuế xăng dầu còn 1.900 đồng một lít.", "Áp dụng từ 1/1/2027. Chưa ký.")
    assert _cau_dau("Một câu") == ("Một câu", "")


def test_duong_nho_can_du_tam_so():
    ds = [{"ky": f"2026-12-{n:02}", "gia_tri": str(n)} for n in range(1, 9)]
    assert _duong(ds[:7]) == "" and "thấp nhất 1, cao nhất 8" in _duong(ds)
    assert "nan" not in _duong([r | {"gia_tri": "3"} for r in ds])
