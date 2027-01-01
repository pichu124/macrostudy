"""Dựng trang đọc (một tệp HTML) từ những gì có trong repo. Không ghi gì ngoài tệp đích."""

import html
import json
import re
from collections.abc import Callable
from dataclasses import asdict, replace
from datetime import date, timedelta
from itertools import groupby
from pathlib import Path

import yaml

from macrostudy.chuoi import (
    LoiKhuonMau,
    doc,
    doc_mo_ta,
    doc_yaml,
    la_chu,
    ngay_dau,
    ngay_dau_bat_ky,
    so_hien_hanh,
)
from macrostudy.dubao import DU_DE_KET_LUAN, DuBao, dem_doc_lap, doc_cham, doc_du_bao
from macrostudy.kichban import (
    TEN_NOI,
    cac_ban,
    dau_hieu_toi_han,
    doc_kich_ban,
    xet_dau_hieu,
)
from macrostudy.nhantrang import (
    AI_CHAM,
    BAC,
    CACH_DO,
    CHAC_CUA_NGAY,
    HIEN_NAY,
    MUI_TEN,
    NGUON,
    NHOM_SO_LIEU,
    NHOM_SU_KIEN,
    NHOM_THE,
    SO_CHINH,
    TEN_DAU_HIEU,
    TEN_QUAN_HE,
)
from macrostudy.phien import cac_lan_hoan_tat_truoc, doc_lan_chay, thieu_gi
from macrostudy.sukien import con_da_doi_chieu, doc_bang_chung, doc_su_kien, moc_da_toi, xet_su_kien

THE = {ma: (cho, ten) for _, ds in NHOM_THE for ma, cho, ten, _ in ds}
CAU_NGAN = {ma: cau for _, ds in NHOM_THE for ma, _, _, cau in ds}
_THAY_MA = "Số nhỏ cạnh câu: bấm vào để xem nguồn."


def dung(goc: Path, hom_nay: date, dich: Path) -> str:
    """Ghi trang ra `dich`, trả một dòng tóm tắt."""
    trang = _Trang(goc, hom_nay)
    chu = trang.dung()
    dich.parent.mkdir(parents=True, exist_ok=True)
    dich.write_text(chu, "utf-8")
    return f"{len(chu.encode()) // 1024} KB, {len(trang.nguon)} nguồn, {len(trang.su_kien)} sự kiện"


# --- Cách viết ---


def esc(x: object) -> str:
    return html.escape(str(x), quote=True)


def _nhung(x: object) -> str:
    """JSON đặt được trong thẻ script: không còn dấu < nào để trình duyệt đọc thành thẻ."""
    return json.dumps(x, ensure_ascii=False).replace("<", "\\u003c")


def viet_so(x: float, le: int | None = None) -> str:
    chu = f"{x:,.{le}f}" if le is not None else f"{x:,.10f}".rstrip("0").rstrip(".")
    return chu.translate(str.maketrans(",.-", ".,−"))


def viet_ngay(ky: object) -> str:
    phan = str(ky)[:10].split("-")
    if len(phan) == 3:
        return f"{int(phan[2])}/{int(phan[1])}/{phan[0]}"
    if len(phan) == 2 and phan[1].startswith("Q"):
        return f"quý {phan[1][1]}/{phan[0]}"
    return f"tháng {int(phan[1])}/{phan[0]}" if len(phan) == 2 else str(ky)


def kem_don_vi(so: str, don_vi: str) -> str:
    return f"{so}{'' if don_vi[:1] == '%' else ' '}{don_vi}"


def _gon(x: object) -> str:
    return " ".join(str(x or "").split())


def _sach(chu: object) -> str:
    """Bỏ mã nội bộ khỏi lời ghi của sổ tính, để người thường đọc được."""
    chu = re.sub(r"\s*\((?:xem )?[xc]\d\d(?:, [xc]\d\d)*\)", "", str(chu or ""))
    chu = re.sub(r"\b[xc]\d\d\b", "một nguồn khác", chu)
    chu = re.sub(r", như 5_\w+|\(chuỗi F(?:_yoy)?\) |(?<=Finhay) (?:vn|us)-[a-z-]+", "", chu)
    chu = chu.replace("VAT", "thuế giá trị gia tăng").replace("mức MFN", "mức ưu đãi")
    # Chỉ đổi kỳ viết kiểu 2026-12 hay 2026-12-25, không đổi đuôi của 31/12/2025-18/12/2026.
    ky = r"20\d\d-(?:0[1-9]|1[0-2])(?:-(?:0[1-9]|[12]\d|3[01]))?(?![\d-])"
    chu = re.sub(rf"(?<![\d/-])({ky})/({ky})", r"\1 tới \2", chu)
    return re.sub(rf"(?<![\d/-]){ky}", lambda m: viet_ngay(m[0]).removeprefix("tháng "), chu)


def _bac(x: str) -> str:
    n, ten = BAC[x]
    o = "".join(f"<i{' class=co' if k < n else ''}></i>" for k in range(4))
    return f'<span class="bac" role="img" aria-label="{ten}, bậc {n} trên 4">{o}</span> {ten}'


def _muc(chu: str) -> str:
    """Mỗi tiêu đề cấp hai thành một hàng hai cột."""
    dau, *phan = re.split(r"(?=<h2>)", chu)
    ra = f'<div class="muc"><div></div><div>{dau}</div></div>' if dau.strip() else ""
    for x in phan:
        ten, _, than = x.partition("</h2>")
        ra += f'<section class="muc">{ten}</h2><div>{than}</div></section>'
    return ra


def _bang(dau: list[str], hang: list[list[str]], lop: str = "stack", kieu: str = "") -> str:
    """Các ô đã là HTML."""
    th = "".join(f"<th>{x}</th>" for x in dau)
    tr = "".join("<tr>" + "".join(f"<td>{o}</td>" for o in h) + "</tr>" for h in hang)
    kieu = f' style="{kieu}"' if kieu else ""
    return f'<table class="{lop}"{kieu}><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>'


