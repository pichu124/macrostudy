import hashlib
import json
import os
import shutil
import subprocess
import sys
import unicodedata
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest
import yaml

from macrostudy import chuoi, phien
from macrostudy.__main__ import chay, ngay_viet_nam
from macrostudy.cauhinh import doc_cau_hinh
from macrostudy.chuoi import Diem
from macrostudy.dubao import doc_du_bao
from macrostudy.nguon import bls, fed, treasury
from macrostudy.sukien import doc_bang_chung
from macrostudy.tai import ThieuNguon, ten_may_chu
from macrostudy.thuthap import MoiTruong

GOC_THAT = Path(__file__).resolve().parents[1]
CHU_NHAT = "2026-12-27"
NSO = "https://www.nso.gov.vn/"
BAI_CPI = f"{NSO}cpi-thang-11/"
TIN_FED = "https://vidu.gov/tin.xml"
FED_TRAI_PHIEU, FED_USD = fed.URL["us_10y"], fed.URL["usd_index"]


# --- Kho giả: repo git thật trong thư mục tạm, chỉ mạng và GitHub là giả ---


def mo_ta(ma, **sua):
    mac_dinh = {
        "ma": ma,
        "ten": f"Chuỗi {ma}",
        "don_vi": "%",
        "tan_suat": "ngay",
        "kieu": "muc",
        "quyen": {"finhay": "chua_ro"},
        "thap": 0,
        "cao": 200,
        "buoc_bat_thuong": 1.0,
        "tre_cong_bo_ngay": 2,
    }
    return mac_dinh | sua


def qua(cong_cu, **them):
    return {"cong_cu": cong_cu, "tham_so": {}} | them


LAY_BRENT = qua("get_commodity_quote", tham_so={"symbol": "BZ"}, truong="price")
LAY_CPI = qua("get_macro_indicator", tham_so={"code": "vn-cpi-yoy"}, truong="value")
TY_GIA_SSI = qua(
    "list_foreign_currency", truong="sell", loc={"currency_name": "USD"}, dang_ngay="%d/%m/%Y"
)
CAC_MO_TA = [
    mo_ta(
        "vn_cpi_yoy",
        tan_suat="thang",
        kieu="thay_doi",
        quyen={"nso": "luu", "finhay": "chua_ro"},
        thap=-5,
        cao=30,
        tre_cong_bo_ngay=15,
        lay_qua={"finhay": LAY_CPI},
    ),
    mo_ta("us_10y", quyen={"treasury": "luu", "fed": "luu"}, cao=20, buoc_bat_thuong=0.5),
    mo_ta("us_2y", quyen={"treasury": "luu", "fed": "luu"}, cao=20, buoc_bat_thuong=0.5),
    mo_ta("usd_index", quyen={"fed": "luu"}, buoc_bat_thuong=5),
    mo_ta("brent", buoc_bat_thuong=10, lay_qua={"finhay": LAY_BRENT}),
    mo_ta(
        "usd_vnd",
        don_vi="đồng",
        quyen={"finhay": "chua_ro", "ssi": "chua_ro"},
        thap=15000,
        cao=40000,
        buoc_bat_thuong=500,
        lay_qua={"finhay": qua("get_forex_quote", truong="price"), "ssi": TY_GIA_SSI},
    ),
]
APP = {
    "bat_buoc": ["vn_cpi_yoy", "us_10y", "usd_index"],
    "da_dong_y_bo": [],
    "da_dong_y_sua": [],
    "so_ngay_sap_den_han": 60,
    "trang_quet": {"fed_fomc": {"url": TIN_FED, "dau_hieu": "<rss"}},
}
SU_KIEN = {
    "id": "vn-thue-gia",
    "loai": "chinh_sach",
    "ten": "Thuế giả để thử",
    "ban_hanh": "Chính phủ",
    "so_hieu": "80/2026/NĐ-CP",
    "thay_doi": "Thuế suất từ 10% xuống 8%",
    "ngay_cong_bo": "2026-06-01",
    "ngay_hieu_luc": "2026-07-01",
    "ngay_het_han": "2027-02-01",
    "sau_khi_het_han": "thuế suất về lại 10%",
    "kenh": "giá tiêu dùng",
    "the": [],
    "giai_doan": "co_hieu_luc",
    "bang_chung": ["ev-001"],
    "thay_the_boi": None,
}
TRICH = "Nghị định 80/2026/NĐ-CP quy định thuế suất 8%"
BANG_CHUNG = {
    "id": "ev-001",
    "url": "https://vanban.chinhphu.vn/vi-du",
    "ngay_lay": "2026-12-20",
    "khang_dinh": "Thuế suất giảm còn 8%",
    "doan_trich": TRICH,
    "loai": "toan_van_co_quan",
    "nguon_goc": "Chính phủ",
    "trang_thai": "da_mo_nguon",
    "ma_van_ban": "a" * 64,
    "ma_doan_trich": hashlib.sha256(TRICH.encode("utf-8")).hexdigest(),
}


def trang_cpi(yoy="3,10", nam=2026, thang=11):
    ten = f"Chỉ số giá tiêu dùng tháng {thang} năm {nam}"
    return {
        NSO: f'<title>Trang chủ</title><a href="{BAI_CPI}">{ten}</a>',
        BAI_CPI: f"<title>{ten}</title><p>Chỉ số giá tiêu dùng tháng {thang} tăng 0,20% so với"
        f" tháng trước; tăng {yoy}% so với cùng kỳ năm trước.</p>",
    }


def trang_treasury(so, nam=2026):
    """`so` gồm {ngày ISO: (2 năm, 10 năm)}."""
    dong = "".join(
        f"{ngay[5:7]}/{ngay[8:]}/{ngay[:4]},{hai},{muoi}\n" for ngay, (hai, muoi) in so.items()
    )
    return {treasury.URL["us_10y"].format(nam=nam): f'Date,"2 Yr","10 Yr"\n{dong}'}


def trang_fed(url, cot, so):
    dong = "".join(f"{ngay},{','.join(map(str, gia_tri))}\n" for ngay, gia_tri in so.items())
    return {url: f'"Time Period",{",".join(cot)}\n{dong}'}


def trang_fed_trai_phieu(so):
    return trang_fed(FED_TRAI_PHIEU, ["RIFLGFCY02_N.B", "RIFLGFCY10_N.B"], so)


class Mang:
    """Đứng thay `tai.lay`: cùng chữ ký, trang nào không khai thì coi như máy chủ hỏng."""

    def __init__(self):
        self.trang = {}
        self.goi = []

    def __call__(self, url, dau_hieu, *, json_gui=None):
        self.goi.append((url, json_gui))
        noi_dung = self.trang.get(url, ThieuNguon(ten_may_chu(url), "máy chủ trả mã 503"))
        if callable(noi_dung):
            noi_dung = noi_dung(json_gui)
        if isinstance(noi_dung, Exception):
            raise noi_dung
        if dau_hieu not in noi_dung:
            raise ThieuNguon(ten_may_chu(url), "trả mã 200 nhưng là trang lỗi")
        return noi_dung


@dataclass
class KetQua:
    ma_thoat: int
    chu: str
    so_dong_them: int
    lan_chay: phien.LanChay | None

    @property
    def ket_luan(self):
        return phien.ket_luan(self.lan_chay)

    def dong(self, chu):
        """Các dòng in ra có nhắc tới `chu`."""
        return [d for d in self.chu.splitlines() if chu in d]


class Kho:
    def __init__(self, goc):
        self.goc = goc
        self.tep_nhap = goc.parent / "nhap.json"
        self.mang = Mang()
        self.repo = {"private": True}
        self.da_hoi_repo = []
        self.app = json.loads(json.dumps(APP))
        goc.mkdir()
        self.git("init", "-q", "-b", "main")
        for m in CAC_MO_TA:
            self.ghi_mo_ta(m)
        self.ghi_app()
        self.ghi_yaml("sukien/vn-thue-gia.yaml", SU_KIEN)
        self.ghi_yaml("bangchung/ev-001.yaml", BANG_CHUNG)
        self.mang.trang |= trang_cpi() | {TIN_FED: "<rss>tin</rss>"}
        self.ngay(CHU_NHAT)
        self.da_co = self.cac_tep()

    def git(self, *lenh):
        lenh = ["git", "-C", str(self.goc), *lenh]
        return subprocess.run(lenh, check=True, capture_output=True, text=True).stdout.strip()

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", "thử")
        return self.git("rev-parse", "HEAD")

    # Chuẩn bị

    def ghi_yaml(self, ten, noi_dung):
        tep = self.goc / ten
        tep.parent.mkdir(parents=True, exist_ok=True)
        tep.write_text(yaml.safe_dump(noi_dung, allow_unicode=True, sort_keys=False), "utf-8")

    def ghi_mo_ta(self, noi_dung):
        self.ghi_yaml(f"cauhinh/chuoi/{noi_dung['ma']}.yaml", noi_dung)

    def ghi_app(self, **sua):
        self.app |= sua
        self.ghi_yaml("cauhinh/app.yaml", self.app)

    def ghi_su_kien(self, **sua):
        noi_dung = SU_KIEN | sua
        self.ghi_yaml(f"sukien/{noi_dung['id']}.yaml", noi_dung)

    def ghi_bang_chung(self, **sua):
        noi_dung = BANG_CHUNG | sua
        self.ghi_yaml(f"bangchung/{noi_dung['id']}.yaml", noi_dung)

    def ngay(self, ngay):
        """Sang ngày khác; hai trang của Mỹ có thêm số của các ngày làm việc trước đó."""
        self.hom_nay = date.fromisoformat(ngay)
        truoc = (self.hom_nay - timedelta(days=n) for n in range(8, 0, -1))
        lam_viec = [n.isoformat() for n in truoc if n.weekday() < 5]
        nam = self.hom_nay.year
        self.mang.trang |= trang_treasury(
            {n: (4.2, 4.5) for n in lam_viec if n[:4] == str(nam)}, nam
        )
        self.mang.trang |= trang_fed_trai_phieu({n: (4.2, 4.5) for n in lam_viec})
        self.mang.trang |= trang_fed(FED_USD, ["JRXWTFB_N.B"], {n: (120.5,) for n in lam_viec})

    def cong_khai(self):
        self.repo = {"private": False}

    def lam_hong(self, buoc):
        """Để bước này gặp lỗi không lường trước: chỗ của thư mục nay là một tệp."""
        thu_muc = self.goc / {"su-kien": "sukien"}[buoc]
        shutil.rmtree(thu_muc)
        thu_muc.write_text("không phải thư mục")

    def bo_nguon_bat_buoc(self, ma):
        self.da_chay("2026-12-20")
        self.ngay(CHU_NHAT)
        self.ghi_app(bat_buoc=[m for m in self.app["bat_buoc"] if m != ma])

    def da_chay(self, ngay):
        self.ngay(ngay)
        kq = self.chay("tai", "su-kien", "ket-luan")
        assert kq.lan_chay.hoan_tat
        return kq

    # Chạy và xem

    def lenh(self, *argv):
        def lay_repo(goc):
            self.da_hoi_repo.append(goc)
            if isinstance(self.repo, Exception):
                raise self.repo
            return self.repo

        in_ra = []
        mt = MoiTruong(self.goc, self.hom_nay, self.mang, lay_repo, in_ra.append)
        truoc = self.so_dong()
        ma_thoat = chay([str(a) for a in argv], mt)
        nhat_ky = self.goc / "lanchay" / f"{self.hom_nay}.json"
        return KetQua(
            ma_thoat,
            "\n".join(in_ra),
            self.so_dong() - truoc,
            phien.doc_lan_chay(nhat_ky) if nhat_ky.exists() else None,
        )

    def chay(self, *cac_lenh):
        """Chạy lần lượt các lệnh không có tham số. Mã thoát là của lệnh cuối."""
        cac_kq = [self.lenh(lenh) for lenh in cac_lenh]
        return KetQua(
            cac_kq[-1].ma_thoat,
            "\n".join(kq.chu for kq in cac_kq),
            sum(kq.so_dong_them for kq in cac_kq),
            cac_kq[-1].lan_chay,
        )

    def ghi_tep_nhap(self, noi_dung):
        self.tep_nhap.write_text(json.dumps(noi_dung, ensure_ascii=False), "utf-8")
        return self.tep_nhap

    def nhap(self, cac_muc):
        return self.lenh("nhap", self.ghi_tep_nhap(cac_muc))

    def du_bao(self, *cac_muc):
        return self.lenh("du-bao", self.ghi_tep_nhap(list(cac_muc)))

    def doc(self, ma):
        return chuoi.doc(ma, self.goc / "dulieu")

    def ghi_so(self, ma, *cac_dong):
        """Đặt sẵn số trong kho: (kỳ, giá trị, ngày lấy, nguồn, trạng thái)."""
        [m] = [m for m in chuoi.doc_mo_ta(self.goc / "cauhinh/chuoi").values() if m.ma == ma]
        for dong in cac_dong:
            chuoi.ghi_them(m, [Diem(*dong)], self.goc / "dulieu")

    def so_dong(self):
        return sum(len(t.read_bytes().splitlines()) - 1 for t in self.goc.glob("dulieu/*.csv"))

    def trang_thai(self):
        return phien.doc_dang_chay(self.goc / "tam/dang-chay.json", self.hom_nay)

    def cac_tep(self):
        return {t for t in self.goc.rglob("*") if ".git" not in t.relative_to(self.goc).parts}

    def tep_moi(self):
        """Mọi tệp và thư mục, kể cả thư mục rỗng, có thêm từ lúc dựng kho."""
        return sorted(str(t.relative_to(self.goc)) for t in self.cac_tep() - self.da_co)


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


def muc_nhap(chuoi, ky, gia_tri, tra_ve, nguon="finhay", **them):
    tra_ve = tra_ve if isinstance(tra_ve, str) else json.dumps(tra_ve, ensure_ascii=False)
    return {"chuoi": chuoi, "ky": ky, "gia_tri": gia_tri, "nguon": nguon, "tra_ve": tra_ve} | them


def cpi_finhay(ky, gia_tri, trong_bai=None):
    noi_dung = {"series": [{"period": trong_bai or ky, "value": gia_tri}]}
    return muc_nhap("vn_cpi_yoy", ky, gia_tri, noi_dung)


def brent(ky, gia_tri):
    noi_dung = {"symbol": "BZ", "price": gia_tri, "updated_at": f"{ky}T08:35:33+07:00"}
    return muc_nhap("brent", ky, gia_tri, noi_dung)