class _Trang:
    def __init__(self, goc: Path, hom_nay: date):
        self.goc, self.hom_nay = goc, hom_nay
        self.kho = goc / "docs" / "research"
        self.nguon: dict[str, dict] = {}  # mã -> điều hiện ra khi bấm số nhỏ
        self.bang_chung, self.ket_qua = {}, {}
        for tm in sorted(p for p in self.kho.iterdir() if p.is_dir()):
            if (tm / "bang-chung.json").is_file():
                for r in _doc_json(tm / "bang-chung.json"):
                    self.bang_chung[f"{tm.name}/{r['id']}"] = r
            if (tm / "ket-qua.json").is_file():
                for r in _doc_json(tm / "ket-qua.json")["so"]:
                    self.ket_qua[f"{tm.name}/{r['id']}"] = r
        self.bang_chung_sk = self._doc_thu_muc("bangchung", doc_bang_chung)
        self.su_kien = self._xet_su_kien()
        self.mo_ta = doc_mo_ta(goc / "cauhinh" / "chuoi")
        self.chuoi = {ma: asdict(m) for ma, m in self.mo_ta.items()}
        self.so_lieu = {ma: self._doc_so(ma) for ma in self.chuoi}
        self.the = {}
        for tep in sorted(self.kho.glob("*/the-*.md")):
            y, than = _tach_dau(tep)
            self.the[y["id"]] = (tep.parent.name, y, than)
        if self.the.keys() != THE.keys():
            lech = ", ".join(sorted(self.the.keys() ^ THE.keys()))
            raise LoiKhuonMau(f"thẻ trong docs/research khác bảng tên ở nhantrang.py: {lech}")

    def _doc_thu_muc[T](self, thu_muc: str, doc_tep: Callable[[Path], T]) -> dict[str, T]:
        ra = {}
        for tep in sorted((self.goc / thu_muc).glob("*.yaml")):
            try:
                ra[tep.stem] = doc_tep(tep)
            except LoiKhuonMau as loi:
                raise LoiKhuonMau(f"{thu_muc}/{loi}") from None
        return ra

    def _xet_su_kien(self) -> dict[str, dict]:
        """Mã -> sự kiện, với giai đoạn mà bằng chứng cho phép vào ngày dựng trang."""
        bc = {
            ma: b if con_da_doi_chieu(b) else replace(b, trang_thai="chi_thay_tom_tat")
            for ma, b in self.bang_chung_sk.items()
        }
        cac_lan = cac_lan_hoan_tat_truoc(self.goc / "lanchay", self.hom_nay)
        ra = {}
        for ma, sk in self._doc_thu_muc("sukien", doc_su_kien).items():
            if la := [x for x in sk.bang_chung if x not in bc]:
                raise LoiKhuonMau(f"sukien/{ma}.yaml: không có bằng chứng {', '.join(la)}")
            xet = xet_su_kien(sk, bc, cac_lan, self.hom_nay)
            giai_doan = xet.giai_doan or xet.giai_doan_xet_moc or sk.giai_doan
            chua = ""
            if giai_doan == "da_ban_hanh" and (moc := moc_da_toi(sk, self.hom_nay)):
                giai_doan = "het_han" if "hết hạn" in moc else "co_hieu_luc"
                chua = "Đã tới ngày ghi trong văn bản; app chưa kiểm lại xem có bị lùi ngày không."
            elif xet.thieu or giai_doan not in (sk.giai_doan, "het_han"):
                chua = "App chưa xác nhận xong giai đoạn này bằng văn bản gốc."
            ra[ma] = asdict(sk) | {"giai_doan": giai_doan, "chua": chua}
        return ra

    def _doc_so(self, ma: str) -> list[dict]:
        """Mỗi kỳ một số: số đang được dùng, như khi chương trình in số mới nhất."""
        cac_diem = [d for d in doc(ma, self.goc / "dulieu") if d.trang_thai == "nhan"]
        cac_diem.sort(key=lambda d: d.ky)
        return [
            asdict(so_hien_hanh(self.mo_ta[ma], list(nhom)))
            for _, nhom in groupby(cac_diem, key=lambda d: d.ky)
        ]

    # --- Nguồn ---

    def ghi_nguon(self, ma: str) -> str:
        """Ghi mã này vào bảng nguồn, trả lại mã."""
        if ma in self.nguon:
            return ma
        if ma.startswith("sk:"):
            sk = self.su_kien.get(ma[3:])
            if sk is None:
                raise LoiKhuonMau(f"không có sự kiện {ma[3:]}")
            self.nguon[ma] = {"t": sk["ten"], "s": self.ten_su_kien(sk["thay_doi"])}
        elif "@" in ma:
            self.nguon[ma] = self._nguon_so_lieu(*ma.split("@", 1))
        elif ma in self.bang_chung:
            r = self.bang_chung[ma]
            self.nguon[ma] = {
                "t": r["khang_dinh"], "q": r.get("trich_nguyen_van", ""),
                "u": r.get("dia_chi", ""), "n": r.get("nguon_goc", ""),
                "d": viet_ngay(r.get("ngay_lay", "")), "ok": r["trang_thai"] == "da_mo_nguon",
                "k": _sach(r.get("khong_chung_minh")),
            }  # fmt: skip
        elif ma in self.ket_qua:
            self.nguon[ma] = self._nguon_tinh(ma, self.ket_qua[ma])
        else:
            raise LoiKhuonMau(f"không có nguồn mang mã {ma}")
        return ma

    def _nguon_so_lieu(self, ma: str, ky: str) -> dict:
        r = next((r for r in self.so_lieu.get(ma, []) if r["ky"] == ky), None)
        if r is None:
            raise LoiKhuonMau(f"kho chưa có số {ma} kỳ {ky}")
        m = self.chuoi[ma]
        so = kem_don_vi(viet_so(round(float(r["gia_tri"]), 2)), m["don_vi"])
        ten = NGUON.get(r["nguon"], r["nguon"])
        return {"t": f"{m['ten']}: {so}", "s": f"{viet_ngay(ky)}. Nguồn: {ten}."}

    def _nguon_tinh(self, ma: str, r: dict) -> dict:
        def so(x: float) -> str:
            return viet_so(x, 0 if abs(r["gia_tri"] or 0) >= 100 else 2)

        khoang = r.get("khong_chac") or {}
        h = ""
        if khoang.get("thap") is not None and khoang.get("cao") is not None:
            h = f"{so(khoang['thap'])} tới {so(khoang['cao'])} ({khoang.get('kieu', '')})"
        t = "Tính từ số lấy qua Finhay hoặc SSI, không lưu vào kho công khai"
        if r.get("gia_tri") is not None:
            t = f"Kết quả tính: {so(r['gia_tri'])} {r['don_vi']}"
        nhom, _, con = ma.partition("/")
        e = ""
        if nhom == "gia-xang-cpi":
            e = next((loi for dau, loi in CACH_DO.items() if con.startswith(dau)), "")
        return {"t": t, "c": _sach(r.get("cach")), "e": e, "p": _sach(r.get("ky")), "h": h,
                "g": _sach(r.get("ghi_chu"))}  # fmt: skip

    def ten_su_kien(self, chu: object) -> str:
        """Thay mã sự kiện nằm trong câu bằng tên của nó."""
        cac_ma = sorted(map(re.escape, self.su_kien), key=len, reverse=True)
        return re.sub(
            "|".join(cac_ma) or "(?!)", lambda m: f'"{self.su_kien[m[0]]["ten"]}"', _gon(chu)
        )

    # --- Cả trang ---

    def dung(self) -> str:
        cac_the = "".join(self._mot_the(ma) for ma in THE)
        khac, ds_bai, ds_nganh, ds_nuoc = self._bai_nganh_nuoc()
        xang = self._trang_xang()
        phan = {
            **self._trang_chu(),
            **xang,
            "BAI": self._bai_gia_ca(),
            "CAC_THE": cac_the + khac,
            "NGHIEN_CUU": self._nghien_cuu(ds_bai, ds_nganh, ds_nuoc),
            "BAN_DO": self._ban_do(),
            "SO_THE": str(len(THE)),
            "SU_KIEN": self._su_kien(),
            "LICH": self._lich(),
            "SO_SK": str(len(self.su_kien)),
            "SO_LIEU": self._bang_so_lieu(),
            "SO_CHUOI": str(len(self.chuoi)),
            **self._du_bao(),
            "NGAY": viet_ngay(self.hom_nay),
        }
        cac_cho = [cho for cho, _ in THE.values()] + [cho for cho, _ in ds_bai[1:] + ds_nganh + ds_nuoc]
        phan["MOI_V"] = _nhung(cac_cho)[1:-1]
        phan["NGUON"] = _nhung(self.nguon)
        khuon = (self.goc / "trang" / "khuon.html").read_text("utf-8")
        cho = set(re.findall(r"\{\{(\w+)\}\}", khuon))
        if cho != phan.keys():
            lech = ", ".join(sorted(cho ^ phan.keys()))
            raise LoiKhuonMau(f"trang/khuon.html lệch với trang.py: {lech}")
        return re.sub(r"\{\{(\w+)\}\}", lambda m: phan[m[1]], khuon)

    # --- Trang chủ ---

    def _trang_chu(self) -> dict[str, str]:
        cac_tin = cac_ban(self.goc / "bantin", ".md", self.hom_nay)
        cac_buc = cac_ban(self.goc / "buctranh", ".md", self.hom_nay)
        cac_bo = cac_ban(self.goc / "kichban", ".yaml", self.hom_nay)
        for ten, ds in (("bantin", cac_tin), ("buctranh", cac_buc), ("kichban", cac_bo)):
            if not ds:
                raise LoiKhuonMau(f"chưa có tệp nào trong {ten}/")
        tin = cac_tin[-1].read_text("utf-8")
        if not (m := re.match(r"\s*# (.+)\n", tin)):
            raise LoiKhuonMau(f"bantin/{cac_tin[-1].name}: dòng đầu phải là '# ' và một câu")
        tin, _, moc_khac = tin[m.end() :].partition("## Mốc khác")
        chu = _Chu(self)
        buc = re.sub(r"\A\s*# .*\n", "", cac_buc[-1].read_text("utf-8"))
        o_buc = "".join(
            f"<section><h3>{esc(ten)}</h3>{chu.khoi(than)}</section>"
            for ten, than in re.findall(r"^## ([^\n]+)\n(.*?)(?=^## |\Z)", buc, re.M | re.S)
        )
        return {
            "TIEU_DE": chu.dong(m[1]),
            "TRANG_THAI": esc(self._trang_thai()),
            "NGAY_TIN": viet_ngay(cac_tin[-1].stem),
            "BAN_TIN": _muc(chu.khoi(tin)),
            "NGAY_BUC": viet_ngay(cac_buc[-1].stem),
            "BUC_TRANH": o_buc,
            "MOC": self._moc(moc_khac, chu),
            "SO_CHINH": self._so_chinh(),
            **self._kich_ban(cac_bo[-1]),
        }

    def _trang_thai(self) -> str:
        cac_lan = cac_ban(self.goc / "lanchay", ".json", self.hom_nay)
        if not cac_lan:
            return "Chưa có lần chạy hằng tuần nào được ghi"
        lc = doc_lan_chay(cac_lan[-1])
        ngay, thieu = f"Lần chạy {viet_ngay(lc.ngay)}", len(thieu_gi(lc))
        if not lc.hoan_tat:
            return f"{ngay}: chưa chạy xong"
        if lc.thay_doi:  # xét trước phần thiếu, như phien.ket_luan
            them = f", thiếu {thieu} nguồn" if thieu else ""
            return f"{ngay}: có {len(lc.thay_doi)} thay đổi{them}"
        if thieu or not lc.bat_buoc:
            return f"{ngay}: chưa đủ dữ liệu, thiếu {thieu} nguồn"
        if not lc.so_voi:
            return f"{ngay}: lần đầu, chưa có gì để so"
        return f"{ngay}: không có thay đổi được ghi"

    def _moc(self, moc_khac: str, chu: "_Chu") -> str:
        moc = []
        for dong in re.findall(r"^- (.+)$", moc_khac, re.M):
            m = re.match(r"\*\*(\d+)/(\d+)/(\d{4}):\*\* (.+)", dong)
            if not m:
                raise LoiKhuonMau(
                    f'bantin, mục Mốc khác: "{dong[:40]}" phải có dạng **3/1/2027:** việc'
                )
            ngay = ngay_dau(f"{m[3]}-{int(m[2]):02}-{int(m[1]):02}", "ngay")
            if ngay is None:
                raise LoiKhuonMau(f'bantin, mục Mốc khác: "{dong[:40]}" có ngày không có thật')
            moc.append((ngay, f"<p>{chu.dong(m[4][0].upper() + m[4][1:])}</p>"))
        for sk in self.su_kien.values():
            if sk["giai_doan"] == "bi_thay_the":
                continue
            nhap = " <small>mới là đề xuất</small>" if sk["giai_doan"] == "de_xuat" else ""
            for truong, viec in (("ngay_hieu_luc", "Bắt đầu"), ("ngay_het_han", "Hết hạn")):
                if not (ngay := ngay_dau_bat_ky(sk[truong])):
                    continue
                sau = sk["sau_khi_het_han"] if truong == "ngay_het_han" else ""
                them = f"<p><strong>Sau đó:</strong> {esc(self.ten_su_kien(sau))}</p>" if sau else ""
                doi = esc(self.ten_su_kien(sk["thay_doi"]))
                moc.append((ngay, f"<details><summary>{viec}: {esc(sk['ten'])}{nhap}</summary>"
                            f"<p>{doi}</p>{them}</details>"))  # fmt: skip
        ngay_viec: dict[date, str] = {}
        for ngay, viec in sorted((m for m in moc if m[0] >= self.hom_nay), key=lambda m: m[0]):
            ngay_viec[ngay] = ngay_viec.get(ngay, "") + viec
        dong = [f"<li>{_ngay_moc(n)}<div>{viec}</div></li>" for n, viec in ngay_viec.items()]
        gan = sum((n - self.hom_nay).days <= 30 for n in ngay_viec)
        ra = f'<ol class="moc">{"".join(dong[:gan])}</ol>'
        if dong[gan:]:
            ra += (f'<details class="xa"><summary>Xa hơn 30 ngày: {len(dong) - gan} ngày có việc</summary>'
                   f'<ol class="moc">{"".join(dong[gan:])}</ol></details>')  # fmt: skip
        return ra

    def _moi_nhat(self, ma: str) -> dict | None:
        ds = self.so_lieu.get(ma)
        return max(ds, key=lambda r: ngay_dau_bat_ky(r["ky"])) if ds else None

    def _so_chinh(self) -> str:
        ra = ""
        for ma, ten in SO_CHINH.items():
            if r := self._moi_nhat(ma):
                so = f"<b>{viet_so(round(float(r['gia_tri']), 2))}</b>"
                ra += (f'<a href="#so-lieu"><span>{ten}</span>'
                       f"<span>{kem_don_vi(so, esc(self.chuoi[ma]['don_vi']))}</span>"
                       f"<small>{viet_ngay(r['ky'])}</small></a>")  # fmt: skip
        return ra

    def _lich(self) -> str:
        """Lịch cả năm: các mốc trong lich/moc.yaml cộng ngày bắt đầu, ngày hết hạn của sự kiện."""
        lich = doc_yaml(self.goc / "lich" / "moc.yaml")
        moc = []
        for m in lich["moc"]:
            if m.get("su_kien") and m["su_kien"] not in self.su_kien:
                raise LoiKhuonMau(f"lich/moc.yaml: không có sự kiện {m['su_kien']}")
            chua = CHAC_CUA_NGAY[m.get("chac", "da_mo")]
            if re.match("https://", m.get("nguon") or ""):
                chua += f' <a href="{esc(m["nguon"])}" target="_blank" rel="noopener">Nguồn</a>'
            if not (ngay := ngay_dau(m["ngay"], "ngay")):
                raise LoiKhuonMau(f"lich/moc.yaml: ngày {m['ngay']!r} không có thật")
            moc.append((ngay, esc(m["viec"]), m["cham"], m["ai"], chua))
        if la := lich["su_kien"].keys() - self.su_kien.keys():
            raise LoiKhuonMau(f"lich/moc.yaml: không có sự kiện {', '.join(sorted(la))}")
        for ma, sk in self.su_kien.items():
            if sk["giai_doan"] == "bi_thay_the":
                continue
            them = lich["su_kien"].get(ma, {"cham": "", "ai": []})
            de_xuat = "Mới là đề xuất, chưa ký." if sk["giai_doan"] == "de_xuat" else ""
            for truong, viec in (("ngay_hieu_luc", "Bắt đầu"), ("ngay_het_han", "Hết hạn")):
                if ngay := ngay_dau_bat_ky(sk[truong]):
                    ten = f"{viec}: {esc(sk['ten'])}"
                    moc.append((ngay, ten, them["cham"], them["ai"], de_xuat))
        thang: dict[tuple[int, int], dict[date, str]] = {}
        for ngay, viec, cham, ai, chua in sorted(moc, key=lambda m: m[0]):
            if ngay < self.hom_nay:
                continue
            nhan = " · ".join(AI_CHAM[a] for a in ai)
            phu = f'<p class="mo">{" ".join(filter(None, (nhan and nhan + ".", chua)))}</p>'
            cac_ngay = thang.setdefault((ngay.year, ngay.month), {})
            cac_ngay[ngay] = cac_ngay.get(ngay, "") + (
                f'<div class="viec" data-ai="{" ".join(ai)}"><h3>{viec}</h3>'
                f"{f'<p>{esc(cham)}</p>' if cham else ''}{phu}</div>"
            )
        nut = "".join(
            f'<button class="nut" type="button" data-loc="{a}" aria-pressed="{str(not a).lower()}">'
            f"{ten}</button>"
            for a, ten in (("", "Tất cả"), *AI_CHAM.items())
        )
        deu = "".join(f"<li>{esc(d)}</li>" for d in lich["deu_dan"])
        than = "".join(
            f'<details class="thang" id="thang-{n}-{t}"{" open" if k < 2 else ""}>'
            f'<summary><h2>Tháng {t}/{n}</h2></summary><ol class="moc">'
            + "".join(f"<li>{_ngay_moc(ngay)}<div>{ds}</div></li>" for ngay, ds in cac_ngay.items())
            + "</ol></details>"
            for k, ((n, t), cac_ngay) in enumerate(thang.items())
        )
        nhay = _muc_luc(
            [(f"thang-{n}-{t}", f"Tháng {t}" if n == 2027 else f"Tháng {t}/{n}") for n, t in thang]
        )
        return (f'<div class="loc" role="group" aria-label="Lọc theo việc chạm tới">{nut}</div>{nhay}'
                f"{than}<h2>Đều đặn mỗi tháng</h2><ul>{deu}</ul>")  # fmt: skip

    def _kich_ban(self, tep: Path) -> dict[str, str]:
        bo, chu = doc_kich_ban(tep), _Chu(self)
        thanh = than = ""
        for kb in bo.kich_ban:
            thanh += (f'<li style="--p:{kb.xac_suat}"><a href="#hom-nay" data-toi="kb-{esc(kb.id)}">'
                      f'<b class="lon">{kb.xac_suat}%</b><span>{esc(kb.ten)}</span></a></li>')  # fmt: skip
            dau = "".join(
                f"<li>{esc(dh.neu)}. <span class='mo'>Kiểm {viet_ngay(dh.ngay_kiem)}, "
                f"{TEN_DAU_HIEU[xet_dau_hieu(dh, self.goc / 'dulieu', self.hom_nay)]}</span></li>"
                for dh in sorted(kb.dau_hieu, key=lambda dh: dh.ngay_kiem)
            )
            neu = "".join(
                f"<div><dt>{ten}</dt><dd>{chu.dong(kb.neu_xay_ra[noi])}</dd></div>"
                for noi, ten in TEN_NOI.items()
                if noi in kb.neu_xay_ra
            )
            lk = ", ".join(f'<a href="#{THE[ma][0]}">{esc(THE[ma][1])}</a>' for ma in kb.the)
            than += (
                f'<article id="kb-{esc(kb.id)}"><h3><b class="lon">{kb.xac_suat}%</b> {esc(kb.ten)}</h3>'
                f"<p>{chu.dong(_gon(kb.mo_ta))}</p>"
                + (f"<p><strong>Dấu hiệu đang tới gần</strong></p><ul>{dau}</ul>" if dau else "")
                + (f'<details><summary>Nếu xảy ra thì sao</summary><p class="mo">Để suy nghĩ, chưa phải'
                   f' kế hoạch.</p><dl class="neu">{neu}</dl></details>' if neu else "")
                + "<details><summary>Tính là xảy ra khi nào, vì sao chừng ấy phần trăm</summary>"
                f"<p><strong>Tính là xảy ra khi:</strong> {chu.dong(_gon(kb.dinh_nghia))}</p>"
                f"<p><strong>Vì sao chừng ấy:</strong> {chu.dong(_gon(kb.vi_sao_xac_suat))}</p>"
                f"<p><strong>Bác bỏ khi:</strong> {chu.dong(_gon(kb.bac_bo))}</p>"
                + (f"<p>Dựa trên thẻ: {lk}.</p>" if lk else "")
                + "</details></article>"
            )  # fmt: skip
        toi = sum(
            ket == "co" for _, _, ket in dau_hieu_toi_han(bo, self.goc / "dulieu", self.hom_nay)
        )
        return {
            "KB_THANH": thanh,
            "KB_THAN": than,
            "KB_HAN": viet_ngay(bo.han),
            "KB_NGAY": viet_ngay(bo.ngay),
            "KB_TOI": f" {toi} dấu hiệu đã xảy ra." if toi else "",
        }

    # --- Kho nghiên cứu ---

    def _mot_the(self, ma: str) -> str:
        nhom, y, than = self.the[ma]
        chu = _Chu(self, nhom)
        qh = "".join(map(_quan_he, y["quan_he"]))
        than = re.sub(
            r"(?:Mã trong ngoặc vuông|Trong ngoặc vuông là mã|Mã e là bằng chứng)"
            r"(?:\*\*sau khi\*\*|\([^)]*\)|[^.\n(])*\.",
            _THAY_MA,
            re.sub(r"\A\s*# .*\n", "", than),
        )
        mo = "".join(f"<li>{esc(x)}</li>" for x in y["cau_hoi_mo"])
        mo = (f"<h2>Câu hỏi còn mở</h2><ul>{mo}</ul>"
              f"<p>Xem lại thẻ này trước {viet_ngay(y['xem_lai_truoc'])}.</p>")  # fmt: skip

        def noi(cac_ma: list[str]) -> str:
            return "".join(f'<a href="#{THE[i][0]}">{esc(THE[i][1])}</a>' for i in cac_ma)

        vao = noi([i for i, (_, x, _) in self.the.items() if ma in x["noi_toi"]])
        day = f'<div class="day-n">{vao}</div>→' if vao else ""
        day += f'<span aria-current="true">{esc(THE[ma][1])}</span>'
        day += f'→<div class="day-n">{noi(y["noi_toi"])}</div>' if y["noi_toi"] else ""
        day = f'<div class="day">{day}</div>' if "→" in day else '<div class="day"></div>'
        return (
            f'<main id="v-{THE[ma][0]}"><section class="band"><p class="mo">'
            f'<a href="#nghien-cuu">Tất cả thẻ</a> · <a href="#ban-do">Bản đồ</a></p>'
            f'<h1>{esc(y["ket_qua"])}</h1><p class="ngan">{esc(CAU_NGAN[ma])}</p>'
            f'{day}<div class="qh">{qh}</div></section>'
            f'<section class="band soft"><div class="doc">{_muc(chu.khoi(than) + mo)}</div></section></main>'
        )

    def _bai_nganh_nuoc(self) -> tuple[str, list, list, list]:
        ra, ds_bai, ds_nganh, ds_nuoc = "", [], [], []
        noi = {"bai": ds_bai, "nganh": ds_nganh, "nuoc": ds_nuoc}
        tieu = (self.kho / "gia-xang-cpi" / "bai-gia-ca.md").read_text("utf-8").splitlines()[0]
        ds_bai.append(("bai-viet", tieu.removeprefix("# ")))
        for tep in [t for dau in noi for t in sorted(self.kho.glob(f"*/{dau}-*.md"))]:
            if tep.name == "bai-gia-ca.md":
                continue
            than, y, o = tep.read_text("utf-8"), {}, ""
            la_nuoc = tep.name.startswith("nuoc-")
            if la_nuoc:
                y, than = _tach_dau(tep)
                o = _bang(["Chỉ số", "Mới nhất", "Kỳ"], [_chi_so(x) for x in y["chi_so"]],
                          kieu="max-width:900px;margin:20px 0 0")  # fmt: skip
            than = re.sub(r"(?:Mã trong|Trong) ngoặc vuông(?:\([^)]*\)|[^.\n(])*\.", _THAY_MA, than)
            tieu = re.search(r"^# (.*)", than, re.M)[1]
            than = re.sub(r"\A\s*# .*\n", "", than)
            noi[tep.name.split("-")[0]].append((tep.stem, y.get("ten") or tieu))
            cap = f" · cập nhật {viet_ngay(y['cap_nhat'])}" if y else ""
            ra += (
                f'<main id="v-{tep.stem}"><section class="band"><p class="mo">'
                f'<a href="#nghien-cuu">Nghiên cứu</a>{cap}</p><h1>{esc(tieu)}</h1>{o}</section>'
                f'<section class="band soft"><div class="doc">'
                f"{_muc(_Chu(self, tep.parent.name).khoi(than))}</div></section></main>"
            )
        return ra, ds_bai, ds_nganh, ds_nuoc

    def _nghien_cuu(self, ds_bai: list, ds_nganh: list, ds_nuoc: list) -> str:
        ds_bai = [*ds_bai, ("xang-2027", "Giá xăng từ 1/1/2027, và ô tính tiền")]
        ra, nhay = "", []
        for ma, ten, ds in (("bai", "Bài dài", ds_bai), ("nganh", "Từng ngành ở Việt Nam", ds_nganh),
                            ("nuoc", "Từng nước", ds_nuoc)):  # fmt: skip
            if not ds:
                continue
            nhay.append((f"kho-{ma}", ten))
            muc = "".join(f'<li><a href="#{cho}">{esc(t)}</a></li>' for cho, t in ds)
            ra += (f'<section class="nhom" id="kho-{ma}"><h2>{ten}</h2>'
                   f'<ul class="ds ds-{ma}">{muc}</ul></section>')  # fmt: skip
        for k, (ten, ds) in enumerate(NHOM_THE):
            hang = ""
            for ma, cho, t, cau in ds:
                cac_ten = TEN_QUAN_HE.get(ma, [])
                tin = "".join(
                    f"<li>{_bac(q['tin_cay_chieu'])}"
                    + (f'<span class="mo">, {esc(cac_ten[i])}</span>' if i < len(cac_ten) else "")
                    + "</li>"
                    for i, q in enumerate(self.the[ma][1]["quan_he"])
                )
                hang += (f'<li><h3><a href="#{cho}">{esc(t)}</a></h3><p>{esc(cau)}</p>'
                         f"<ul>{tin}</ul></li>")  # fmt: skip
            nhay.append((f"kho-the-{k}", ten))
            ra += (f'<section class="nhom" id="kho-the-{k}"><h2>{ten}</h2>'
                   f'<ul class="kho">{hang}</ul></section>')  # fmt: skip
        return _muc_luc(nhay) + ra

    def _ban_do(self) -> str:
        """Chọn một thẻ, thấy cái gì kéo nó và nó kéo cái gì; trang tự vẽ từ `data-noi`."""
        co = {(a, b) for a, (_, y, _) in self.the.items() for b in y["noi_toi"]}
        if co != MUI_TEN.keys():
            lech = ", ".join(f"{a} → {b}" for a, b in sorted(co ^ MUI_TEN.keys()))
            raise LoiKhuonMau(f"nối giữa các thẻ khác bảng MUI_TEN ở nhantrang.py: {lech}")
        so_noi = {ma: sum(ma in cap for cap in co) for ma in THE}
        dau = max(THE, key=lambda ma: so_noi[ma])
        chon = "".join(
            f'<optgroup label="{esc(ten)}">'
            + "".join(
                f'<option value="{cho}"{" selected" if ma == dau else ""}>{esc(t)}</option>'
                for ma, cho, t, _ in ds
                if so_noi[ma]
            )
            + "</optgroup>"
            for ten, ds in NHOM_THE
            if any(so_noi[ma] for ma, *_ in ds)
        )
        noi = [
            [
                THE[a][0],
                THE[b][0],
                "cùng chiều" if chieu == "+" else "ngược chiều",
                _bac(tin),
                BAC[tin][0],
            ]
            for (a, b), (chieu, tin) in MUI_TEN.items()
        ]
        hang = [
            [f"{esc(THE[a][1])} → {esc(THE[b][1])}", chieu, bac]
            for (a, b), (_, _, chieu, bac, _) in zip(MUI_TEN, noi, strict=True)
        ]
        le = [f'<a href="#{THE[ma][0]}">{esc(THE[ma][1])}</a>' for ma in THE if not so_noi[ma]]
        rieng = f"<p>Chưa nối với thẻ nào: {', '.join(le)}.</p>" if le else ""
        return (
            f'<div class="tinh"><label>Chọn một thẻ<select id="chon-the">{chon}</select></label></div>'
            f'<div class="so-do" data-noi="{esc(json.dumps(noi, ensure_ascii=False))}"></div>{rieng}'
            f"<details><summary>Xem cả {len(noi)} mối nối</summary>"
            f'<div style="max-width:820px">{_bang(["Từ đâu tới đâu", "Chiều", "Tin về hướng"], hang)}</div>'
            "</details>"
        )

    # --- Giá xăng, giá cả ---

    def _trang_xang(self) -> dict[str, str]:
        d = _doc_json(self.goc / "trang" / "xang-2026.json")
        return {
            "K1": viet_so(d["pa"][0]["e10"]),
            "DATA": _nhung(d),
        }

    def _bai_gia_ca(self) -> str:
        chu = _Chu(self, "gia-xang-cpi")
        bai = (self.kho / "gia-xang-cpi" / "bai-gia-ca.md").read_text("utf-8")
        bai = re.sub(r"Trong ngoặc vuông là mã bằng chứng[^.]*\.", _THAY_MA, bai)
        tieu, _, bai = bai.partition("\n")
        dau, moc, sau = bai.partition("## Đầu năm")
        dau = dau.replace("**Tóm tắt ba dòng**", "")
        hinh = (self.goc / "trang" / "hinh-cpi.html").read_text("utf-8")
        return (
            f'<section class="band"><h1>{esc(tieu.removeprefix("# "))}</h1>'
            f'<div class="tom">{chu.khoi(dau)}</div></section>{hinh}'
            f'<section class="band"><div class="doc">{_muc(chu.khoi(moc + sau))}</div></section>'
        )

    # --- Sự kiện, số liệu, dự báo ---

    def _su_kien(self) -> str:
        ra, nhay, con = "", [], dict(self.su_kien)
        nhom = {sk["giai_doan"]: "Khác" for sk in con.values() if sk["giai_doan"] not in NHOM_SU_KIEN}
        for giai_doan, ten in (NHOM_SU_KIEN | nhom).items():
            ds = [sk for sk in con.values() if sk["giai_doan"] == giai_doan]
            for sk in ds:
                del con[sk["id"]]
            # Hai nhóm này luôn có chỗ: trang tự chuyển sự kiện sang khi tới ngày của người đọc.
            if ds or giai_doan in ("co_hieu_luc", "het_han"):
                ds.sort(key=lambda sk: sk["ngay_hieu_luc"] or "9")
                than = "".join(map(self._mot_su_kien, ds))
                nhay.append((f"sk-{giai_doan}", f"{ten} ({len(ds)})"))
                an = "" if ds else " hidden"
                ra += (f'<section class="nhom" id="sk-{esc(giai_doan)}"{an}><h2>{ten} <small>{len(ds)}</small>'
                       f"</h2><div>{than}</div></section>")  # fmt: skip
        return _muc_luc(nhay) + ra

    def _mot_su_kien(self, sk: dict) -> str:
        for ma in sk["bang_chung"]:
            r = asdict(self.bang_chung_sk[ma])
            self.nguon[ma] = {
                "t": r["khang_dinh"], "q": r["doan_trich"], "u": r["url"], "n": r["nguon_goc"],
                "d": viet_ngay(r["ngay_lay"]), "ok": r["trang_thai"] == "da_mo_nguon",
            }  # fmt: skip
        du_kien = "dự kiến " if sk["giai_doan"] == "de_xuat" else ""
        dau = [sk["so_hieu"]]
        if sk["ngay_hieu_luc"]:
            dau.append(f"{du_kien}áp dụng từ {viet_ngay(sk['ngay_hieu_luc'])}")
        if sk["ngay_het_han"]:
            dau.append(f"hết hạn {viet_ngay(sk['ngay_het_han'])}")
        dau = " · ".join(filter(None, dau))
        sau = self.ten_su_kien(sk["sau_khi_het_han"])
        doi = []  # ngày trang phải tự chuyển sự kiện sang nhóm khác
        if sk["giai_doan"] == "da_ban_hanh" and (ngay := ngay_dau_bat_ky(sk["ngay_hieu_luc"])):
            doi.append(f"{ngay}:co_hieu_luc")
        if sk["giai_doan"] in ("da_ban_hanh", "co_hieu_luc") and (
            ngay := ngay_dau_bat_ky(sk["ngay_het_han"])
        ):
            doi.append(f"{ngay + timedelta(days=1)}:het_han")
        ngan, them = _cau_dau(self.ten_su_kien(sk["thay_doi"]))
        return (
            f"<article{f' data-doi="{" ".join(doi)}"' if doi else ''}><h3>{esc(sk['ten'])}</h3>"
            + (f'<p class="mo">{esc(dau)}</p>' if dau else "")
            + (f'<p class="chua">{esc(sk["chua"])}</p>' if sk["chua"] else "")
            + f"<p>{esc(ngan)}</p><details><summary>Đọc hết</summary>"
            + (f"<p>{esc(them)}</p>" if them else "")
            + (f"<p><strong>Sau đó:</strong> {esc(sau)}</p>" if sau else "")
            + f"<p><strong>Tác động tới:</strong> {esc(self.ten_su_kien(sk['kenh']))}</p></details>"
            f'<button class="nut" type="button" data-n="{esc(" ".join(sk["bang_chung"]))}">'
            f"Xem {len(sk['bang_chung'])} bằng chứng</button></article>"
        )

    def _bang_so_lieu(self) -> str:
        ra, da_xep = "", {ma for ds in NHOM_SO_LIEU.values() for ma in ds}
        khac = [ma for ma in self.chuoi if ma not in da_xep]
        for ten, ds in (NHOM_SO_LIEU | ({"Khác": khac} if khac else {})).items():
            hang = ""
            for ma in ds:
                m, r = self.chuoi.get(ma), self._moi_nhat(ma)
                if m is None or r is None:
                    hang += f"<li><h3>{esc(m['ten'] if m else ma)}</h3><p>chưa có</p></li>"
                    continue
                so = f"<b>{viet_so(round(float(r['gia_tri']), 2))}</b>"
                hang += (f'<li><h3>{esc(m["ten"])}</h3><p class="gt">{kem_don_vi(so, esc(m["don_vi"]))}</p>'
                         f'<p class="mo">{viet_ngay(r["ky"])}, {esc(NGUON.get(r["nguon"], r["nguon"]))}</p>'
                         f"{_duong(self.so_lieu[ma])}</li>")  # fmt: skip
            ra += f'<section class="nhom"><h2>{ten}</h2><ul class="sl">{hang}</ul></section>'
        return ra

    def _du_bao(self) -> dict[str, str]:
        cac_db = doc_du_bao(self.goc / "dubao" / "dubao.jsonl")
        ds = [asdict(db) | {"ngay_cong_bo": ngay.isoformat()} for db, ngay in cac_db]
        cham = doc_cham(self.goc / "dubao" / "cham.jsonl")
        ket = {k["id"]: k for k in cham}
        tep = self.goc / "dubao" / "giai-thich.yaml"
        vi_sao = doc_yaml(tep) if tep.is_file() and _co_dong_yaml(tep) else {}
        if la := sorted(set(vi_sao) - set(ket)):
            raise LoiKhuonMau(f"dubao/giai-thich.yaml có dự báo chưa chấm: {la}")
        ra = ""
        for d in sorted(ds, key=lambda d: (d["ngay_cong_bo"], d["id"])):
            m = self.chuoi[d["chuoi"]]
            p, n = round(d["xac_suat"] * 100), round(d["xac_suat_nen"] * 100)
            nguong = kem_don_vi(viet_so(d["nguong"]), m["don_vi"])
            chieu = "trên" if d["dieu_kien"][0] == ">" else "dưới"
            k = ket.get(d["id"])
            cham_tu = f"Chấm từ {viet_ngay(d['ngay_cong_bo'])}"
            if k:
                so = kem_don_vi(viet_so(k["so_dung_de_cham"]), m["don_vi"])
                cham_tu = f"Đã chấm: {'xảy ra' if k['dung'] else 'không xảy ra'}, số thật {esc(so)}"
            ra += (
                f"<article><h3>{esc(m['ten'])}: {viet_ngay(d['ky'])} {chieu} {esc(nguong)}</h3>"
                f'<div class="tv" role="img" aria-label="App đoán {p}%, mức nền {n}%">'
                f'<i class="nen" style="left:{n}%"></i><i class="cham" style="left:{p}%"></i></div>'
                f'<p><b>{p}%</b> app đoán <span class="mo">{n}% mức nền, tính từ quá khứ. {cham_tu}'
                f"</span></p>{_vi_sao(k, vi_sao.get(d['id']))}<details><summary>Mức nền tính ra sao</summary>"
                f"<p>{esc(_sach(d['cach_tinh_nen']))}</p></details></article>"
            )
        da_cham = [db for db, _ in cac_db if db.id in ket]
        da = _tong_ket_cham(cham, da_cham) if cham else "Chưa dự báo nào tới hạn chấm."
        return {"DU_BAO": ra, "SO_DB": str(len(ds)), "DA_CHAM": da}