def ty_gia_ssi(ky, gia_tri, chu_ngay=None):
    chu_ngay = chu_ngay or f"{ky[8:]}/{ky[5:7]}/{ky[:4]}"
    rates = [{"currency_name": "USD", "sell": gia_tri, "trading_date": chu_ngay}]
    return muc_nhap("usd_vnd", ky, gia_tri, {"data": {"rates": rates}}, "ssi")


def ty_gia_finhay(ky, gia_tri):
    return muc_nhap("usd_vnd", ky, gia_tri, {"date": ky, "price": gia_tri})


def bo_ba(cac_diem):
    return [(d.ky, d.gia_tri, d.nguon, d.trang_thai) for d in cac_diem]


# --- Sáu kiểm thử của kế hoạch ---


def test_nguon_bat_buoc_bien_mat_khoi_cau_hinh(kho):
    # tuần trước có 20 nguồn bắt buộc, tuần này còn 19 mà chủ app chưa đồng ý
    kho.bo_nguon_bat_buoc("vn_cpi_yoy")
    assert "vn_cpi_yoy" in kho.chay("ket-luan").lan_chay.thieu

def test_chay_hai_lan_trong_ngay_cho_cung_ket_luan(kho):
    a = kho.chay("tai", "su-kien", "ket-luan"); b = kho.chay("tai", "su-kien", "ket-luan")
    assert a.ket_luan == b.ket_luan == "KHÔNG ĐỔI" and b.so_dong_them == 0

def test_so_go_tay_bi_tu_choi(kho):
    muc = {"chuoi": "brent", "ky": "2026-12-24", "gia_tri": 80.0, "nguon": "finhay",
           "tra_ve": '{"symbol":"BZ","date":"2026-12-24","price":77.5}'}
    assert kho.nhap([muc]).ma_thoat == 1 and kho.doc("brent") == []

def test_bo_mot_tuan_thi_so_voi_lan_hoan_tat_gan_nhat(kho):
    kho.da_chay("2026-12-27"); kho.ngay("2027-01-10")
    lc = kho.chay("tai", "su-kien", "ket-luan").lan_chay
    assert lc.so_voi == "2026-12-27" and lc.khoang_trong == ["2027-01-03"]

def test_repo_cong_khai_thi_khong_lenh_nao_ghi(kho):
    kho.cong_khai()
    assert kho.chay("tai").ma_thoat == 2 and kho.tep_moi() == []

def test_loi_giua_chung_khong_de_lai_lan_chay_hoan_tat(kho):
    kho.lam_hong("su-kien")
    kho.chay("tai", "su-kien")
    assert kho.chay("kiem-lan-chay").ma_thoat == 1


# --- Khung: riêng tư, chỉ thêm, mã thoát ---


DU_BAO = {
    "id": "cpi-2026-12",
    "chuoi": "vn_cpi_yoy",
    "ky": "2026-12",
    "dieu_kien": ">",
    "nguong": 3.0,
    "xac_suat": 0.6,
    "xac_suat_nen": 0.5,
    "cach_tinh_nen": "tỷ lệ 24 tháng qua",
    "lan_cong_bo": "cpi-vn-2026-12",
    "the": None,
    "ngay_cong_bo": "2027-01-06",
}


def argv_cua(kho, lenh):
    """Mỗi lệnh ghi với tham số đúng, để chỉ còn lý do an toàn mới chặn được nó."""
    van_ban = kho.goc.parent / "van-ban.txt"
    van_ban.write_text(TRICH, "utf-8")
    return {
        "nhap": lambda: ["nhap", kho.ghi_tep_nhap([brent("2026-12-25", 77.5)])],
        "doi-chieu": lambda: ["doi-chieu", "ev-001", van_ban],
        "du-bao": lambda: ["du-bao", kho.ghi_tep_nhap([DU_BAO])],
    }.get(lenh, lambda: [lenh])()


LENH_GHI = ["an-toan", "tai", "nhap", "doi-chieu", "su-kien", "du-bao", "cham", "ket-luan"]


@pytest.mark.parametrize("lenh", LENH_GHI)
@pytest.mark.parametrize("repo", [{"private": False}, {}, OSError("mất mạng")], ids=repr)
def test_khong_chac_rieng_tu_thi_khong_de_lai_gi(kho, lenh, repo):
    kho.repo = repo
    argv = argv_cua(kho, lenh)
    nguyen = (kho.goc / "bangchung/ev-001.yaml").read_bytes()
    kq = kho.lenh(*argv)
    assert kq.ma_thoat == 2 and "Dừng, không ghi gì" in kq.chu
    assert kho.tep_moi() == [] and kho.mang.goi == []
    assert (kho.goc / "bangchung/ev-001.yaml").read_bytes() == nguyen


def test_repo_cong_khai_thi_van_thoat_2_du_cau_hinh_hong(kho):
    (kho.goc / "cauhinh/app.yaml").write_text("hỏng")
    kho.cong_khai()
    assert kho.lenh("tai").ma_thoat == 2


@pytest.mark.parametrize("lenh", LENH_GHI)
def test_hoi_dung_repo_sap_ghi_vao(kho, lenh):
    kho.lenh(*argv_cua(kho, lenh))
    assert kho.da_hoi_repo == [kho.goc]


def test_lenh_chi_doc_van_chay_khi_repo_cong_khai(kho):
    kho.da_chay(CHU_NHAT)
    kho.cong_khai()
    kho.da_hoi_repo.clear()
    truoc = {t: t.read_bytes() for t in kho.cac_tep() if t.is_file()}
    assert kho.lenh("can-nhap").ma_thoat == 0
    assert kho.lenh("kiem-lan-chay").ma_thoat == 0
    assert {t: t.read_bytes() for t in kho.cac_tep() if t.is_file()} == truoc
    assert kho.da_hoi_repo == []


@pytest.mark.parametrize("lenh", LENH_GHI)
def test_du_lieu_cu_bi_sua_thi_khong_lenh_nao_ghi(kho, lenh):
    kho.ghi_so("us_10y", ("2026-12-18", 4.5, "2026-12-20", "treasury", "nhan"))
    kho.commit()
    tep = kho.goc / "dulieu/us_10y.csv"
    tep.write_text(tep.read_text().replace("4.5", "4.4"))
    argv = argv_cua(kho, lenh)
    truoc = {t: t.read_bytes() for t in kho.cac_tep() if t.is_file()}
    kq = kho.lenh(*argv)
    assert kq.ma_thoat == 1 and "dulieu/us_10y.csv" in kq.chu
    assert {t: t.read_bytes() for t in kho.cac_tep() if t.is_file()} == truoc
    assert kho.mang.goi == []


def test_lan_sua_chu_app_da_dong_y_thi_chay_tiep(kho):
    kho.ghi_so("us_10y", ("2026-12-18", 4.5, "2026-12-20", "treasury", "nhan"))
    kho.commit()
    tep = kho.goc / "dulieu/us_10y.csv"
    tep.write_text(tep.read_text().replace("4.5", "4.4"))
    ma = kho.commit()
    assert kho.lenh("an-toan").ma_thoat == 1
    kho.ghi_app(da_dong_y_sua=[ma])
    kq = kho.lenh("an-toan")
    assert kq.ma_thoat == 0 and "riêng tư" in kq.chu


@pytest.mark.parametrize(
    "argv", [[], ["la"], ["--help"], ["tai", "thua"], ["nhap"], ["doi-chieu", "ev-001"]]
)
def test_go_sai_lenh_khong_bi_nham_voi_repo_cong_khai(kho, argv):
    kq = kho.lenh(*argv)
    assert kq.ma_thoat == 1 and kho.tep_moi() == []
    for lenh in [*LENH_GHI, "can-nhap", "kiem-lan-chay"]:
        assert lenh in kq.chu


def test_loi_bat_ngo_chi_in_mot_dong_va_khong_tinh_la_xong(kho):
    kho.chay("tai")
    kho.lam_hong("su-kien")
    kq = kho.lenh("su-kien")
    assert kq.ma_thoat == 1
    assert len(kq.chu.splitlines()) == 1 and "Traceback" not in kq.chu
    assert "su-kien" in kq.chu and "NotADirectoryError" in kq.chu
    assert kho.trang_thai().buoc == ["tai"]
    kq = kho.lenh("ket-luan")
    assert kq.ma_thoat == 1
    assert "buoc:su-kien" in kq.lan_chay.thieu and "buoc:tai" not in kq.lan_chay.thieu
    assert not kq.lan_chay.hoan_tat and kq.ket_luan == "CHƯA ĐỦ DỮ LIỆU"
    assert kho.lenh("kiem-lan-chay").ma_thoat == 1


def test_chay_lai_ma_hong_thi_khong_dung_ket_qua_buoi_sang(kho):
    sang = kho.da_chay(CHU_NHAT).lan_chay
    kho.lam_hong("su-kien")
    kho.lenh("su-kien")
    kq = kho.lenh("ket-luan")
    assert kq.ma_thoat == 1 and "không ghi đè" in kq.chu and "su-kien" in kq.chu
    assert "KHÔNG ĐỔI" not in kq.chu
    assert kq.lan_chay == sang


def test_tai_lai_ma_hong_thi_buoc_tai_buoi_sang_khong_con_tinh(kho):
    kho.da_chay(CHU_NHAT)
    (kho.goc / "cauhinh/chuoi/hong.yaml").write_text("ma: hong\n")
    kq = kho.lenh("tai")
    assert kq.ma_thoat == 1 and "hong.yaml" in kq.chu
    assert kho.trang_thai().buoc == []


@pytest.mark.parametrize(
    "luc, ngay",
    [
        ("2026-12-26T23:00:00+00:00", "2026-12-27"),
        ("2026-12-26T16:59:59+00:00", "2026-12-26"),
        ("2026-12-26T17:00:00+00:00", "2026-12-27"),
        ("2026-12-27T06:00:00+07:00", "2026-12-27"),
        ("2026-12-31T20:00:00-05:00", "2027-01-01"),
    ],
)
def test_ngay_theo_gio_viet_nam(luc, ngay):
    assert ngay_viet_nam(datetime.fromisoformat(luc)) == date.fromisoformat(ngay)


def ban_sao_chuong_trinh(kho, tmp_path, monkeypatch, rieng_tu):
    """Chép gói vào kho tạm và đặt lệnh `gh` giả, để chạy thật `python -m macrostudy`."""
    shutil.copytree(
        GOC_THAT / "macrostudy", kho.goc / "macrostudy", ignore=lambda *_: {"__pycache__"}
    )
    kho.git("remote", "add", "origin", "https://github.com/o/dung")
    thu_muc_lenh = tmp_path / "bin"
    thu_muc_lenh.mkdir()
    gh = thu_muc_lenh / "gh"
    tra_loi = json.dumps({"private": rieng_tu})
    gh.write_text(f'#!/bin/sh\n[ "$2" = repos/o/dung ] || exit 1\necho \'{tra_loi}\'\n')
    gh.chmod(0o755)
    monkeypatch.setenv("PATH", f"{thu_muc_lenh}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setenv("PYTHONDONTWRITEBYTECODE", "1")
    kho.da_co = kho.cac_tep()


def chay_that(kho, *argv, cwd=None):
    lenh = [sys.executable, "-m", "macrostudy", *argv]
    return subprocess.run(lenh, cwd=cwd or kho.goc, capture_output=True, encoding="utf-8")


def test_chay_that_khi_repo_cong_khai(kho, tmp_path, monkeypatch):
    ban_sao_chuong_trinh(kho, tmp_path, monkeypatch, rieng_tu=False)
    kq = chay_that(kho, "su-kien")
    assert (kq.returncode, kq.stdout, kq.stderr) == (
        2,
        "Repo đang công khai. Dừng, không ghi gì.\n",
        "",
    )
    assert kho.tep_moi() == []


def test_chay_that_ghi_vao_repo_cua_chuong_trinh(kho, tmp_path, monkeypatch):
    ban_sao_chuong_trinh(kho, tmp_path, monkeypatch, rieng_tu=True)
    # Thư mục hiện hành và GIT_DIR đều trỏ sang một repo khác.
    khac = tmp_path / "khac"
    subprocess.run(["git", "init", "-q", str(khac)], check=True)
    subprocess.run(
        ["git", "-C", str(khac), "remote", "add", "origin", "https://github.com/o/khac"], check=True
    )
    monkeypatch.setenv("GIT_DIR", str(khac / ".git"))
    monkeypatch.setenv("PYTHONPATH", str(kho.goc))
    kq = chay_that(kho, "su-kien", cwd=khac)
    assert (kq.returncode, kq.stderr) == (0, "")
    assert kho.tep_moi() == ["tam", "tam/dang-chay.json"]
    assert [t.name for t in khac.iterdir()] == [".git"]


# --- app.yaml ---


def test_app_yaml_that():
    ch = doc_cau_hinh(GOC_THAT / "cauhinh/app.yaml")
    assert ch.bat_buoc == [
        "vn_cpi_yoy", "vn_cpi_mom", "vn_xuat_khau", "vn_gdp_yoy", "vn_ls_tien_gui_12t", "usd_vnd",
        "vnindex", "brent", "us_cpi_yoy", "us_cpi_loi_yoy", "us_that_nghiep", "us_viec_lam",
        "us_ls_fed", "us_2y", "us_10y", "usd_index",
    ]  # fmt: skip
    assert ch.da_dong_y_bo == ch.da_dong_y_sua == []
    assert ch.so_ngay_sap_den_han == 60
    assert {ten: trang["dau_hieu"] for ten, trang in ch.trang_quet.items()} == {
        "federal_register": '"results"',
        "fed_fomc": "<rss",
        "van_ban_chinh_phu": "Trích yếu</th>",
    }
    assert {ten_may_chu(trang["url"]) for trang in ch.trang_quet.values()} == {
        "www.federalregister.gov", "www.federalreserve.gov", "vanban.chinhphu.vn",
    }  # fmt: skip


@pytest.mark.parametrize("khoa", APP)
def test_app_yaml_thieu_khoa_thi_bao_loi(kho, khoa):
    del kho.app[khoa]
    kho.ghi_app()
    kq = kho.lenh("tai")
    assert kq.ma_thoat == 1 and "app.yaml" in kq.chu and khoa in kq.chu
    assert kho.tep_moi() == []


TRANG = APP["trang_quet"]["fed_fomc"]


@pytest.mark.parametrize(
    "sua, noi_ve",
    [
        ({"bat_buoc": []}, "bat_buoc"),
        ({"bat_buoc": None}, "bat_buoc"),
        ({"bat_buoc": "us_10y"}, "bat_buoc"),
        ({"bat_buoc": ["us_10y", 5]}, "bat_buoc"),
        ({"bat_buoc": ["US 10Y"]}, "bat_buoc"),
        ({"da_dong_y_bo": None}, "da_dong_y_bo"),
        ({"da_dong_y_bo": [{"quet": "fed_fomc"}]}, "da_dong_y_bo"),
        ({"da_dong_y_bo": ["us_10y"]}, "us_10y"),
        ({"da_dong_y_bo": ["quet:fed_fomc"]}, "quet:fed_fomc"),
        ({"da_dong_y_sua": "x"}, "da_dong_y_sua"),
        ({"da_dong_y_sua": ["be73d00"]}, "da_dong_y_sua"),
        ({"da_dong_y_sua": [1234567]}, "da_dong_y_sua"),
        ({"so_ngay_sap_den_han": "60"}, "so_ngay_sap_den_han"),
        ({"so_ngay_sap_den_han": 0}, "so_ngay_sap_den_han"),
        ({"so_ngay_sap_den_han": True}, "so_ngay_sap_den_han"),
        ({"trang_quet": {}}, "trang_quet"),
        ({"trang_quet": None}, "trang_quet"),
        ({"trang_quet": ["fed_fomc"]}, "trang_quet"),
        ({"trang_quet": {"../fed": TRANG}}, "trang_quet"),
        ({"trang_quet": {"fed_fomc": TIN_FED}}, "fed_fomc"),
        ({"trang_quet": {"fed_fomc": {"url": TIN_FED}}}, "dau_hieu"),
        ({"trang_quet": {"fed_fomc": TRANG | {"dau_hieu": " "}}}, "dau_hieu"),
        ({"trang_quet": {"fed_fomc": TRANG | {"url": "vidu.gov"}}}, "url"),
        ({"trang_quet": {"fed_fomc": TRANG | {"la": 1}}}, "la"),
        ({"bat_buocc": ["us_2y"]}, "bat_buocc"),
    ],
)
def test_app_yaml_sai_thi_bao_loi(kho, sua, noi_ve):
    kho.ghi_app(**sua)
    kq = kho.lenh("tai")
    assert kq.ma_thoat == 1 and "app.yaml" in kq.chu and noi_ve in kq.chu
    assert kho.tep_moi() == []


def test_khong_co_app_yaml_thi_bao_loi(kho):
    (kho.goc / "cauhinh/app.yaml").unlink()
    kq = kho.lenh("tai")
    assert kq.ma_thoat == 1 and "app.yaml" in kq.chu and kho.tep_moi() == []


# --- tai ---


def test_tai_ghi_so_va_noi_con_thieu_gi(kho):
    kq = kho.lenh("tai")
    assert kq.ma_thoat == 0
    assert bo_ba(kho.doc("vn_cpi_yoy")) == [("2026-11", 3.1, "nso", "nhan")]
    assert {d.ngay_lay for d in kho.doc("us_10y")} == {CHU_NHAT}
    assert kho.doc("us_10y")[-1].ky == "2026-12-25"
    dc = kho.trang_thai()
    assert dc.buoc == ["tai"]
    assert dc.lay_duoc == ["us_10y", "us_2y", "usd_index", "vn_cpi_yoy", "quet:fed_fomc"]
    assert dc.thieu.keys() == {"brent", "usd_vnd"}
    assert "finhay" in dc.thieu["brent"] and "finhay, ssi" in dc.thieu["usd_vnd"]
    assert len(kq.dong("brent")) == 1 and "finhay" in kq.dong("brent")[0]
    assert f"thêm {kq.so_dong_them} dòng" in kq.chu.splitlines()[-1]
    assert (kho.goc / "tam/quet/fed_fomc.txt").read_text("utf-8") == "<rss>tin</rss>"


def test_nguon_hong_thi_dung_nguon_ke(kho):
    del kho.mang.trang[treasury.URL["us_10y"].format(nam=2026)]
    kq = kho.lenh("tai")
    assert {d.nguon for d in kho.doc("us_10y")} == {"fed"}
    assert "us_10y" in kho.trang_thai().lay_duoc
    assert "treasury" in kq.dong("us_10y")[0] and "503" in kq.dong("us_10y")[0]


def test_moi_nguon_deu_hong_thi_neu_het_ly_do(kho):
    del kho.mang.trang[treasury.URL["us_10y"].format(nam=2026)]
    kho.mang.trang[FED_TRAI_PHIEU] = "<html>lỗi</html>"
    kq = kho.lenh("tai")
    ly_do = kho.trang_thai().thieu["us_10y"]
    assert "treasury: máy chủ trả mã 503" in ly_do and "fed: " in ly_do and "trang lỗi" in ly_do
    assert ly_do in kq.chu and kq.ma_thoat == 0
    assert kho.doc("us_10y") == []


def test_nguon_nem_loi_la_khong_lam_hong_chuoi_khac(kho):
    kho.mang.trang[NSO] = KeyError("lạ")
    kq = kho.lenh("tai")
    assert kq.ma_thoat == 1
    dc = kho.trang_thai()
    assert "KeyError" in dc.thieu["vn_cpi_yoy"] and "us_10y" in dc.lay_duoc
    assert dc.buoc == ["tai"]


def test_tep_so_lieu_hong_khong_lam_hong_chuoi_khac(kho):
    (kho.goc / "dulieu").mkdir()
    (kho.goc / "dulieu/us_10y.csv").write_text("hỏng\n")
    kq = kho.lenh("tai")
    assert kq.ma_thoat == 1
    dc = kho.trang_thai()
    assert "us_10y.csv" in dc.thieu["us_10y"] and "us_2y" in dc.lay_duoc


def test_moi_dia_chi_chi_tai_mot_lan(kho):
    kho.lenh("tai")
    cac_url = [url for url, _ in kho.mang.goi]
    assert len(cac_url) == len(set(cac_url)) and FED_TRAI_PHIEU not in cac_url
    kho.mang.goi.clear()
    del kho.mang.trang[treasury.URL["us_10y"].format(nam=2026)]
    del kho.mang.trang[FED_TRAI_PHIEU]
    kho.lenh("tai")
    cac_url = [url for url, _ in kho.mang.goi]
    assert len(cac_url) == len(set(cac_url)) and FED_TRAI_PHIEU in cac_url


def test_bon_chuoi_bls_chung_dia_chi_khong_lay_nham_cua_nhau(kho):
    so = {"us_cpi_yoy": 110, "us_cpi_loi_yoy": 120, "us_that_nghiep": 4.6, "us_viec_lam": 159500}
    ma_bls = {bls._CHUOI[ma]: (ma, gia_tri) for ma, gia_tri in so.items()}
    truoc = {"us_viec_lam": ("2026", "M10", 159400)}

    def tra_loi(json_gui):
        [goi] = json_gui["seriesid"]
        ma, gia_tri = ma_bls[goi]
        nam, thang, cu = truoc.get(ma, ("2025", "M11", 100))
        dong = [
            {"year": "2026", "period": "M11", "value": str(gia_tri)},
            {"year": nam, "period": thang, "value": str(cu)},
        ]
        chuoi_so = [{"seriesID": goi, "data": dong}]
        return json.dumps({"status": "REQUEST_SUCCEEDED", "Results": {"series": chuoi_so}})

    kho.mang.trang[bls.URL["us_cpi_yoy"]] = tra_loi
    for ma in so:
        kho.ghi_mo_ta(mo_ta(ma, tan_suat="thang", quyen={"bls": "luu"}, buoc_bat_thuong=500))
    kho.lenh("tai")
    assert {ma: kho.doc(ma)[-1].gia_tri for ma in so} == {
        "us_cpi_yoy": 10.0, "us_cpi_loi_yoy": 20.0, "us_that_nghiep": 4.6, "us_viec_lam": 100.0,
    }  # fmt: skip


def test_nguon_cong_khai_chua_co_cach_doc_thi_noi_ro(kho):
    kho.ghi_mo_ta(
        mo_ta("vn_gdp_yoy", tan_suat="quy", quyen={"nso": "luu", "finhay": "chua_ro"},
              lay_qua={"finhay": LAY_CPI})
    )  # fmt: skip
    kq = kho.lenh("tai")
    assert kq.ma_thoat == 0
    assert "nso: chương trình chưa có cách đọc chuỗi này" in kho.trang_thai().thieu["vn_gdp_yoy"]


def test_ky_chua_ket_thuc_bi_bo_rieng_cac_ky_khac_van_ghi(kho):
    def tra_loi(json_gui):
        dong = [{"year": "2026", "period": f"M{t}", "value": f"4.{t}"} for t in (12, 11, 10)]
        chuoi_so = [{"seriesID": json_gui["seriesid"][0], "data": dong}]
        return json.dumps({"status": "REQUEST_SUCCEEDED", "Results": {"series": chuoi_so}})

    kho.mang.trang[bls.URL["us_that_nghiep"]] = tra_loi
    kho.ghi_mo_ta(mo_ta("us_that_nghiep", tan_suat="thang", quyen={"bls": "luu"}))
    kho.ngay("2026-12-31")
    kq = kho.lenh("tai")
    assert [d.ky for d in kho.doc("us_that_nghiep")] == ["2026-10", "2026-11"]
    assert "us_that_nghiep" in kho.trang_thai().lay_duoc
    assert kq.dong("kỳ 2026-12 chưa kết thúc, đây là số tạm")
    kho.ngay("2027-01-01")
    kho.lenh("tai")
    assert kho.doc("us_that_nghiep")[-1].ky == "2026-12"


def test_chi_co_so_tam_thi_la_thieu(kho):
    kho.mang.trang |= trang_cpi(thang=12)
    kq = kho.lenh("tai")
    assert "kỳ 2026-12 chưa kết thúc, đây là số tạm" in kho.trang_thai().thieu["vn_cpi_yoy"]
    assert kho.doc("vn_cpi_yoy") == [] and kq.ma_thoat == 0


NHAY = {"2026-12-23": (4.2, 4.5), "2026-12-24": (4.2, 6.0)}


def test_so_bat_thuong_duoc_nguon_cong_khai_ke_tiep_xac_nhan(kho):
    kho.mang.trang |= trang_treasury(NHAY)
    kho.mang.trang |= trang_fed_trai_phieu({"2026-12-24": (4.2, 6.01)})
    kho.lenh("tai")
    assert "us_10y" in kho.trang_thai().lay_duoc
    assert bo_ba(kho.doc("us_10y")) == [
        ("2026-12-23", 4.5, "treasury", "nhan"),
        ("2026-12-24", 6.0, "treasury", "cho_xac_nhan"),
        ("2026-12-24", 6.01, "fed", "nhan"),
        ("2026-12-24", 6.0, "treasury", "nhan"),
    ]
    assert kho.lenh("tai").so_dong_them == 0


@pytest.mark.parametrize("so_fed", [4.5, 7.0], ids=["binh_thuong", "cung_bat_thuong"])
def test_hai_nguon_lech_nhau_thi_bao_thieu_va_neu_hai_so(kho, so_fed):
    kho.mang.trang |= trang_treasury(NHAY)
    kho.mang.trang |= trang_fed_trai_phieu({"2026-12-24": (4.2, so_fed)})
    kq = kho.chay("tai", "su-kien", "ket-luan")
    ly_do = kho.trang_thai().thieu["us_10y"]
    assert ly_do.startswith("số bất thường, chờ nguồn thứ hai")
    assert "treasury ghi 6" in ly_do and f"fed ghi {so_fed:g}".replace(".", ",") in ly_do
    assert kq.ket_luan == "CHƯA ĐỦ DỮ LIỆU"


def test_nguon_ke_chi_co_ky_cu_thi_so_bat_thuong_van_cho(kho):
    kho.mang.trang |= trang_treasury(NHAY) | trang_fed_trai_phieu({"2026-12-23": (4.2, 4.5)})
    kho.lenh("tai")
    ly_do = kho.trang_thai().thieu["us_10y"]
    assert ly_do.startswith("số bất thường, chờ nguồn thứ hai") and "6" in ly_do and "4,5" in ly_do


def test_so_la_cua_ket_noi_tuan_truoc_khong_lam_thieu_so_cong_khai(kho):
    kho.ghi_so("vn_cpi_yoy", ("2026-10", 3.2, "2026-11-08", "nso", "nhan"))
    kho.ghi_so("vn_cpi_yoy", ("2026-11", 9.0, "2026-12-20", "finhay", "cho_xac_nhan"))
    kho.lenh("tai")
    assert "vn_cpi_yoy" in kho.trang_thai().lay_duoc


@pytest.mark.parametrize("ngay_lay", [CHU_NHAT, "2026-12-26"], ids=["sang_nay", "hom_qua"])
def test_so_bat_thuong_trong_kho_van_cho_khi_nguon_dau_hong(kho, ngay_lay):
    """Nguồn dự phòng chỉ có kỳ cũ thì chưa xác nhận được gì, dù lần này không ai đưa số lạ."""
    kho.ghi_so("us_10y", ("2026-12-24", 4.5, ngay_lay, "treasury", "nhan"))
    kho.ghi_so("us_10y", ("2026-12-25", 6.0, ngay_lay, "treasury", "cho_xac_nhan"))
    del kho.mang.trang[treasury.URL["us_10y"].format(nam=2026)]
    kho.mang.trang |= trang_fed_trai_phieu({"2026-12-24": (4.2, 4.5)})
    kq = kho.chay("tai", "su-kien", "ket-luan")
    ly_do = kq.lan_chay.thieu["us_10y"]
    assert ly_do.startswith("số bất thường, chờ nguồn thứ hai") and "2026-12-25 là 6" in ly_do
    assert "503" in ly_do and kq.ket_luan == "CHƯA ĐỦ DỮ LIỆU"
    # Nguồn dự phòng có kỳ mới hơn số lạ thì số lạ không còn chặn chuỗi nữa.
    kho.mang.trang |= trang_fed_trai_phieu({n: (4.2, 4.5) for n in ("2026-12-24", "2026-12-26")})
    kho.lenh("tai")
    assert "us_10y" in kho.trang_thai().lay_duoc


def test_so_vo_ly_khong_ghi_va_tinh_la_thieu(kho):
    kho.mang.trang |= trang_treasury({"2026-12-23": (4.2, 4.5), "2026-12-24": (4.2, 450)})
    del kho.mang.trang[FED_TRAI_PHIEU]
    kq = kho.lenh("tai")
    assert kq.ma_thoat == 1
    assert "số vô lý" in kho.trang_thai().thieu["us_10y"] and "450" in kq.chu
    assert [d.ky for d in kho.doc("us_10y")] == ["2026-12-23"]


def test_so_vo_ly_o_nguon_dau_thi_dung_nguon_ke(kho):
    kho.mang.trang |= trang_treasury({"2026-12-24": (4.2, 450)})
    kq = kho.lenh("tai")
    assert "us_10y" in kho.trang_thai().lay_duoc and "số vô lý" in kq.dong("us_10y")[0]
    assert {d.nguon for d in kho.doc("us_10y")} == {"fed"} and kq.ma_thoat == 1


def test_so_sua_lai_trong_cung_ky_khong_so_voi_chinh_ky_do(kho):
    """Số cộng dồn được sửa giảm nhẹ: so với kỳ trước thì vẫn tăng, nên không bất thường."""
    kho.ghi_mo_ta(mo_ta("us_10y", kieu="cong_don", quyen={"treasury": "luu"}))
    kho.mang.trang |= trang_treasury({"2026-12-23": (4.2, 4.5), "2026-12-24": (4.2, 5.0)})
    kho.lenh("tai")
    kho.mang.trang |= trang_treasury({"2026-12-23": (4.2, 4.5), "2026-12-24": (4.2, 4.9)})
    assert kho.lenh("tai").so_dong_them == 1
    assert bo_ba(kho.doc("us_10y"))[-1] == ("2026-12-24", 4.9, "treasury", "nhan")


def test_nguon_quay_lai_so_cu_thi_kho_cung_quay_lai(kho):
    for so in (4.5, 4.6, 4.5):
        kho.mang.trang |= trang_treasury({"2026-12-24": (4.2, so)})
        kho.lenh("tai")
    assert [d.gia_tri for d in kho.doc("us_10y")] == [4.5, 4.6, 4.5]


def test_nguon_cong_khai_chi_duoc_trich_thi_chi_ghi_ky_moi_nhat(kho):
    kho.ghi_mo_ta(mo_ta("us_10y", quyen={"treasury": "chi_trich"}, cao=20))
    kho.lenh("tai")
    assert [d.ky for d in kho.doc("us_10y")] == ["2026-12-25"]
    assert "us_10y" in kho.trang_thai().lay_duoc


def test_nguon_chi_xem_thi_khong_ghi_khong_in_so(kho):
    kho.ghi_mo_ta(mo_ta("us_10y", quyen={"treasury": "chi_xem"}, cao=20))
    kq = kho.lenh("tai")
    assert kho.doc("us_10y") == [] and "us_10y" in kho.trang_thai().thieu
    assert "4,5" not in "".join(kq.dong("us_10y")) and kq.ma_thoat == 0


def test_trang_quet_loi_thi_khong_ra_khong_doi(kho):
    kho.lenh("tai")
    del kho.mang.trang[TIN_FED]
    kq = kho.chay("tai", "su-kien", "ket-luan")
    assert "503" in kq.lan_chay.thieu["quet:fed_fomc"]
    assert kq.ket_luan == "CHƯA ĐỦ DỮ LIỆU"
    # Bản tải lần trước mà còn đó thì phiên sẽ đọc nhầm là của hôm nay.
    assert not (kho.goc / "tam/quet/fed_fomc.txt").exists()


def test_trang_quet_nem_loi_la_khong_lam_hong_trang_khac(kho):
    hong = {"url": "https://vidu.gov/a", "dau_hieu": "a"}
    kho.ghi_app(trang_quet={"hong": hong} | APP["trang_quet"])
    kho.mang.trang["https://vidu.gov/a"] = KeyError("lạ")
    kq = kho.lenh("tai")
    dc = kho.trang_thai()
    assert kq.ma_thoat == 1 and "KeyError" in dc.thieu["quet:hong"]
    assert "quet:fed_fomc" in dc.lay_duoc and dc.buoc == ["tai"]


def test_so_qua_cu_duoc_nhac_ngay_khi_tai(kho):
    kho.ngay("2027-02-01")
    kq = kho.lenh("tai")
    assert "đáng lẽ đã có kỳ 2026-12" in kq.dong("vn_cpi_yoy")[0]


# --- can-nhap ---


def test_can_nhap_in_du_cach_goi(kho):
    kho.lenh("tai")
    truoc = kho.tep_moi()
    kq = kho.lenh("can-nhap")
    assert kq.ma_thoat == 0 and kho.tep_moi() == truoc
    [dong] = kq.dong("brent")
    for chu in ("finhay", "get_commodity_quote", '{"symbol": "BZ"}', "2026-12-24", "price"):
        assert chu in dong
    finhay, ssi = kq.dong("usd_vnd")
    assert "get_forex_quote" in finhay and "list_foreign_currency" in ssi and "dự phòng" in ssi
    assert '{"currency_name": "USD"}' in ssi
    assert not kq.dong("vn_cpi_yoy") and not kq.dong("us_10y")


def test_can_nhap_doi_ngay_yaml_thanh_chu(kho):
    tham_so = {"tu": date(2026, 12, 1), "cac_ngay": [date(2026, 12, 2)], "sau": {"den": "Đủ"}}
    kho.ghi_mo_ta(mo_ta("brent", lay_qua={"finhay": LAY_BRENT | {"tham_so": tham_so}}))
    kho.lenh("tai")
    [dong] = kho.lenh("can-nhap").dong("brent")
    assert '{"tu": "2026-12-01", "cac_ngay": ["2026-12-02"], "sau": {"den": "Đủ"}}' in dong


def test_can_nhap_neu_ly_do_va_chuoi_het_duong(kho):
    del kho.mang.trang[NSO]
    del kho.mang.trang[FED_USD]
    kho.lenh("tai")
    kq = kho.lenh("can-nhap")
    [cpi] = kq.dong("vn_cpi_yoy")
    assert "503" in cpi and "2026-11" in cpi and '{"code": "vn-cpi-yoy"}' in cpi
    [usd] = kq.dong("usd_index")
    assert "không còn nguồn nào" in usd and "503" in usd


def test_can_nhap_goi_y_ca_chuoi_da_tai_nhung_qua_cu(kho):
    kho.ngay("2027-02-01")
    kho.lenh("tai")
    assert "vn_cpi_yoy" in kho.trang_thai().lay_duoc
    [dong] = kho.lenh("can-nhap").dong("vn_cpi_yoy")
    assert "get_macro_indicator" in dong
    assert "đang có kỳ 2026-11, đáng lẽ đã có kỳ 2026-12" in dong


def test_can_nhap_khong_bao_hoi_lai_nguon_vua_dua_so_bat_thuong(kho):
    kho.ghi_so("brent", ("2026-12-18", 77.0, "2026-12-20", "finhay", "nhan"))
    kho.ghi_so("usd_vnd", ("2026-12-18", 26000, "2026-12-20", "finhay", "nhan"))
    kho.lenh("tai")
    kho.nhap([brent("2026-12-25", 95.0), ty_gia_finhay("2026-12-25", 27000)])
    kq = kho.lenh("can-nhap")
    [dau] = kq.dong("brent")
    assert "không còn nguồn nào" in dau and "số bất thường" in dau and "95" in dau
    [ty_gia] = kq.dong("usd_vnd")
    assert "list_foreign_currency" in ty_gia and "số bất thường" in ty_gia


def test_so_bat_thuong_tu_tuan_truoc_thi_van_hoi_lai_nguon_do(kho):
    kho.ghi_so("brent", ("2026-12-11", 77.0, "2026-12-13", "finhay", "nhan"))
    kho.ghi_so("brent", ("2026-12-18", 95.0, "2026-12-20", "finhay", "cho_xac_nhan"))
    kho.lenh("tai")
    assert "get_commodity_quote" in kho.lenh("can-nhap").dong("brent")[0]


def test_can_nhap_khong_doi_nguon_hom_nay_da_ghi_ky_cu(kho):
    """Mỗi ngày nguồn đó chỉ được ghi một kỳ, nên hỏi lại thì phiên sẽ đi vòng mãi."""
    del kho.mang.trang[NSO]
    kho.ghi_so("vn_cpi_yoy", ("2026-09", 3.4, CHU_NHAT, "finhay", "nhan"))
    kho.ghi_so("usd_vnd", ("2026-12-17", 26000, CHU_NHAT, "finhay", "nhan"))
    kho.lenh("tai")
    kq = kho.lenh("can-nhap")
    [cpi] = kq.dong("vn_cpi_yoy")
    assert "không còn nguồn nào" in cpi and "get_macro_indicator" not in cpi
    assert "finhay" in cpi and "2026-09" in cpi and "để thiếu, lấy lại vào ngày khác" in cpi
    [ty_gia] = kq.dong("usd_vnd")
    assert "list_foreign_currency" in ty_gia and "dự phòng" not in ty_gia


def test_can_nhap_van_hoi_nguon_sang_nay_da_ghi_ky_dung(kho):
    """Chạy lại tai thì trạng thái bắt đầu lại, phải nhập lại mới tính là đã lấy."""
    kho.lenh("tai")
    kho.nhap([brent("2026-12-24", 77.5)])
    kho.lenh("tai")
    assert "get_commodity_quote" in kho.lenh("can-nhap").dong("brent")[0]


def test_can_nhap_khi_da_du(kho):
    kho.ghi_so("brent", ("2026-12-24", 77.0, "2026-12-24", "finhay", "nhan"))
    kho.lenh("tai")
    kho.nhap([brent("2026-12-25", 77.5), ty_gia_finhay("2026-12-25", 26000)])
    kq = kho.lenh("can-nhap")
    assert kq.ma_thoat == 0 and "Không còn chuỗi nào" in kq.chu


def test_can_nhap_khi_chua_tai_thi_nhac_tai_truoc(kho):
    kho.da_chay("2026-12-20")
    kho.ngay(CHU_NHAT)
    kq = kho.lenh("can-nhap")
    assert kq.ma_thoat == 1 and "tai" in kq.chu and "brent" not in kq.chu


# --- nhap ---


def test_nhap_so_dung(kho):
    kho.lenh("tai")
    kq = kho.nhap([brent("2026-12-24", 77.5)])
    assert kq.ma_thoat == 0
    assert kho.doc("brent") == [Diem("2026-12-24", 77.5, CHU_NHAT, "finhay", "nhan")]
    dc = kho.trang_thai()
    assert "brent" in dc.lay_duoc and "brent" not in dc.thieu
    [dong] = kq.dong("brent")
    assert "77,5" in dong and "2026-12-24" in dong


THANG = {"tan_suat": "thang"}


def nhap_theo_cach(kho, cach, tra_ve, ky, gia_tri, nguon="finhay", **mo_ta_them):
    """Chuỗi `thu` lấy qua `cach`. Trả True khi số được nhận vào kho.

    Hạn công bố rất dài, để kỳ cũ bị từ chối chỉ vì không tìm thấy số chứ không vì quá cũ.
    """
    kho.ghi_mo_ta(
        mo_ta("thu", quyen={nguon: "chua_ro"}, thap=-1000, cao=50000, buoc_bat_thuong=1000,
              tre_cong_bo_ngay=365, lay_qua={nguon: qua("x", **cach)}, **mo_ta_them)
    )  # fmt: skip
    kq = kho.nhap([muc_nhap("thu", ky, gia_tri, tra_ve, nguon)])
    da_nhan = bo_ba(kho.doc("thu")) == [(ky, gia_tri, nguon, "nhan")]
    assert kq.ma_thoat == (0 if da_nhan else 1)
    assert da_nhan or kho.doc("thu") == []
    return da_nhan


LAI_SUAT = {
    "data": {
        "rates": [
            {
                "update_date": "12/24/2026 00:00:00",
                "interests": [
                    {"interest_term": "6", "value": 8.8},
                    {"interest_term": "12", "value": 9.9, "old_value": 9.7},
                ],
            },
            {
                "update_date": "12/17/2026 00:00:00",
                "interests": [{"interest_term": "12", "value": 9.5}],
            },
        ]
    }
}
CACH_LAI_SUAT = {"truong": "value", "loc": {"interest_term": "12"}, "dang_ngay": "%m/%d/%Y"}
CAC_TY_GIA = [
    ("X_VND-USD", 11111.0, 11000.0, "24/12/2026"),
    ("X_VND-EUR", 22222.0, 22000.0, "24/12/2026"),
    ("X_VND-USD", 10999.0, 10900.0, "23/12/2026"),
]
TY_GIA = {
    "data": {
        "rates": [
            dict(zip(("currency_name", "sell", "buy", "trading_date"), dong, strict=True))
            for dong in CAC_TY_GIA
        ]
    }
}
CACH_TY_GIA = {"truong": "sell", "loc": {"currency_name": "X_VND-USD"}, "dang_ngay": "%d/%m/%Y"}
VI_MO = {"series": [{"period": "2026-10", "value": 1.11}, {"period": "2026-11", "value": 1.23}]}


@pytest.mark.parametrize(
    "ky, gia_tri, nhan",
    [
        ("2026-11", 1.23, True),
        ("2026-10", 1.11, True),
        ("2026-11", 1.11, False),
        ("2026-09", 1.11, False),
    ],
)
def test_nhap_dang_vi_mo_dung_so_cua_dung_thang(kho, ky, gia_tri, nhan):
    assert nhap_theo_cach(kho, {"truong": "value"}, VI_MO, ky, gia_tri, **THANG) is nhan


@pytest.mark.parametrize(
    "ky, gia_tri, nhan",
    [
        ("2026-12-24", 9.9, True),
        ("2026-12-17", 9.5, True),
        ("2026-12-24", 8.8, False),  # kỳ hạn 6 tháng
        ("2026-12-24", 9.7, False),  # trường khác
        ("2026-12-24", 9.5, False),  # số của tuần trước
        ("2026-12-23", 9.9, False),
    ],
)
def test_nhap_ssi_kieu_thang_truoc_ngay_sau(kho, ky, gia_tri, nhan):
    assert nhap_theo_cach(kho, CACH_LAI_SUAT, LAI_SUAT, ky, gia_tri, "ssi") is nhan


@pytest.mark.parametrize(
    "ky, gia_tri, nhan",
    [
        ("2026-12-24", 11111.0, True),
        ("2026-12-24", 11111, True),
        ("2026-12-23", 10999.0, True),
        ("2026-12-24", 11000.0, False),
        ("2026-12-24", 22222.0, False),
        ("2026-12-24", 10999.0, False),
    ],
)
def test_nhap_ssi_kieu_ngay_truoc_thang_sau(kho, ky, gia_tri, nhan):
    assert nhap_theo_cach(kho, CACH_TY_GIA, TY_GIA, ky, gia_tri, "ssi") is nhan


@pytest.mark.parametrize(
    "dang_ngay, ky", [("%d/%m/%Y", "2026-12-05"), ("%m/%d/%Y", "2026-05-12")]
)
def test_ngay_doc_duoc_hai_cach_thi_theo_khuon_da_khai(kho, dang_ngay, ky):
    cach, tra_ve = {"dang_ngay": dang_ngay}, {"d": "05/12/2026", "v": 1.5}
    ngay_thang_dao = {"2026-12-05": "2026-05-12", "2026-05-12": "2026-12-05"}[ky]
    assert not nhap_theo_cach(kho, cach, tra_ve, ngay_thang_dao, 1.5)
    assert nhap_theo_cach(kho, cach, tra_ve, ky, 1.5)


@pytest.mark.parametrize("tra_ve", [{"d": "05/12/2026", "v": 1.5}, {"d": "24/12/2026", "v": 1.5}])
def test_khong_khai_dang_ngay_thi_khong_doan(kho, tra_ve):
    ky = "2026-12-05" if "05" in tra_ve["d"] else "2026-12-24"
    assert not nhap_theo_cach(kho, {}, tra_ve, ky, 1.5)


@pytest.mark.parametrize(
    "tan_suat, dang_ngay, chu_ngay, ky",
    [
        ("thang", "%d/%m/%Y", "30/11/2026", "2026-11"),
        ("thang", "%m/%Y", "11/2026", "2026-11"),
        ("quy", "%d/%m/%Y", "30/09/2026 00:00", "2026-Q3"),
        ("nam", "%d/%m/%Y", "31/12/2025", "2025"),
        ("ngay", "%d %b %Y", "24 Dec 2026 08:00", "2026-12-24"),
        ("ngay", "%Y%m%d", "20261224T080000", "2026-12-24"),
    ],
)
def test_doi_ngay_ve_ky_theo_tan_suat(kho, tan_suat, dang_ngay, chu_ngay, ky):
    tra_ve = {"d": chu_ngay, "v": 1.5}
    assert nhap_theo_cach(kho, {"dang_ngay": dang_ngay}, tra_ve, ky, 1.5, tan_suat=tan_suat)


@pytest.mark.parametrize(
    "tan_suat, ky, tra_ve, nhan",
    [
        ("ngay", "2026-12-24", {"t": "2026-12-24", "v": 1.5}, True),
        ("ngay", "2026-12-24", {"t": "2026-12-24T23:59:00Z", "v": 1.5}, True),
        ("ngay", "2026-12-24", {"t": "2026-12-24 08:00", "v": 1.5}, True),
        ("ngay", "2026-12-24", {"t": "2026-12-241", "v": 1.5}, False),
        ("ngay", "2026-12-24", {"t": "trước 2026-12-24", "v": 1.5}, False),
        ("thang", "2026-11", {"t": "2026-11-30", "v": 1.5}, True),
        ("thang", "2026-11", {"t": "2026-11-30T00:00:00", "v": 1.5}, True),
        # Ngày công bố nằm ở tháng sau không làm số của tháng 10 thành số tháng 11.
        ("thang", "2026-11", {"period": "2026-10", "updated_at": "2026-11-06", "v": 1.5}, False),
        ("thang", "2026-11", {"d": "2026-10-31", "luc": "2026-11-06T09:00", "v": 1.5}, False),
        ("quy", "2026-Q3", {"t": "2026-Q3", "v": 1.5}, True),
        ("quy", "2026-Q3", {"t": "2026-09-30", "v": 1.5}, False),
        ("nam", "2025", {"t": "2025", "v": 1.5}, True),
        ("nam", "2025", {"t": "2025-06-01", "v": 1.5}, False),
    ],
)
def test_khop_ky_khi_khong_khai_dang_ngay(kho, tan_suat, ky, tra_ve, nhan):
    assert nhap_theo_cach(kho, {}, tra_ve, ky, 1.5, tan_suat=tan_suat) is nhan


# Ngày 23/12/2026 (hoặc một kỳ khác) ở những kiểu viết hay gặp, dưới một tên không gợi gì.
NGAY_KHAC = [
    1797984000, 1797984000000, "1797984000", 20261223, "20261223", "202610", "2026M10",
    "23 Dec 2026", "Dec 23, 2026", "23-Dec-26", "December 2026", "Oct 2026", "T10/2026",
    "Tháng 10/2026", "tháng 10 năm 2026", "Quý 3/2026", "Ngày 23/12/2026", "23/12", "23/12/26",
    " 2026-12-23", "2026-12-23Z", "2026-12-23+07:00", unicodedata.normalize("NFD", "Quý 3/2026"),
]  # fmt: skip
TEN_NGAY = [
    "d", "t", "date", "time", "period", "month", "ky", "ngay", "tradingDate", "update_date",
    "updated_at", "openTime", "Timestamp",
]  # fmt: skip


@pytest.mark.parametrize(
    "tra_ve, nhan",
    [
        ({"d": "2026-12-24", "gia": {"mua": {"v": 1.5}}}, True),
        ({"d": "2026-12-24", "gia": [[{"v": 1.5}]]}, True),
        ([{"d": "2026-12-24", "v": 1.5}], True),
        # Object con mang ngày riêng thì số trong đó là của ngày đó.
        ({"d": "2026-12-24", "cu": {"d": "2026-12-23", "v": 1.5}}, False),
        ({"d": "2026-12-24", "cu": {"d": "23/12/2026", "v": 1.5}}, False),
        ({"d": "2026-12-24", "cu": {"d": "2026-11", "gia": {"v": 1.5}}}, False),
        ({"d": "2026-12-24", "nay": {"d": "2026-12-24T01:00", "v": 1.5}}, True),
        *(({"d": "2026-12-24", "cu": [{"x": ngay, "v": 1.5}]}, False) for ngay in NGAY_KHAC),
        *(({"d": "2026-12-24", "cu": {str(ngay): {"v": 1.5}}}, False) for ngay in NGAY_KHAC),
        *(({"d": "2026-12-24", "cu": {str(ngay): 1.5}}, False) for ngay in NGAY_KHAC),
        *(({"d": "2026-12-24", "cu": {ten: "hôm qua", "v": 1.5}}, False) for ten in TEN_NGAY),
        ({"d": "2026-12-24", "cu": {"date": None, "v": 1.5}}, False),
        ({"d": "2026-12-24", "cu": {"month": 11, "v": 1.5}}, False),
        ({"d": "2026-12-24", "cu": {"gia": {"2026-12-23": {"v": 1.5}}}}, False),
        # Giờ Unix chỉ được tính là cùng ngày khi giờ UTC và giờ Việt Nam ra cùng một ngày.
        ({"d": "2026-12-24", "nay": {"time": 1798070400, "v": 1.5}}, True),
        ({"d": "2026-12-24", "nay": {"time": "1798070400000", "v": 1.5}}, True),
        ({"d": "2026-12-24", "cu": {"time": 1798054200, "v": 1.5}}, False),
        ({"d": "2026-12-24", "cu": {"time": 1798131600, "v": 1.5}}, False),
        ({"d": "2026-12-24", "nay": {"2026-12-24": {"v": 1.5}}}, True),
        # Những thứ không phải ngày thì không được chặn số đúng.
        ({"d": "2026-12-24", "nay": {"volume": 1234567890, "v": 1.5}}, True),
        ({"d": "2026-12-24", "nay": {"totalValue": 9876543210000, "v": 1.5}}, True),
        ({"d": "2026-12-24", "nay": {"ten": "Marketing 1", "day_change": 2, "v": 1.5}}, True),
        ({"d": "2026-12-24", "nay": {"ky_han": "12", "gia_cu": 2026, "v": 1.5}}, True),
        # Kỳ và số ở hai nhánh khác nhau.
        ({"dau": {"d": "2026-12-24"}, "than": {"v": 1.5}}, False),
        ({"v": 1.5, "dau": {"d": "2026-12-24"}}, False),
        ({"d": "2026-12-24", "v": [1.5]}, False),
        ({"d": "2026-12-24", "v": "1.5"}, False),
        ({"d": "2026-12-24", "v": 1.50001}, False),
        ({"d": "2026-12-24"}, False),
        ([], False),
        (1.5, False),
    ],
)
def test_so_phai_nam_cung_cho_voi_ky(kho, tra_ve, nhan):
    assert nhap_theo_cach(kho, {}, tra_ve, "2026-12-24", 1.5) is nhan


@pytest.mark.parametrize("ngay", ["T10/2026", "Tháng 10/2026", "Oct 2026", "2026M10", 1793404800])
def test_so_cua_thang_khac_trong_object_con(kho, ngay):
    tra_ve = {"updated_at": "2026-11-06T09:00:00", "series": [{"period": ngay, "value": 5.09}]}
    assert not nhap_theo_cach(kho, {"truong": "value"}, tra_ve, "2026-11", 5.09, **THANG)


def test_truong_chua_so_khong_bi_hieu_la_ngay(kho):
    """Có khai `truong` thì trường đó là con số, dù tên hay giá trị trông như một mốc giờ."""
    for ten, so in (("month", 0.2), ("tong", 1234567890)):
        tra_ve = {"period": "2026-11", "muc": {ten: so}}
        cach = {"truong": ten}
        kho.ghi_mo_ta(mo_ta(ten, cao=10**10, lay_qua={"finhay": qua("x", **cach)}, **THANG))
        assert kho.nhap([muc_nhap(ten, "2026-11", so, tra_ve)]).ma_thoat == 0


def test_true_khong_phai_la_so_mot(kho):
    assert not nhap_theo_cach(kho, {}, {"d": "2026-12-24", "v": True}, "2026-12-24", 1.0)


@pytest.mark.parametrize(
    "sua, noi_ve",
    [
        ({"chuoi": "la"}, "la"),
        ({"chuoi": ["brent"]}, "chuoi"),
        ({"nguon": "ssi"}, "ssi"),
        ({"tra_ve": "giá là 77.5 ngày 2026-12-24"}, "JSON"),
        ({"tra_ve": {"date": "2026-12-24", "price": 77.5}}, "tra_ve"),
        ({"tra_ve": "[" * 100_000}, "JSON"),
        ({"tra_ve": '{"a":' * 5_000 + "1" + "}" * 5_000}, "JSON"),
        ({"gia_tri": "77.5"}, "gia_tri"),
        ({"gia_tri": True}, "gia_tri"),
        ({"gia_tri": None}, "gia_tri"),
        ({"ky": "2026-12"}, "2026-12"),
        ({"ky": "2026-12-32"}, "2026-12-32"),
        ({"ky": 20261224}, "ky"),
        ({"ngay_lay": "2026-12-20"}, "ngay_lay"),
        ({"trang_thai": "nhan"}, "trang_thai"),
    ],
)
def test_muc_sai_bi_tu_choi_muc_dung_van_nhan(kho, sua, noi_ve):
    kq = kho.nhap([brent("2026-12-24", 77.5) | sua, ty_gia_finhay("2026-12-24", 26000)])
    assert kq.ma_thoat == 1
    [dong] = kq.dong("TỪ CHỐI")
    assert "Mục 1" in dong and noi_ve in dong
    assert kho.doc("brent") == [] and len(kho.doc("usd_vnd")) == 1


def test_muc_thieu_truong_hay_khong_phai_object(kho):
    thieu = brent("2026-12-24", 77.5)
    del thieu["tra_ve"]
    kq = kho.nhap([thieu, "brent", ty_gia_finhay("2026-12-24", 26000)])
    assert len(kq.dong("TỪ CHỐI")) == 2 and "tra_ve" in kq.chu
    assert kq.ma_thoat == 1 and len(kho.doc("usd_vnd")) == 1


def test_nguon_cong_khai_khong_nhan_so_go_vao(kho):
    muc = muc_nhap("vn_cpi_yoy", "2026-11", 3.14, {"period": "2026-11", "value": 3.14}, "nso")
    kq = kho.nhap([muc])
    assert kq.ma_thoat == 1 and "tự tải" in kq.chu and kho.doc("vn_cpi_yoy") == []


@pytest.mark.parametrize("noi_dung", ["", "{", "[]", "{}", '"x"', "null", "\udcff"])
def test_tep_nhap_hong_hoac_trong_thi_bao(kho, noi_dung):
    kho.tep_nhap.write_bytes(noi_dung.encode("utf-8", "surrogateescape"))
    for lenh in ("nhap", "du-bao"):
        kq = kho.lenh(lenh, kho.tep_nhap)
        assert kq.ma_thoat == 1 and "nhap.json" in kq.chu
        assert "lỗi ngoài dự tính" not in kq.chu


def test_khong_co_tep_nhap_thi_bao(kho):
    kq = kho.lenh("nhap", "khong-co.json")
    assert kq.ma_thoat == 1 and "khong-co.json" in kq.chu and "lỗi ngoài dự tính" not in kq.chu


@pytest.mark.parametrize("cap", [("2026-12-23", 77.0), ("2026-12-24", 77.0)], ids=["ky", "so"])
def test_mot_chuoi_hai_ky_trong_mot_tep_thi_tu_choi_ca_hai(kho, cap):
    kq = kho.nhap([brent(*cap), ty_gia_finhay("2026-12-24", 26000), brent("2026-12-24", 77.5)])
    assert kq.ma_thoat == 1 and len(kq.dong("TỪ CHỐI")) == 2
    assert kho.doc("brent") == [] and len(kho.doc("usd_vnd")) == 1


def test_khong_luu_va_khong_in_nguyen_van(kho):
    dau = "NGUYEN-VAN-9f3a"
    dung = muc_nhap("brent", "2026-12-24", 77.5, {"date": "2026-12-24", "price": 77.5, "x": dau})
    sai = muc_nhap("usd_vnd", "2026-12-24", 1.0, {"date": "2026-12-24", "price": 26000, "x": dau})
    hong = muc_nhap("vn_cpi_yoy", "2026-11", 1.0, f"{dau} không phải JSON")
    kho.lenh("tai")
    kq = kho.nhap([dung, sai, hong])
    assert kq.ma_thoat == 1 and dau not in kq.chu
    assert not [t for t in kho.cac_tep() if t.is_file() and dau in t.read_text("utf-8")]


@pytest.mark.parametrize(
    "tan_suat, ky", [("thang", "2026-12"), ("quy", "2026-Q4"), ("nam", "2026")]
)
def test_nhap_khong_nhan_so_tam(kho, tan_suat, ky):
    kho.ngay("2026-12-31")
    assert not nhap_theo_cach(kho, {}, {"d": ky, "v": 1.5}, ky, 1.5, tan_suat=tan_suat)
    kq = kho.nhap([muc_nhap("thu", ky, 1.5, {"d": ky, "v": 1.5})])
    assert f"kỳ {ky} chưa kết thúc, đây là số tạm" in kq.chu
    kho.ngay("2027-01-01")
    assert nhap_theo_cach(kho, {}, {"d": ky, "v": 1.5}, ky, 1.5, tan_suat=tan_suat)


def test_nhap_khong_nhan_ngay_mai(kho):
    kq = kho.nhap([brent("2026-12-28", 77.5)])
    assert kq.ma_thoat == 1 and "kỳ 2026-12-28 nằm sau hôm nay" in kq.chu
    assert kho.doc("brent") == []


def test_so_bat_thuong_duoc_nguon_thu_hai_xac_nhan_qua_nhap(kho):
    """CPI tháng 11/2026 thật đã giảm gần 2 điểm: phải giữ lại, rồi nhận khi nguồn hai khớp."""
    kho.ghi_so("vn_cpi_yoy", ("2026-10", 5.09, "2026-11-08", "nso", "nhan"))
    kho.lenh("tai")
    assert kho.trang_thai().thieu["vn_cpi_yoy"].startswith("số bất thường, chờ nguồn thứ hai")
    assert "get_macro_indicator" in kho.lenh("can-nhap").dong("vn_cpi_yoy")[0]
    kq = kho.nhap([cpi_finhay("2026-11", 3.1)])
    assert kq.ma_thoat == 0
    assert bo_ba(kho.doc("vn_cpi_yoy"))[1:] == [
        ("2026-11", 3.1, "nso", "cho_xac_nhan"),
        ("2026-11", 3.1, "finhay", "nhan"),
        ("2026-11", 3.1, "nso", "nhan"),
    ]
    assert kho.doc("vn_cpi_yoy")[-1].ngay_lay == CHU_NHAT
    assert kho.chay("su-kien", "ket-luan").ket_luan == "KHÔNG ĐỔI"


def test_so_cho_tu_tuan_truoc_duoc_nhan_bang_dong_moi_cua_hom_nay(kho):
    cu = [
        ("2026-10", 5.09, "2026-11-08", "nso", "nhan"),
        ("2026-11", 3.1, "2026-12-20", "nso", "cho_xac_nhan"),
    ]
    kho.ghi_so("vn_cpi_yoy", *cu)
    kho.lenh("tai")
    kho.nhap([cpi_finhay("2026-11", 3.1)])
    assert kho.doc("vn_cpi_yoy") == [
        *(Diem(*dong) for dong in cu),
        Diem("2026-11", 3.1, CHU_NHAT, "finhay", "nhan"),
        Diem("2026-11", 3.1, CHU_NHAT, "nso", "nhan"),
    ]


def test_mot_trong_cac_nguon_khac_xac_nhan_la_du(kho):
    [us_10y] = [m for m in CAC_MO_TA if m["ma"] == "us_10y"]
    quyen = us_10y["quyen"] | {"finhay": "chua_ro"}
    kho.ghi_mo_ta(us_10y | {"quyen": quyen, "lay_qua": {"finhay": LAY_BRENT}})
    kho.mang.trang |= trang_treasury(NHAY) | trang_fed_trai_phieu({"2026-12-24": (4.2, 4.5)})
    kho.lenh("tai")
    assert "us_10y" in kho.trang_thai().thieu
    kho.nhap([muc_nhap("us_10y", "2026-12-24", 6.0, {"date": "2026-12-24", "price": 6.0})])
    assert "us_10y" in kho.trang_thai().lay_duoc
    assert bo_ba(kho.doc("us_10y"))[-1] == ("2026-12-24", 6.0, "treasury", "nhan")


def test_xac_nhan_duoc_ma_nguon_kia_khong_duoc_ghi_lui_thi_chi_nhac(kho):
    kho.ghi_so("usd_vnd", ("2026-12-10", 26000, "2026-12-13", "finhay", "nhan"))
    kho.ghi_so("usd_vnd", ("2026-12-17", 27000, "2026-12-20", "finhay", "cho_xac_nhan"))
    kho.ghi_so("usd_vnd", ("2026-12-24", 26100, "2026-12-24", "finhay", "nhan"))
    kq = kho.nhap([ty_gia_ssi("2026-12-17", 27010)])
    assert kq.ma_thoat == 0 and kq.so_dong_them == 1 and "không ghi lùi" in kq.chu
    assert bo_ba(kho.doc("usd_vnd"))[-1] == ("2026-12-17", 27010, "ssi", "nhan")


def test_so_la_cua_ky_cu_khong_xoa_ky_moi_da_lay(kho):
    kho.ghi_so("vn_cpi_yoy", ("2026-09", 3.3, "2026-10-08", "nso", "nhan"))
    kho.ghi_so("vn_cpi_yoy", ("2026-10", 3.2, "2026-11-08", "nso", "nhan"))
    [cpi] = [m for m in CAC_MO_TA if m["ma"] == "vn_cpi_yoy"]
    kho.ghi_mo_ta(cpi | {"tre_cong_bo_ngay": 60})
    kho.lenh("tai")
    kho.nhap([cpi_finhay("2026-10", 5.0)])
    assert bo_ba(kho.doc("vn_cpi_yoy"))[-1] == ("2026-10", 5.0, "finhay", "cho_xac_nhan")
    assert "vn_cpi_yoy" in kho.trang_thai().lay_duoc


@pytest.mark.parametrize("muc", [cpi_finhay("2026-11", 4.9), cpi_finhay("2026-10", 5.09)])
def test_nguon_thu_hai_khong_xac_nhan_thi_van_thieu(kho, muc):
    kho.ghi_so("vn_cpi_yoy", ("2026-10", 5.09, "2026-11-08", "nso", "nhan"))
    kho.lenh("tai")
    kho.nhap([muc])
    ly_do = kho.trang_thai().thieu["vn_cpi_yoy"]
    assert ly_do.startswith("số bất thường, chờ nguồn thứ hai") and "3,1" in ly_do
    assert kho.chay("su-kien", "ket-luan").ket_luan == "CHƯA ĐỦ DỮ LIỆU"


def test_hai_nguon_qua_ket_noi_xac_nhan_nhau_trong_mot_tep(kho):
    kho.ghi_so("usd_vnd", ("2026-12-18", 26000, "2026-12-20", "finhay", "nhan"))
    kho.lenh("tai")
    kq = kho.nhap([ty_gia_finhay("2026-12-25", 27000), ty_gia_ssi("2026-12-25", 27010)])
    assert kq.ma_thoat == 0 and "usd_vnd" in kho.trang_thai().lay_duoc
    assert bo_ba(kho.doc("usd_vnd"))[1:] == [
        ("2026-12-25", 27000, "finhay", "cho_xac_nhan"),
        ("2026-12-25", 27010, "ssi", "nhan"),
        ("2026-12-25", 27000, "finhay", "nhan"),
    ]


@pytest.mark.parametrize("dao", [False, True])
def test_hai_nguon_qua_ket_noi_lech_nhau_thi_van_thieu(kho, dao):
    kho.ghi_so("usd_vnd", ("2026-12-18", 26000, "2026-12-20", "finhay", "nhan"))
    kho.lenh("tai")
    hai = [ty_gia_finhay("2026-12-25", 27000), ty_gia_ssi("2026-12-25", 26010)]
    kho.nhap(hai[::-1] if dao else hai)
    ly_do = kho.trang_thai().thieu["usd_vnd"]
    assert "finhay ghi 27000" in ly_do and "ssi ghi 26010" in ly_do


def test_so_vo_ly_nhap_vao_bi_tu_choi(kho):
    kho.lenh("tai")
    kq = kho.nhap([brent("2026-12-24", 7750.0)])
    assert kq.ma_thoat == 1 and kho.doc("brent") == []
    assert "số vô lý" in kq.dong("TỪ CHỐI")[0]
    assert "số vô lý" in kho.trang_thai().thieu["brent"]


def test_so_vo_ly_cua_nguon_phu_khong_xoa_so_da_lay(kho):
    kho.lenh("tai")
    assert kho.nhap([cpi_finhay("2026-11", 314)]).ma_thoat == 1
    assert "vn_cpi_yoy" in kho.trang_thai().lay_duoc


def test_nhap_lai_trong_ngay_khi_nguon_da_sang_ky_moi(kho):
    kho.lenh("tai")
    kho.nhap([brent("2026-12-26", 77.5)])
    kho.lenh("tai")
    kq = kho.nhap([brent("2026-12-27", 78.5)])
    assert kq.ma_thoat == 0 and "hôm nay đã lấy kỳ 2026-12-26, giữ nguyên" in kq.chu
    assert [d.ky for d in kho.doc("brent")] == ["2026-12-26"]
    assert "brent" in kho.trang_thai().lay_duoc


def test_nguon_sua_so_cua_ky_da_lay_hom_nay_thi_ghi_so_moi(kho):
    kho.lenh("tai")
    kho.nhap([brent("2026-12-24", 77.5)])
    kq = kho.nhap([brent("2026-12-24", 77.6)])
    assert kq.ma_thoat == 0 and "1 mục được nhận" in kq.chu
    assert [d.gia_tri for d in kho.doc("brent")] == [77.5, 77.6]


def test_so_khong_duoc_ghi_thi_noi_ro_va_dem_rieng(kho):
    kho.lenh("tai")
    kho.nhap([brent("2026-12-24", 77.5)])
    kq = kho.nhap([brent("2026-12-25", 9999.0), ty_gia_finhay("2026-12-25", 26000)])
    assert kq.ma_thoat == 0 and kq.so_dong_them == 1
    [dong] = kq.dong("Mục 1")
    assert "KHÔNG GHI" in dong and "9999" in dong and "2026-12-25" in dong
    assert "hôm nay đã lấy kỳ 2026-12-24, giữ nguyên" in dong and "ngày khác" in dong
    assert "1 mục được nhận, 1 mục không ghi, 0 mục bị từ chối" in kq.chu.splitlines()[-1]


def test_nhap_nham_ky_cu_thi_van_nhap_lai_duoc_ky_dung(kho):
    kho.mang.trang.pop(NSO)
    kho.lenh("tai")
    kq = kho.nhap([cpi_finhay("2026-09", 3.4)])
    assert kq.ma_thoat == 1 and kho.doc("vn_cpi_yoy") == []
    [dong] = kq.dong("TỪ CHỐI")
    assert "quá cũ" in dong and "2026-11 hoặc mới hơn" in dong and "để thiếu" in dong
    assert "vn_cpi_yoy" in kho.trang_thai().thieu
    assert kho.nhap([cpi_finhay("2026-11", 3.1)]).ma_thoat == 0
    assert "vn_cpi_yoy" in kho.trang_thai().lay_duoc


def test_ky_cu_khong_khop_so_dang_cho_thi_van_bi_tu_choi(kho):
    kho.ghi_so("usd_vnd", ("2026-12-10", 26000, "2026-12-13", "finhay", "nhan"))
    kho.ghi_so("usd_vnd", ("2026-12-17", 27000, "2026-12-20", "finhay", "cho_xac_nhan"))
    assert kho.nhap([ty_gia_ssi("2026-12-17", 26010)]).ma_thoat == 1
    assert kho.nhap([ty_gia_ssi("2026-12-17", 27010)]).ma_thoat == 0


def test_nguon_duoc_luu_ca_lich_su_thi_nhan_ky_cu(kho):
    kho.ghi_mo_ta(mo_ta("brent", quyen={"finhay": "luu"}, lay_qua={"finhay": LAY_BRENT}))
    assert kho.nhap([brent("2026-12-10", 77.0)]).ma_thoat == 0
    assert kho.nhap([brent("2026-12-24", 77.5)]).so_dong_them == 1


def test_ghi_lui_ky_bi_tu_choi_rieng_muc_do(kho):
    kho.ghi_so("brent", ("2026-12-24", 77.0, "2026-12-24", "finhay", "nhan"))
    kq = kho.nhap([brent("2026-12-20", 76.0), ty_gia_finhay("2026-12-24", 26000)])
    assert kq.ma_thoat == 1 and len(kq.dong("TỪ CHỐI")) == 1
    assert len(kho.doc("brent")) == 1 and len(kho.doc("usd_vnd")) == 1


def test_nhap_lai_y_nguyen_thi_khong_them_dong(kho):
    assert kho.nhap([brent("2026-12-24", 77.5)]).so_dong_them == 1
    kq = kho.nhap([brent("2026-12-24", 77.5)])
    assert kq.ma_thoat == 0 and kq.so_dong_them == 0
    assert "kho đã có" in kq.chu and "đã ghi" not in kq.chu


def test_nhap_truoc_khi_tai_thi_nhac(kho):
    assert "nhập lại" in kho.nhap([brent("2026-12-24", 77.5)]).chu
    kho.lenh("tai")
    assert "nhập lại" not in kho.nhap([brent("2026-12-24", 77.5)]).chu


# --- doi-chieu ---


def tep_van_ban(kho, chu):
    tep = kho.goc.parent / "van-ban.txt"
    tep.write_text(chu, "utf-8")
    return tep


def test_doi_chieu_khop_thi_ghi_ma_van_ban(kho):
    kho.ghi_bang_chung(trang_thai="chi_thay_tom_tat", ma_van_ban="", ngay_lay=date(2026, 12, 20))
    tep = tep_van_ban(kho, f"Điều 1.\n{TRICH}\ncho mọi hàng hóa.")
    kq = kho.lenh("doi-chieu", "ev-001", tep)
    assert kq.ma_thoat == 0 and "ev-001" in kq.chu
    bc = doc_bang_chung(kho.goc / "bangchung/ev-001.yaml")
    ma = subprocess.run(["sha256sum", tep], capture_output=True, text=True).stdout.split()[0]
    assert (bc.trang_thai, bc.ma_van_ban) == ("da_mo_nguon", ma)
    assert (bc.ngay_lay, bc.doan_trich, bc.nguon_goc) == ("2026-12-20", TRICH, "Chính phủ")


def test_doi_chieu_khong_khop_thi_ha_va_thoat_1(kho):
    kq = kho.lenh("doi-chieu", "ev-001", tep_van_ban(kho, "Thuế suất là 10%"))
    assert kq.ma_thoat == 1 and "KHÔNG" in kq.chu and "ev-001" in kq.chu
    bc = doc_bang_chung(kho.goc / "bangchung/ev-001.yaml")
    assert (bc.trang_thai, bc.ma_van_ban) == ("chi_thay_tom_tat", "")


@pytest.mark.parametrize(
    "ma, tep",
    [("ev-999", "van-ban.txt"), ("ev-001", "khong-co.txt"), ("../sukien/x", "van-ban.txt")],
)
def test_doi_chieu_khong_co_tep_thi_bao(kho, ma, tep):
    tep_van_ban(kho, TRICH)
    kq = kho.lenh("doi-chieu", ma, kho.goc.parent / tep)
    assert kq.ma_thoat == 1 and "lỗi ngoài dự tính" not in kq.chu and kho.tep_moi() == []


@pytest.mark.parametrize("ten", ["bangchung/ev-001.yaml", "lanchay/x.txt"])
def test_doi_chieu_khong_nhan_tep_cua_chinh_kho(kho, ten):
    """Đoạn trích luôn có sẵn trong chính tệp bằng chứng, nên so với nó thì cái gì cũng khớp."""
    kho.ghi_bang_chung(trang_thai="chi_thay_tom_tat", ma_van_ban="")
    (kho.goc / "lanchay").mkdir()
    (kho.goc / "lanchay/x.txt").write_text(TRICH, "utf-8")
    kq = kho.lenh("doi-chieu", "ev-001", kho.goc / ten)
    assert kq.ma_thoat == 1 and "tam/" in kq.chu
    assert doc_bang_chung(kho.goc / "bangchung/ev-001.yaml").trang_thai == "chi_thay_tom_tat"


def test_doi_chieu_voi_trang_vua_tai_vao_tam(kho):
    kho.mang.trang[TIN_FED] = f"<rss>{TRICH}</rss>"
    kho.ghi_bang_chung(trang_thai="chi_thay_tom_tat", ma_van_ban="")
    kho.lenh("tai")
    assert kho.lenh("doi-chieu", "ev-001", kho.goc / "tam/quet/fed_fomc.txt").ma_thoat == 0
    assert doc_bang_chung(kho.goc / "bangchung/ev-001.yaml").trang_thai == "da_mo_nguon"


# --- su-kien ---


def test_su_kien_luu_giai_doan_va_in_moc(kho):
    truoc = {t: t.read_bytes() for t in kho.goc.glob("*/*.yaml")}
    kho.ghi_su_kien(id="vn-khac", ngay_hieu_luc="2027-06-01", ngay_het_han="", sau_khi_het_han="")
    kq = kho.lenh("su-kien")
    assert kq.ma_thoat == 0
    dc = kho.trang_thai()
    assert dc.buoc == ["su-kien"]
    assert dc.giai_doan == {"vn-thue-gia": "co_hieu_luc", "vn-khac": "da_ban_hanh"}
    [ha] = kq.dong("vn-khac")
    assert "chưa tới ngày hiệu lực" in ha and "có hiệu lực" in ha and "đã ban hành" in ha
    [moc] = kq.dong("2027-02-01")
    assert "vn-thue-gia" in moc and "hết hạn" in moc and "thuế suất về lại 10%" in moc
    assert all(t.read_bytes() == noi_dung for t, noi_dung in truoc.items())


def test_so_ngay_nhac_moc_lay_tu_app_yaml(kho):
    kho.ghi_app(so_ngay_sap_den_han=35)
    assert not kho.lenh("su-kien").dong("2027-02-01")
    kho.ghi_app(so_ngay_sap_den_han=36)
    assert kho.lenh("su-kien").dong("2027-02-01")


def test_da_mo_nguon_ma_chua_doi_chieu_thi_chi_la_tom_tat(kho):
    kho.ghi_bang_chung(ma_van_ban="")
    kq = kho.lenh("su-kien")
    assert kho.trang_thai().giai_doan == {"vn-thue-gia": "phat_tin_hieu"}
    [canh_bao] = kq.dong("ev-001")
    assert "Cảnh báo" in canh_bao and "doi-chieu" in canh_bao


@pytest.mark.parametrize("bo_ma", [False, True])
def test_sua_doan_trich_sau_doi_chieu_thi_phai_doi_chieu_lai(kho, bo_ma):
    """Khớp một câu vô hại của dự thảo rồi thêm số hiệu vào đoạn trích: không thành luật được."""
    kho.ghi_bang_chung(doan_trich="Dự kiến thuế suất 8%", trang_thai="chi_thay_tom_tat")
    van_ban = tep_van_ban(kho, "DỰ THẢO. Dự kiến thuế suất 8%, chờ ý kiến.")
    assert kho.lenh("doi-chieu", "ev-001", van_ban).ma_thoat == 0
    assert not kho.lenh("su-kien").dong("Cảnh báo")
    tep = kho.goc / "bangchung/ev-001.yaml"
    sua = yaml.safe_load(tep.read_text("utf-8")) | {"doan_trich": TRICH}
    if bo_ma:
        del sua["ma_doan_trich"]
    kho.ghi_yaml("bangchung/ev-001.yaml", sua)
    kq = kho.lenh("su-kien")
    assert kho.trang_thai().giai_doan == {"vn-thue-gia": "phat_tin_hieu"}
    [canh_bao] = kq.dong("ev-001")
    assert "Cảnh báo" in canh_bao and "doi-chieu" in canh_bao and "chạy lại su-kien" in canh_bao


def test_doan_trich_chi_xuong_dong_khac_thi_khong_phai_doi_chieu_lai(kho):
    kho.ghi_bang_chung(doan_trich=TRICH.replace(" ", "\n ", 2))
    assert not kho.lenh("su-kien").dong("Cảnh báo")


def test_chi_dung_bang_chung_su_kien_co_dan(kho):
    kho.ghi_bang_chung(id="ev-002", loai="bao", url="https://vidu.vn/a", nguon_goc="Báo Ví Dụ")
    kho.ghi_su_kien(bang_chung=["ev-002"])
    kho.lenh("su-kien")
    assert kho.trang_thai().giai_doan == {"vn-thue-gia": "de_xuat"}


def test_bi_thay_the_khong_co_bang_chung_thi_khong_mat_moc(kho):
    kho.ghi_su_kien(giai_doan="bi_thay_the", bang_chung=[])
    assert kho.lenh("su-kien").dong("2027-02-01")


def lam_hong_bang_chung(kho):
    (kho.goc / "bangchung/ev-001.yaml").write_text("id: ev-001\n")


def xoa_bang_chung(kho):
    (kho.goc / "bangchung/ev-001.yaml").unlink()


def lam_hong_su_kien(kho):
    kho.ghi_su_kien(ten="")


def doi_duoi_su_kien(kho):
    (kho.goc / "sukien/vn-thue-gia.yaml").rename(kho.goc / "sukien/vn-thue-gia.yml")


def su_kien_co_hai_tep(kho):
    tep = kho.goc / "sukien/vn-thue-gia.yaml"
    tep.with_suffix(".yml").write_bytes(tep.read_bytes())


def doi_duoi_bang_chung(kho):
    (kho.goc / "bangchung/ev-001.yaml").rename(kho.goc / "bangchung/ev-001.yml")


@pytest.mark.parametrize(
    "lam_hong",
    [
        lam_hong_bang_chung,
        xoa_bang_chung,
        lam_hong_su_kien,
        doi_duoi_su_kien,
        su_kien_co_hai_tep,
        doi_duoi_bang_chung,
    ],
)
def test_tep_hong_khong_bien_thanh_giai_doan_doi(kho, lam_hong):
    kho.da_chay("2026-12-20")
    kho.ngay(CHU_NHAT)
    lam_hong(kho)
    kho.lenh("tai")
    kq = kho.lenh("su-kien")
    assert kq.ma_thoat == 1 and kq.dong("vn-thue-gia") and "Cảnh báo" in kq.chu
    dc = kho.trang_thai()
    assert dc.buoc == ["tai", "su-kien"] and dc.giai_doan == {}
    assert dc.thieu["su_kien:vn-thue-gia"]
    kq = kho.lenh("ket-luan")
    assert kq.ma_thoat == 0
    assert kq.lan_chay.hoan_tat and kq.lan_chay.thay_doi == []
    assert kq.lan_chay.thieu["su_kien:vn-thue-gia"] == dc.thieu["su_kien:vn-thue-gia"]
    assert kq.lan_chay.giai_doan == {"vn-thue-gia": "co_hieu_luc"}
    assert kq.ket_luan == "CHƯA ĐỦ DỮ LIỆU"


def test_sua_xong_tep_hong_thi_chay_lai_het_thieu(kho):
    kho.da_chay("2026-12-20")
    kho.ngay(CHU_NHAT)
    lam_hong_bang_chung(kho)
    kho.chay("tai", "su-kien")
    kho.ghi_bang_chung()
    kq = kho.chay("su-kien", "ket-luan")
    assert kq.ket_luan == "KHÔNG ĐỔI" and kho.trang_thai().buoc == ["tai", "su-kien"]


def test_su_kien_bi_xoa_giua_hai_lan_chay_trong_ngay(kho):
    kho.da_chay("2026-12-20")
    kho.da_chay(CHU_NHAT)
    (kho.goc / "sukien/vn-thue-gia.yaml").unlink()
    kq = kho.chay("su-kien", "ket-luan")
    assert kho.trang_thai().giai_doan == {} and "su_kien:vn-thue-gia" in kq.lan_chay.thieu


def test_bang_chung_hong_khong_ai_dan_van_duoc_bao(kho):
    (kho.goc / "bangchung/ev-009.yaml").write_text("id: ev-009\n")
    kq = kho.lenh("su-kien")
    assert kq.ma_thoat == 1 and "ev-009.yaml" in kq.chu
    assert kho.trang_thai().giai_doan == {"vn-thue-gia": "co_hieu_luc"}


# --- du-bao và cham ---


@pytest.fixture
def kho_co_cpi(kho):
    kho.ghi_so("vn_cpi_yoy", ("2026-11", 3.1, "2026-12-13", "nso", "nhan"))
    return kho


def test_du_bao_ghi_ngay_hom_nay(kho_co_cpi):
    kq = kho_co_cpi.du_bao(DU_BAO)
    assert kq.ma_thoat == 0 and "cpi-2026-12" in kq.chu
    [(db, ngay_cong_bo)] = doc_du_bao(kho_co_cpi.goc / "dubao/dubao.jsonl")
    assert (db.ngay_ghi, db.id, db.nguong) == (CHU_NHAT, "cpi-2026-12", 3.0)
    assert ngay_cong_bo == date(2027, 1, 6)


@pytest.mark.parametrize(
    "sua, noi_ve",
    [
        ({"ngay_ghi": "2026-12-01"}, "ngay_ghi"),
        ({"la": 1}, "la"),
        ({"chuoi": "khong_co"}, "khong_co"),
        ({"chuoi": ["vn_cpi_yoy"]}, "chuoi"),
        ({"ky": "2026-12-31"}, "2026-12-31"),
        ({"ky": "2026-11"}, "đã có số"),
        ({"ky": "2026-10"}, "đã có số của kỳ 2026-11"),
        ({"ky": "2020-01"}, "đã có số của kỳ 2026-11"),
        ({"ngay_cong_bo": "2026-12-27"}, "trước khi có kết quả"),
        ({"ngay_cong_bo": "6/1/2027"}, "ngay_cong_bo"),
        ({"ngay_cong_bo": None}, "ngay_cong_bo"),
        ({"xac_suat": 0.99}, "xac_suat"),
        ({"id": "da-co"}, "da-co"),
        ({"id": "dung"}, "dung"),
    ],
)
def test_mot_du_bao_sai_thi_khong_ghi_muc_nao(kho_co_cpi, sua, noi_ve):
    assert kho_co_cpi.du_bao(DU_BAO | {"id": "da-co"}).ma_thoat == 0
    so = kho_co_cpi.goc / "dubao/dubao.jsonl"
    truoc = so.read_bytes()
    kq = kho_co_cpi.du_bao(DU_BAO | {"id": "dung"}, DU_BAO | sua)
    assert kq.ma_thoat == 1 and so.read_bytes() == truoc
    [dong] = kq.dong("TỪ CHỐI")
    assert "Mục 2" in dong and noi_ve in dong
    assert "Không ghi dự báo nào" in kq.chu


def test_du_bao_thieu_truong(kho_co_cpi):
    kq = kho_co_cpi.du_bao({k: v for k, v in DU_BAO.items() if k != "cach_tinh_nen"}, 5)
    assert kq.ma_thoat == 1 and "cach_tinh_nen" in kq.chu and len(kq.dong("TỪ CHỐI")) == 2


def test_du_bao_viet_mot_truong_hai_lan(kho_co_cpi):
    chu = json.dumps([DU_BAO], ensure_ascii=False).replace("{", '{"xac_suat": 0.9, ', 1)
    kho_co_cpi.tep_nhap.write_text(chu, "utf-8")
    kq = kho_co_cpi.lenh("du-bao", kho_co_cpi.tep_nhap)
    assert kq.ma_thoat == 1 and "xac_suat viết hai lần" in kq.chu


def test_khong_du_bao_ky_da_co_so_cho_xac_nhan(kho_co_cpi):
    kho_co_cpi.ngay("2027-01-03")
    kho_co_cpi.ghi_so("vn_cpi_yoy", ("2026-12", 9.0, "2027-01-03", "nso", "cho_xac_nhan"))
    kq = kho_co_cpi.du_bao(DU_BAO)
    assert kq.ma_thoat == 1 and "đã có số" in kq.chu


def test_khong_du_bao_ky_dung_truoc_so_cho_xac_nhan(kho):
    kho.ghi_so("us_10y", ("2026-12-24", 4.5, CHU_NHAT, "treasury", "nhan"))
    kho.ghi_so("us_10y", ("2026-12-26", 6.0, CHU_NHAT, "treasury", "cho_xac_nhan"))
    kq = kho.du_bao(DU_BAO | {"chuoi": "us_10y", "ky": "2026-12-25"})
    assert kq.ma_thoat == 1 and "đã có số của kỳ 2026-12-26" in kq.chu
    assert kho.du_bao(DU_BAO | {"chuoi": "us_10y", "ky": "2027-01-04"}).ma_thoat == 0


def test_khong_du_bao_tren_chuoi_qua_cu(kho):
    kq = kho.du_bao(DU_BAO)
    assert kq.ma_thoat == 1 and "chưa có số nào" in kq.chu
    kho.ghi_so("vn_cpi_yoy", ("2026-10", 3.1, "2026-11-08", "nso", "nhan"))
    kq = kho.du_bao(DU_BAO)
    assert kq.ma_thoat == 1 and "đang có kỳ 2026-10, đáng lẽ đã có kỳ 2026-11" in kq.chu


def dong_da_cham(kho):
    tep = kho.goc / "dubao/cham.jsonl"
    return [json.loads(d) for d in tep.read_text("utf-8").splitlines()] if tep.exists() else []


def test_cham_dung_han_va_chi_mot_lan(kho_co_cpi):
    kho = kho_co_cpi
    kho.du_bao(DU_BAO, DU_BAO | {"id": "nguoc", "dieu_kien": "<"})
    kho.ghi_so("vn_cpi_yoy", ("2026-12", 3.5, "2027-01-05", "nso", "nhan"))
    kho.ngay("2027-01-05")
    assert kho.lenh("cham").ma_thoat == 0 and dong_da_cham(kho) == []
    kho.ngay("2027-01-06")
    kq = kho.lenh("cham")
    assert kq.ma_thoat == 0 and kq.dong("cpi-2026-12") and kq.dong("nguoc")
    assert [(d["id"], d["dung"], d["ngay_cham"]) for d in dong_da_cham(kho)] == [
        ("cpi-2026-12", True, "2027-01-06"),
        ("nguoc", False, "2027-01-06"),
    ]
    kho.ngay("2027-01-10")
    assert not kho.lenh("cham").dong("cpi-2026-12") and len(dong_da_cham(kho)) == 2


def test_cham_nhac_du_bao_qua_han_ma_chua_co_so(kho_co_cpi):
    kho_co_cpi.du_bao(DU_BAO)
    kho_co_cpi.ngay("2027-01-10")
    kq = kho_co_cpi.lenh("cham")
    [dong] = kq.dong("cpi-2026-12")
    assert "2027-01-06" in dong and "chưa có số" in dong and dong_da_cham(kho_co_cpi) == []


def test_du_bao_ghi_khi_da_biet_so_thi_khong_cham(kho_co_cpi):
    kho = kho_co_cpi
    kho.du_bao(DU_BAO)
    kho.ngay("2027-01-10")
    kho.ghi_so("vn_cpi_yoy", ("2026-12", 3.5, CHU_NHAT, "nso", "nhan"))
    kq = kho.lenh("cham")
    assert kq.dong("không chấm được: số đã có trước khi ghi dự báo") and dong_da_cham(kho) == []


def test_so_cham_hong_thi_dung_chu_khong_cham_lai(kho_co_cpi):
    kho = kho_co_cpi
    kho.du_bao(DU_BAO)
    kho.ghi_so("vn_cpi_yoy", ("2026-12", 3.5, "2027-01-05", "nso", "nhan"))
    kho.ngay("2027-01-10")
    tep = kho.goc / "dubao/cham.jsonl"
    tep.write_text('{"id": "x"}\n{"idd": "cpi-2026-12"}\n')
    truoc = tep.read_bytes()
    kq = kho.lenh("cham")
    assert kq.ma_thoat == 1 and "cham.jsonl dòng 2" in kq.chu and tep.read_bytes() == truoc


def test_mot_chuoi_hong_khong_chan_viec_cham_du_bao_khac(kho_co_cpi):
    kho = kho_co_cpi
    kho.ghi_so("us_10y", ("2026-12-25", 4.5, CHU_NHAT, "treasury", "nhan"))
    hong = {"id": "hong", "chuoi": "us_10y", "ky": "2027-01-04", "ngay_cong_bo": "2027-01-05"}
    kho.du_bao(DU_BAO | hong, DU_BAO)
    kho.ghi_so("vn_cpi_yoy", ("2026-12", 3.5, "2027-01-05", "nso", "nhan"))
    (kho.goc / "dulieu/us_10y.csv").write_text("hỏng\n")
    kho.ngay("2027-01-10")
    kq = kho.lenh("cham")
    assert kq.ma_thoat == 1 and "us_10y.csv" in kq.dong("hong")[0]
    assert [d["id"] for d in dong_da_cham(kho)] == ["cpi-2026-12"]


# --- ket-luan ---


def test_ket_luan_ghi_du_nhat_ky(kho):
    kq = kho.chay("tai", "su-kien", "ket-luan")
    assert kq.ma_thoat == 0
    assert kq.lan_chay == phien.LanChay(
        ngay=CHU_NHAT,
        bat_buoc=["vn_cpi_yoy", "us_10y", "usd_index", "quet:fed_fomc"],
        lay_duoc=["us_10y", "us_2y", "usd_index", "vn_cpi_yoy", "quet:fed_fomc"],
        thieu={},
        thay_doi=[],
        hoan_tat=True,
        so_voi=None,
        khoang_trong=[],
        giai_doan={"vn-thue-gia": "co_hieu_luc"},
    )
    assert "KHÔNG ĐỔI" in kq.dong("KẾT LUẬN")[0]


def test_chuoi_khong_bat_buoc_bi_thieu_chi_la_canh_bao(kho):
    kho.ghi_so("us_2y", ("2026-12-01", 4.1, "2026-12-02", "treasury", "nhan"))
    kho.mang.trang |= trang_treasury({"2026-12-25": ("", 4.5)}) | trang_fed_trai_phieu(
        {"2026-12-25": ("", 4.5)}
    )
    kho.chay("tai", "su-kien")
    kq = kho.lenh("ket-luan")
    assert kq.ket_luan == "KHÔNG ĐỔI" and kq.lan_chay.thieu == {}
    assert "Cảnh báo" in kq.dong("brent")[0] and "Cảnh báo" in kq.dong("us_2y")[0]


def test_khong_chay_gi_thi_moi_ma_bat_buoc_va_moi_buoc_deu_thieu(kho):
    kq = kho.lenh("ket-luan")
    assert kq.ma_thoat == 1
    assert kq.lan_chay.thieu.keys() == {
        "vn_cpi_yoy", "us_10y", "usd_index", "quet:fed_fomc", "buoc:tai", "buoc:su-kien",
    }  # fmt: skip
    assert not kq.lan_chay.hoan_tat and kq.ket_luan == "CHƯA ĐỦ DỮ LIỆU"
    for ma in kq.lan_chay.thieu:
        assert kq.dong(ma)


def test_ma_bat_buoc_khong_co_mo_ta(kho):
    (kho.goc / "cauhinh/chuoi/us_10y.yaml").unlink()
    kq = kho.chay("tai", "su-kien", "ket-luan")
    assert "không có mô tả" in kq.lan_chay.thieu["us_10y"] and kq.ket_luan == "CHƯA ĐỦ DỮ LIỆU"


def test_so_bat_buoc_qua_cu_thi_thieu_du_da_tai_duoc(kho):
    kho.ngay("2027-02-01")
    kq = kho.chay("tai", "su-kien", "ket-luan")
    assert kq.lan_chay.thieu.keys() == {"vn_cpi_yoy"}
    ly_do = kq.lan_chay.thieu["vn_cpi_yoy"]
    assert "đang có kỳ 2026-11" in ly_do and "đáng lẽ đã có kỳ 2026-12" in ly_do
    assert "vn_cpi_yoy" not in kq.lan_chay.lay_duoc


def test_bo_khoi_danh_sach_bat_buoc_ma_chua_dong_y_thi_thieu_du_van_tai_duoc(kho):
    kho.bo_nguon_bat_buoc("vn_cpi_yoy")
    kq = kho.chay("tai", "su-kien", "ket-luan")
    assert "vn_cpi_yoy" in kho.trang_thai().lay_duoc
    assert "da_dong_y_bo" in kq.lan_chay.thieu["vn_cpi_yoy"]
    assert kq.ket_luan == "CHƯA ĐỦ DỮ LIỆU"
    kho.ghi_app(da_dong_y_bo=["vn_cpi_yoy"])
    kq = kho.lenh("ket-luan")
    assert kq.ket_luan == "KHÔNG ĐỔI" and "vn_cpi_yoy" not in kq.lan_chay.bat_buoc


def test_giai_doan_doi_van_con_sau_khi_chay_lai_cung_ngay(kho):
    kho.ghi_su_kien(giai_doan="da_ban_hanh")
    kho.da_chay("2026-12-20")
    kho.ngay(CHU_NHAT)
    kho.ghi_su_kien(giai_doan="co_hieu_luc")
    a = kho.chay("tai", "su-kien", "ket-luan")
    b = kho.chay("tai", "su-kien", "ket-luan")
    [doi] = a.lan_chay.thay_doi
    assert doi["loai"] == "giai_doan_su_kien" and doi["id"] == "vn-thue-gia"
    assert (doi["tu"], doi["den"]) == ("da_ban_hanh", "co_hieu_luc")
    assert b.lan_chay.thay_doi == [doi]
    assert a.ket_luan == b.ket_luan == "CÓ THAY ĐỔI"
    assert [d for d in b.dong("vn-thue-gia") if "đã ban hành" in d and "có hiệu lực" in d]


def phai_chay_lai_su_kien(kho):
    """`ket-luan` không dùng kết quả su-kien cũ. Trả kết quả sau khi chạy lại su-kien."""
    kq = kho.lenh("ket-luan")
    assert kq.ma_thoat == 1 and kq.ket_luan == "CHƯA ĐỦ DỮ LIỆU"
    assert kq.lan_chay.thieu.keys() == {"buoc:su-kien"} and kq.lan_chay.thay_doi == []
    assert "chạy lại su-kien" in kq.dong("buoc:su-kien")[0] and not kq.lan_chay.hoan_tat
    return kho.chay("su-kien", "ket-luan")


def test_doi_chieu_khop_sau_su_kien_thi_khong_ra_khong_doi(kho):
    kho.ghi_su_kien(giai_doan="phat_tin_hieu")
    kho.ghi_bang_chung(trang_thai="chi_thay_tom_tat", ma_van_ban="", ma_doan_trich="")
    kho.da_chay("2026-12-20")
    kho.ngay(CHU_NHAT)
    kho.ghi_su_kien(giai_doan="co_hieu_luc")
    kho.chay("tai", "su-kien")
    kq = kho.lenh("doi-chieu", "ev-001", tep_van_ban(kho, TRICH))
    assert kq.ma_thoat == 0 and "chạy lại su-kien" in kq.chu
    assert kho.trang_thai().buoc == ["tai"]
    kq = phai_chay_lai_su_kien(kho)
    assert kq.ma_thoat == 0 and kq.ket_luan == "CÓ THAY ĐỔI"


def test_doi_chieu_khong_khop_sau_su_kien_thi_khong_bao_co_hieu_luc(kho):
    kho.ghi_su_kien(giai_doan="phat_tin_hieu")
    kho.da_chay("2026-12-20")
    kho.ngay(CHU_NHAT)
    kho.ghi_su_kien(giai_doan="co_hieu_luc")
    kho.chay("tai", "su-kien")
    kq = kho.lenh("doi-chieu", "ev-001", tep_van_ban(kho, "Dự thảo, chưa ban hành"))
    assert kq.ma_thoat == 1 and "chạy lại su-kien" in kq.chu
    assert phai_chay_lai_su_kien(kho).ket_luan == "KHÔNG ĐỔI"


@pytest.mark.parametrize(
    "sua, thay_doi",
    [
        (lambda kho: kho.ghi_su_kien(id="vn-moi"), ["vn-moi"]),
        (lambda kho: kho.ghi_su_kien(giai_doan="tam_ngung"), ["vn-thue-gia"]),
        (lambda kho: kho.ghi_bang_chung(trang_thai="chi_thay_tom_tat"), ["vn-thue-gia"]),
        (lambda kho: (kho.goc / "bangchung/ev-001.yaml").unlink(), []),
        (lambda kho: (kho.goc / "sukien/vn-thue-gia.yaml").unlink(), []),
    ],
    ids=["them_su_kien", "sua_su_kien", "sua_bang_chung", "xoa_bang_chung", "xoa_su_kien"],
)
def test_tep_doi_sau_su_kien_thi_phai_chay_lai(kho, sua, thay_doi):
    kho.da_chay("2026-12-20")
    kho.ngay(CHU_NHAT)
    kho.chay("tai", "su-kien")
    sua(kho)
    lc = phai_chay_lai_su_kien(kho).lan_chay
    assert lc.hoan_tat and [doi["id"] for doi in lc.thay_doi] == thay_doi


def test_tep_khong_doi_noi_dung_thi_khong_phai_chay_lai_su_kien(kho):
    kho.chay("tai", "su-kien")
    kho.ghi_su_kien()
    kho.ghi_bang_chung()
    (kho.goc / "sukien/ghi-chu.txt").write_text("không phải sự kiện")
    assert kho.lenh("ket-luan").ket_luan == "KHÔNG ĐỔI"


def test_su_kien_bien_mat_thi_tuan_nao_cung_thieu_cho_toi_khi_dong_y(kho):
    kho.da_chay("2026-12-20")
    (kho.goc / "sukien/vn-thue-gia.yaml").unlink()
    for ngay in (CHU_NHAT, "2027-01-03"):
        kq = kho.da_chay(ngay)
        assert "su_kien:vn-thue-gia" in kq.lan_chay.thieu and kq.lan_chay.thay_doi == []
        assert kq.ket_luan == "CHƯA ĐỦ DỮ LIỆU"
    kho.ghi_app(da_dong_y_bo=["su_kien:vn-thue-gia"])
    kq = kho.da_chay("2027-01-10")
    assert kq.ket_luan == "KHÔNG ĐỔI" and kq.lan_chay.giai_doan == {}


def test_chua_chay_su_kien_thi_khong_noi_su_kien_bi_mat(kho):
    kho.da_chay("2026-12-20")
    kho.ngay(CHU_NHAT)
    lc = kho.chay("tai", "ket-luan").lan_chay
    assert lc.thieu.keys() == {"buoc:su-kien"}


def test_in_khoang_trong_va_ngay_so_voi(kho):
    kho.da_chay("2026-12-20")
    kq = kho.da_chay("2027-01-10")
    assert "2026-12-20" in kq.chu
    assert kq.dong("2026-12-27, 2027-01-03")


def test_nhat_ky_cu_hong_thi_khong_ket_luan(kho):
    kho.da_chay("2026-12-20")
    (kho.goc / "lanchay/2026-12-20.json").write_text("{")
    kho.ngay(CHU_NHAT)
    kq = kho.chay("tai", "su-kien", "ket-luan")
    assert kq.ma_thoat == 1 and "2026-12-20.json" in kq.chu and kq.lan_chay is None


# --- kiem-lan-chay ---


@pytest.mark.parametrize(
    "da_chay, hom_nay, ma_thoat, chu_nhat",
    [
        ("2026-12-27", "2026-12-27", 0, "2026-12-27"),
        ("2026-12-27", "2026-12-28", 0, "2026-12-27"),
        ("2026-12-28", "2026-12-29", 0, "2026-12-27"),
        ("2026-12-26", "2026-12-28", 1, "2026-12-27"),
        ("2026-12-27", "2027-01-04", 1, "2027-01-03"),
    ],
)
def test_kiem_lan_chay_noi_ro_chu_nhat_nao(kho, da_chay, hom_nay, ma_thoat, chu_nhat):
    kho.da_chay(da_chay)
    kho.ngay(hom_nay)
    kq = kho.lenh("kiem-lan-chay")
    assert kq.ma_thoat == ma_thoat and chu_nhat in kq.chu


def test_kiem_lan_chay_khong_tinh_ban_chua_hoan_tat(kho):
    kho.chay("tai", "ket-luan")
    kho.ngay("2026-12-28")
    assert kho.lenh("kiem-lan-chay").ma_thoat == 1