def _doc_json(tep: Path) -> list | dict:
    try:
        return json.loads(tep.read_text("utf-8"))
    except ValueError as loi:
        raise LoiKhuonMau(f"{tep.parent.name}/{tep.name}: không phải JSON hợp lệ") from loi


def _co_dong_yaml(tep: Path) -> bool:
    """Tệp chỉ có dòng chú thích thì coi như chưa có gì."""
    return any(d.strip() and not d.lstrip().startswith("#") for d in tep.read_text("utf-8").splitlines())


def _tach_dau(tep: Path) -> tuple[dict, str]:
    """Tách phần YAML giữa hai dòng --- ở đầu tệp và phần thân."""
    cho = f"{tep.parent.name}/{tep.name}"
    try:
        _, dau, than = tep.read_text("utf-8").split("---\n", 2)
        y = yaml.safe_load(dau)
    except (ValueError, yaml.YAMLError) as loi:
        raise LoiKhuonMau(f"{cho}: phần giữa hai dòng --- ở đầu tệp không đọc được") from loi
    if not isinstance(y, dict):
        raise LoiKhuonMau(f"{cho}: phần giữa hai dòng --- ở đầu tệp không đọc được")
    return y, than


def _ngay_moc(ngay: date) -> str:
    """Ngày, kèm chỗ trống để trang tự điền còn mấy ngày theo ngày người đọc mở."""
    return f'<p class="khi" data-ngay="{ngay}"><time>{viet_ngay(ngay)}</time><small></small></p>'


def _muc_luc(muc: list[tuple[str, str]]) -> str:
    nut = "".join(f'<button type="button" data-toi="{esc(ma)}">{esc(ten)}</button>' for ma, ten in muc)
    return f'<div class="nhay" role="group" aria-label="Tới mục">{nut}</div>'


def _cau_dau(chu: str) -> tuple[str, str]:
    """Tách câu đầu để hiện sẵn, phần còn lại nằm trong mục mở ra."""
    m = re.match(r"(.{25,}?[.!?])\s+(?=[A-ZÀ-Ỹ])(.*)", chu, re.S)
    return (m[1], m[2]) if m else (chu, "")


def _duong(ds: list[dict]) -> str:
    """Đường nhỏ cho chuỗi có từ tám số trở lên, kèm mức thấp nhất và cao nhất."""
    if len(ds) < 8:
        return ""
    ds = sorted(ds, key=lambda r: ngay_dau_bat_ky(r["ky"]))
    so = [float(r["gia_tri"]) for r in ds]
    ngay = [ngay_dau_bat_ky(r["ky"]).toordinal() for r in ds]
    thap, cao = min(so), max(so)
    diem = [
        f"{200 * (n - ngay[0]) / ((ngay[-1] - ngay[0]) or 1):.1f} {44 - 40 * (x - thap) / ((cao - thap) or 1):.1f}"
        for n, x in zip(ngay, so, strict=True)
    ]
    loi = f"Từ {viet_ngay(ds[0]['ky'])}: thấp nhất {viet_so(round(thap, 2))}, cao nhất {viet_so(round(cao, 2))}"
    return (f'<div class="duong"><svg viewBox="0 0 200 48" preserveAspectRatio="none" aria-hidden="true">'
            f'<path d="M{"L".join(diem)}" vector-effect="non-scaling-stroke"/></svg><p class="mo">{loi}</p></div>')  # fmt: skip


def _vi_sao(ket: dict | None, giai_thich: str | None) -> str:
    """Lời giải thích sau khi chấm: vì sao đoán gần hay xa, bài nào phải sửa."""
    if ket is None:
        return ""
    return f"<p>{esc(_gon(giai_thich) or 'Chưa viết vì sao đoán gần hay xa.')}</p>"


def _tong_ket_cham(cham: list[dict], da_cham: list[DuBao]) -> str:
    """Nói bằng lời thường: so với mức nền, app đoán gần hơn mấy lần."""
    hon = sum(k["brier"] < k["brier_nen"] for k in cham)
    kem = sum(k["brier"] > k["brier_nen"] for k in cham)
    chu = f"Đã chấm {len(cham)} dự báo: app đoán gần hơn mức nền {hon} lần, xa hơn {kem} lần"
    if bang := len(cham) - hon - kem:
        chu += f", ngang nhau {bang} lần"
    doc_lap = dem_doc_lap(da_cham)
    if doc_lap >= DU_DE_KET_LUAN:
        return f"{chu}."
    return (
        f"{chu}. Các lời đoán về cùng một lần công bố chỉ tính là một, nên mới có {doc_lap} lần thử"
        f" riêng. Phải đủ {DU_DE_KET_LUAN} lần mới kết luận được app đoán giỏi hay dở, nên giờ chưa"
        " kết luận được."
    )


def _quan_he(q: dict) -> str:
    m, t = q["muc_do"], q["do_tre"] or {"tu": None}
    so = "<b>Chưa đo được chắc</b>"
    if m and m["thap"] is not None:
        so = f"<b>{viet_so(m['thap'])} tới {viet_so(m['cao'])}</b> {esc(m['don_vi'])}"
    if t["tu"] is None:
        tre = "chưa đo được"
    elif t["den"] == 0:
        dau = t["don_vi"][:4].strip(" ,")
        tre = {"ngày": "ngay trong ngày", "quý": "ngay trong quý"}.get(dau, "ngay lập tức")
    else:
        tre = f"{t['tu']} tới {t['den']} {t['don_vi']}"
    muc = _bac(q["tin_cay_muc_do"]) if q["tin_cay_muc_do"] else "chưa đo được nên không chấm"

    def ds(cac_muc: list[str]) -> str:
        return f"<ul>{''.join(f'<li>{esc(x)}</li>' for x in cac_muc)}</ul>"

    return (
        f"<article><h3>{esc(q['nguyen_nhan'])}: {'kéo lên' if q['chieu'] == '+' else 'kéo xuống'}</h3>"
        f'<p class="so">{so}</p><dl><div><dt>Tới sau</dt><dd>{esc(tre)}</dd></div>'
        f"<div><dt>Tin về hướng</dt><dd>{_bac(q['tin_cay_chieu'])}</dd></div>"
        f"<div><dt>Tin về mức độ</dt><dd>{muc}</dd></div>"
        f"<div><dt>Hiện nay</dt><dd>{HIEN_NAY[q['hien_nay']]}</dd></div></dl>"
        f"<details><summary>Đúng khi nào, gãy khi nào</summary><p><strong>Đúng khi</strong></p>"
        f"{ds(q['dung_khi'])}<p><strong>Gãy khi</strong></p>{ds(q['gay_khi'])}</details></article>"
    )


def _chi_so(x: dict) -> list[str]:
    so = viet_so(x["gia_tri"]) if isinstance(x["gia_tri"], (int, float)) else x["gia_tri"]
    return [esc(x["ten"]), kem_don_vi(f"<b>{esc(so)}</b>", esc(x["don_vi"])), esc(x["ky"])]


class _Chu:
    """Đổi chữ có dấu * ** [mã] thành HTML, đánh số nguồn theo thứ tự trong phần đó."""

    def __init__(self, trang: _Trang, nhom: str = ""):
        self.trang, self.nhom, self.so = trang, nhom, 0

    def _ma(self, m: re.Match) -> str:
        ds = [x.strip() for x in m[2].split(",")]
        the = [x.removeprefix("thẻ ") for x in ds if x.startswith("thẻ ")]
        con = [self._day_du(x) for x in ds if not x.startswith("thẻ ")]
        ra = "".join(f' <a href="#{THE[x][0]}">thẻ {THE[x][1]}</a>' for x in the)
        if con:
            self.so += 1
            cac_ma = esc(" ".join(self.trang.ghi_nguon(x) for x in con))
            ra += (f'<button class="ng" type="button" data-n="{cac_ma}"'
                   f' aria-label="Xem nguồn {self.so}">{self.so}</button>')  # fmt: skip
        return m[1] + ra + m[3] if the else f'<span class="nw">{m[1]}{ra}{m[3]}</span>'

    def _day_du(self, ma: str) -> str:
        t = self.trang
        if (
            not self.nhom
            or "@" in ma
            or ma.startswith("sk:")
            or ma in t.bang_chung
            or ma in t.ket_qua
        ):
            return ma
        return f"{self.nhom}/{ma}"

    def dong(self, chu: str) -> str:
        chu = esc(chu).replace("&#x27;", "'")
        chu = re.sub(r"\[([^\]\n]+)\]\(#([a-z0-9-]+)\)", r'<a href="#\2">\1</a>', chu)
        chu = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", chu)
        chu = re.sub(r"\*(.+?)\*", r"<em>\1</em>", chu)
        chu = re.sub(r"([^\s<>]*)\s*\[([^\]\n]+)\]([.,;:)]*)", self._ma, chu)
        chu = re.sub(
            rf"[Tt]hẻ ({'|'.join(THE)})(?![-\w])",
            lambda m: f'<a href="#{THE[m[1]][0]}">thẻ {THE[m[1]][1]}</a>',
            chu,
        )
        return re.sub(r"(\d) (đồng|điểm|tỷ|đô la|USD)", "\\1\u00a0\\2", chu)

    def khoi(self, md: str) -> str:
        ra, dong, i = [], md.strip("\n").split("\n"), 0
        while i < len(dong):
            d = dong[i]
            if not d.strip():
                i += 1
            elif m := re.match(r"(#+) (.*)", d):
                ra.append(f"<h{len(m[1])}>{self.dong(m[2])}</h{len(m[1])}>")
                i += 1
            elif d.startswith("|"):
                dau = i
                while i < len(dong) and dong[i].startswith("|"):
                    i += 1
                hang = [
                    [self.dong(o.strip()) for o in x.strip("|").split("|")] for x in dong[dau:i]
                ]
                ra.append(_bang(hang[0], hang[2:]))
            elif re.match(r"\s*([-*]|\d+\.) ", d):
                so, i = self._danh_sach(dong, i)
                ra.append(so)
            else:
                dau = i
                while i < len(dong) and dong[i].strip() and not re.match(_KHOI_KHAC, dong[i]):
                    i += 1
                i = max(i, dau + 1)
                ra.append(f"<p>{self.dong(' '.join(x.strip() for x in dong[dau:i]))}</p>")
        return "\n".join(ra)

    def _danh_sach(self, dong: list[str], i: int) -> tuple[str, int]:
        loai = "ol" if dong[i].lstrip()[0].isdigit() else "ul"
        muc: list[tuple[str, list[str]]] = []
        while i < len(dong) and (n := re.match(r"(\s*)([-*]|\d+\.) (.*)", dong[i])):
            if len(n[1]) >= 2 and muc:
                muc[-1][1].append(self.dong(n[3]))
            else:
                muc.append((self.dong(n[3]), []))
            i += 1
        ra = ""
        for chinh, con in muc:
            con = f"<ul>{''.join(f'<li>{x}</li>' for x in con)}</ul>" if con else ""
            ra += f"<li>{chinh}{con}</li>"
        return f"<{loai}>{ra}</{loai}>", i


_KHOI_KHAC = r"(#+ |\||\s*([-*]|\d+\.) )"
