"""Bức tranh thế giới và kịch bản: kiểm khuôn, kiểm từng con số có nguồn, so xác suất với lần trước.

Mỗi lần viết lại là một tệp mới mang tên ngày: buctranh/<ngày>.md và kichban/<ngày>.yaml.
"""

import json
import re
from collections.abc import Iterable, Sequence
from dataclasses import MISSING, Field, dataclass, field, fields
from datetime import date, timedelta
from pathlib import Path

from macrostudy.chuoi import (
    LoiKhuonMau,
    doc,
    doc_yaml,
    la_chu,
    la_ma_chuoi,
    la_so,
    ngay_dau,
    ngay_dau_bat_ky,
)

PHAN_BUC_TRANH = ("Thế giới", "Mỹ", "Việt Nam", "Các nền kinh tế lớn khác", "Chính trị")
TEN_NOI = {
    "tien_gui": "Tiền gửi",
    "co_phieu": "Cổ phiếu Việt Nam",
    "vang": "Vàng",
    "usd": "USD",
    "nha_dat": "Nhà đất",
    "kinh_doanh": "Việc kinh doanh",
}
SO_KICH_BAN = {"chinh": 3, "xau_hiem": 1, "chua_luong": 1}
BUOC, TONG, IT_NHAT_CHUA_LUONG, DOI_TOI_DA = 5, 100, 10, 10
_SO_CAU = range(2, 6)  # mỗi phần của bức tranh

_MA = re.compile(r"\[([^\]\n]+)\]")
# Ngày tháng, số hiệu và độ dài thời gian không phải số liệu, nên không cần mã nguồn.
_NGAY_THANG = re.compile(r"\b\d{1,2}(?:[–-]\d{1,2})?/\d{1,2}(?:/\d{4})?\b|\b\d{1,2}/\d{4}\b")
_TEN_CO_SO = re.compile(
    r"\b(?:tháng|quý|ngày|mục|thông tư|nghị định|nghị quyết) \d+(?:[–-]\d+)?\b"
    r"|\b\d+ (?:ngày|tuần|tháng|năm)\b"
    r"|\b(?:19|20)\d\d(?:[–-](?:19|20)\d\d)?\b(?![.,]\d)",
    re.IGNORECASE,
)
_SO = re.compile(r"\d+(?:[.,]\d+)*")
_SO_VIET = re.compile(r"(?:\d{1,3}(?:\.\d{3})+|\d+)(?:,\d+)?")
_SO_ANH = re.compile(r"(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?")


@dataclass(frozen=True)
class DauHieu:
    id: str
    neu: str
    ngay_kiem: str
    chuoi: str = ""  # để trống khi phải tự đọc tin mới biết
    ky: str = ""
    dieu_kien: str = ""
    nguong: float | None = None


@dataclass(frozen=True)
class KichBan:
    id: str
    loai: str
    ten: str
    xac_suat: int
    dinh_nghia: str  # đo được, để hết hạn thì biết kịch bản nào đã xảy ra
    mo_ta: str
    vi_sao_xac_suat: str
    the: list[str]
    dau_hieu: list[DauHieu]
    bac_bo: str
    neu_xay_ra: dict[str, str]


@dataclass(frozen=True)
class BoKichBan:
    ngay: str
    han: str
    kich_ban: list[KichBan]
    da_xay_ra: list[str] = field(default_factory=list)  # "kịch bản/dấu hiệu" của bản trước
    ly_do_doi: str = ""


# --- Đọc ---


def cac_ban(thu_muc: Path, duoi: str, toi: date) -> list[Path]:
    """Các bản có ngày không sau `toi`, cũ đứng trước."""
    if not thu_muc.is_dir():
        return []
    ra = []
    for tep in sorted(thu_muc.iterdir()):
        if tep.suffix != duoi:
            continue
        ngay = ngay_dau(tep.stem, "ngay")
        if ngay is None:
            raise LoiKhuonMau(f"{thu_muc.name}/{tep.name}: tên tệp phải là ngày, dạng 2026-12-27")
        if ngay <= toi:
            ra.append(tep)
    return ra


def doc_kich_ban(tep: Path) -> BoKichBan:
    """Chỉ kiểm khuôn; `loi_kich_ban` mới kiểm nội dung."""
    cho = f"{tep.parent.name}/{tep.name}"
    m = doc_yaml(tep)
    _dung_truong(m, BoKichBan, cho)
    if m["ngay"] != tep.stem:
        raise LoiKhuonMau(f"{cho}: ngay phải trùng tên tệp")
    if not isinstance(m["kich_ban"], list):
        raise LoiKhuonMau(f"{cho}: kich_ban phải là danh sách")
    ds = []
    for kb in m["kich_ban"]:
        ten = f"{cho}, kịch bản {kb.get('id') if isinstance(kb, dict) else kb!r}"
        _dung_truong(kb, KichBan, ten)
        if not isinstance(kb["dau_hieu"], list) or not isinstance(kb["neu_xay_ra"], dict):
            raise LoiKhuonMau(f"{ten}: dau_hieu phải là danh sách, neu_xay_ra phải là bảng")
        for dh in kb["dau_hieu"]:
            _dung_truong(dh, DauHieu, f"{ten}, dấu hiệu")
        ds.append(KichBan(**kb | {"dau_hieu": [DauHieu(**dh) for dh in kb["dau_hieu"]]}))
    return BoKichBan(**m | {"kich_ban": ds})


def _dung_truong(m: object, lop: type, cho: str) -> None:
    if not isinstance(m, dict):
        raise LoiKhuonMau(f"{cho}: sai khuôn")
    moi = {f.name for f in fields(lop)}
    bat_buoc = {f.name for f in fields(lop) if not _co_mac_dinh(f)}
    lech = (bat_buoc - m.keys()) | (m.keys() - moi)
    if lech:
        raise LoiKhuonMau(f"{cho}: thiếu hoặc thừa trường: {', '.join(sorted(map(str, lech)))}")


def _co_mac_dinh(f: Field) -> bool:
    return f.default is not MISSING or f.default_factory is not MISSING


# --- Nguồn của con số ---


@dataclass
class Nguon:
    """Tra mã trong ngoặc vuông ra các con số mà mã đó đỡ được."""

    goc: Path
    _nhom: dict[str, dict[str, list[float]]] = field(default_factory=dict)

    def tra(self, ma: str) -> list[float] | None:
        """None khi không có mã này, hoặc bằng chứng chưa mở được nguồn."""
        if "@" in ma:
            chuoi, _, ky = ma.partition("@")
            if not la_ma_chuoi(chuoi):
                return None
            return [d.gia_tri for d in doc(chuoi, self.goc / "dulieu") if d.ky == ky] or None
        if ma.startswith("sk:"):
            return self._su_kien(ma.removeprefix("sk:"))
        nhom, gach, con = ma.partition("/")
        return self._doc_nhom(nhom).get(con) if gach else None

    def _su_kien(self, ma: str) -> list[float] | None:
        tep = self.goc / "sukien" / f"{ma}.yaml"
        if tep.name != f"{ma}.yaml" or not tep.is_file():
            return None
        sk = doc_yaml(tep)
        return _so_trong(f"{sk.get('ten')} {sk.get('thay_doi')} {sk.get('sau_khi_het_han')}")

    def _doc_nhom(self, nhom: str) -> dict[str, list[float]]:
        if nhom not in self._nhom:
            muc: dict[str, list[float]] = {}
            thu_muc = self.goc / "docs" / "research" / nhom
            if re.fullmatch(r"[a-z0-9-]+", nhom) and (thu_muc / "bang-chung.json").is_file():
                for r in json.loads((thu_muc / "bang-chung.json").read_text("utf-8")):
                    if r["trang_thai"] == "da_mo_nguon":
                        muc[r["id"]] = _so_trong(f"{r['khang_dinh']} {r['trich_nguyen_van']}")
                if (thu_muc / "ket-qua.json").is_file():
                    for r in json.loads((thu_muc / "ket-qua.json").read_text("utf-8"))["so"]:
                        muc[r["id"]] = [float(r["gia_tri"])] if la_so(r.get("gia_tri")) else []
            self._nhom[nhom] = muc
        return self._nhom[nhom]


def _so_trong(chu: str) -> list[float]:
    """Mọi số trong câu; số nào đọc được theo cả cách viết Việt Nam lẫn Anh thì lấy cả hai."""
    cac_so = _SO.findall(chu)
    viet = [_doc_so_viet(x) for x in cac_so if _SO_VIET.fullmatch(x)]
    return viet + [float(x.replace(",", "")) for x in cac_so if _SO_ANH.fullmatch(x)]


def _doc_so_viet(chu: str) -> float:
    return float(chu.replace(".", "").replace(",", "."))


def loi_so(chu: str, nguon: Nguon, cho: str, nguong: Iterable[float] = ()) -> list[str]:
    """Câu nào có số thì phải có mã, và số đó phải thấy được ở một mã trong câu.

    `nguong`: các mốc do chính kịch bản tự đặt, nên không cần nguồn.
    """
    loi = []
    for cau in tach_cau(chu):
        cac_ma = [ma.strip() for nhom in _MA.findall(cau) for ma in nhom.split(",")]
        tra = {ma: nguon.tra(ma) for ma in cac_ma}
        loi += [
            f"{cho}: không có mã [{ma}], hoặc nguồn chưa mở" for ma, so in tra.items() if so is None
        ]
        co = [so for ds in tra.values() for so in ds or []]
        con_lai = _TEN_CO_SO.sub(" ", _NGAY_THANG.sub(" ", _MA.sub(" ", cau)))
        for so in _SO.findall(con_lai):
            if _SO_VIET.fullmatch(so) and _doc_so_viet(so) in nguong:
                continue
            if not _SO_VIET.fullmatch(so):
                loi.append(f"{cho}: số {so} không viết theo cách Việt Nam, như 1.234,5")
            elif not cac_ma:
                loi.append(f'{cho}: số {so} không có mã nguồn, ở câu "{cau[:60]}"')
            elif not any(_khop(so, x) for x in co):
                loi.append(f"{cho}: số {so} không thấy trong nguồn đã dẫn ({', '.join(cac_ma)})")
    return loi


def _khop(chu: str, so: float) -> bool:
    """`chu` là `so` làm tròn tới số lẻ mà `chu` viết ra; bỏ qua dấu, vì câu nói bằng "giảm"."""
    le = len(chu.partition(",")[2])
    return abs(abs(so) - _doc_so_viet(chu)) <= 0.5 * 10**-le + 1e-9


def tach_cau(chu: str) -> list[str]:
    return [c.strip() for c in re.split(r"(?<=[.!?])\s+|\n+", chu) if c.strip()]


# --- Kiểm nội dung ---


def loi_buc_tranh(chu: str, nguon: Nguon) -> list[str]:
    phan = re.split(r"^## (.+)$", chu, flags=re.M)[1:]
    ten = tuple(t.strip() for t in phan[::2])
    if ten != PHAN_BUC_TRANH:
        return [f"bức tranh phải có đúng các phần, theo thứ tự: {', '.join(PHAN_BUC_TRANH)}"]
    loi = []
    for t, than in zip(ten, phan[1::2], strict=True):
        if len(tach_cau(than)) not in _SO_CAU:
            loi.append(f"phần {t}: phải từ {_SO_CAU[0]} tới {_SO_CAU[-1]} câu")
        if not _MA.search(than):
            loi.append(f"phần {t}: chưa dẫn thẻ, sự kiện hay số liệu nào")
        loi += loi_so(than, nguon, f"phần {t}")
    return loi


def cac_bo_de_so(
    thu_muc: Path, hom_nay: date, ngay_truoc: str = "", xac_suat: dict[str, int] | None = None
) -> list[BoKichBan]:
    """Từ bộ dùng ở lần chạy trước tới bộ mới nhất, cũ đứng trước; chưa có gì mới thì hai bộ cuối.

    `xac_suat` là phần trăm đã ghi ở lần chạy trước, để không lầm khi một bộ mang ngày cũ được
    thêm vào sau lần chạy đó.
    """
    cac_bo = [doc_kich_ban(tep) for tep in cac_ban(thu_muc, ".yaml", hom_nay)]
    moc = [i for i, bo in enumerate(cac_bo) if ngay_truoc and bo.ngay <= ngay_truoc]
    dung = [i for i in moc if xac_suat and lay_xac_suat(cac_bo[i]) == xac_suat]
    dau = max(dung or moc, default=len(cac_bo))
    return cac_bo[min(dau, max(0, len(cac_bo) - 2)) :]


def lay_xac_suat(bo: BoKichBan) -> dict[str, int]:
    return {kb.id: kb.xac_suat for kb in bo.kich_ban}


def loi_kich_ban(
    bo: BoKichBan, truoc: BoKichBan | None, goc: Path, giua: Sequence[BoKichBan] = ()
) -> list[str]:
    """`truoc` là bộ dùng để so; `giua` là các bộ viết sau nó mà trước `bo`."""
    han, ngay = ngay_dau(bo.han, "ngay"), ngay_dau(bo.ngay, "ngay")
    if han is None or han <= ngay:
        return ["han phải là ngày sau ngay"]
    loi = []
    dem = {loai: sum(kb.loai == loai for kb in bo.kich_ban) for loai in SO_KICH_BAN}
    if dem != SO_KICH_BAN or len(bo.kich_ban) != sum(SO_KICH_BAN.values()):
        loi.append("phải có ba kịch bản chinh, một xau_hiem, một chua_luong")
    if len({kb.id for kb in bo.kich_ban}) != len(bo.kich_ban):
        loi.append("id kịch bản bị trùng")
    if any(type(kb.xac_suat) is not int or not 0 < kb.xac_suat < TONG for kb in bo.kich_ban):
        return [*loi, "xac_suat phải là số nguyên từ 5 tới 95"]
    if any(kb.xac_suat % BUOC for kb in bo.kich_ban):
        loi.append(f"xac_suat phải là bội của {BUOC}")
    if (tong := sum(kb.xac_suat for kb in bo.kich_ban)) != TONG:
        loi.append(f"xác suất cộng lại là {tong}, phải là {TONG}")
    cac_the = _cac_the(goc)
    nguon = Nguon(goc)
    for kb in bo.kich_ban:
        loi += _loi_mot_kich_ban(kb, ngay, han, cac_the, nguon)
    return loi + loi_doi_xac_suat(bo, truoc, giua)


def _loi_mot_kich_ban(
    kb: KichBan, ngay: date, han: date, cac_the: set[str], nguon: Nguon
) -> list[str]:
    cho = f"kịch bản {kb.id}"
    loi = [
        f"{cho}: {ten} đang trống"
        for ten in ("id", "ten", "dinh_nghia", "mo_ta", "vi_sao_xac_suat", "bac_bo")
        if not la_chu(getattr(kb, ten))
    ]
    if loi:
        return loi
    nguong = _so_trong(kb.dinh_nghia)
    for ten in ("mo_ta", "vi_sao_xac_suat"):
        loi += loi_so(getattr(kb, ten), nguon, f"{cho}, {ten}", nguong)
    if kb.loai == "chua_luong":
        if kb.xac_suat < IT_NHAT_CHUA_LUONG:
            loi.append(f"{cho}: phải ít nhất {IT_NHAT_CHUA_LUONG}")
        return loi
    la = [ma for ma in kb.the if ma not in cac_the]
    if not kb.the or la:
        loi.append(f"{cho}: the phải là mã thẻ có trong docs/research ({', '.join(la) or 'trống'})")
    if not 3 <= len(kb.dau_hieu) <= 5:
        loi.append(f"{cho}: phải có 3 tới 5 dấu hiệu")
    if len({dh.id for dh in kb.dau_hieu}) != len(kb.dau_hieu):
        loi.append(f"{cho}: id dấu hiệu bị trùng")
    for dh in kb.dau_hieu:
        loi += _loi_dau_hieu(dh, ngay, han, f"{cho}, dấu hiệu {dh.id}")
    if kb.neu_xay_ra.keys() != TEN_NOI.keys() or not all(map(la_chu, kb.neu_xay_ra.values())):
        loi.append(f"{cho}: neu_xay_ra phải có đủ {', '.join(TEN_NOI)}")
    else:
        for noi, chu in kb.neu_xay_ra.items():
            loi += loi_so(chu, nguon, f"{cho}, {noi}", nguong)
    return loi


def _loi_dau_hieu(dh: DauHieu, ngay: date, han: date, cho: str) -> list[str]:
    loi = []
    if not la_chu(dh.id) or not la_chu(dh.neu):
        loi.append(f"{cho}: thiếu id hoặc neu")
    kiem = ngay_dau(dh.ngay_kiem, "ngay")
    if kiem is None or not ngay <= kiem <= han:
        loi.append(f"{cho}: ngay_kiem phải là ngày từ {ngay} tới {han}")
    dau_ky = ngay_dau_bat_ky(dh.ky)
    du = la_ma_chuoi(dh.chuoi) and dh.dieu_kien in (">", "<") and la_so(dh.nguong) and dau_ky
    if dh.chuoi and not du:
        loi.append(f'{cho}: có chuoi thì phải có ky, dieu_kien ">" hoặc "<", và nguong là số')
    elif dh.chuoi and kiem and dau_ky > kiem:
        loi.append(f"{cho}: ky {dh.ky} nằm sau ngay_kiem")
    return loi


def _cac_the(goc: Path) -> set[str]:
    cac_tep = (goc / "docs" / "research").glob("*/the-*.md")
    return {
        m[1] for tep in cac_tep if (m := re.search(r"^id: (\S+)$", tep.read_text("utf-8"), re.M))
    }


# --- So với bản trước ---


def doi_xac_suat(
    truoc: BoKichBan | None, nay: BoKichBan
) -> dict[str, tuple[int | None, int | None]]:
    """Kịch bản -> (xác suất trước, xác suất nay); None là không có ở bản đó."""
    if truoc is None:
        return {}
    return so_xac_suat(lay_xac_suat(truoc), lay_xac_suat(nay))


def so_xac_suat(
    cu: dict[str, int], moi: dict[str, int]
) -> dict[str, tuple[int | None, int | None]]:
    return {ma: (cu.get(ma), moi.get(ma)) for ma in {**cu, **moi} if cu.get(ma) != moi.get(ma)}


def loi_doi_xac_suat(
    bo: BoKichBan, truoc: BoKichBan | None, giua: Sequence[BoKichBan] = ()
) -> list[str]:
    """Mức đổi tính dồn từ `truoc`, để chia một lần đổi lớn thành nhiều bộ cũng không qua được."""
    doi = doi_xac_suat(truoc, bo)
    loi = []
    if doi_xac_suat(giua[-1] if giua else truoc, bo) and not la_chu(bo.ly_do_doi):
        loi.append("xác suất hoặc danh sách kịch bản đã đổi: phải ghi ly_do_doi")
    dau_hieu_cu = {
        f"{kb.id}/{dh.id}"
        for cu in (truoc, *giua)
        if cu
        for kb in cu.kich_ban
        for dh in kb.dau_hieu
    }
    if la := [ma for ma in bo.da_xay_ra if ma not in dau_hieu_cu]:
        loi.append(f"da_xay_ra phải là dấu hiệu của bản trước: {', '.join(map(str, la))}")
    if any(moi.da_xay_ra for moi in (bo, *giua)):
        return loi
    for ma, (tu, den) in doi.items():
        if None not in (tu, den) and abs(den - tu) > DOI_TOI_DA:
            loi.append(
                f"kịch bản {ma}: đổi từ {tu} sang {den}, quá {DOI_TOI_DA} điểm mà chưa ghi dấu hiệu"
                " nào ở da_xay_ra"
            )
    return loi


# --- Dấu hiệu ---


def xet_dau_hieu(dh: DauHieu, du_lieu: Path, hom_nay: date) -> str:
    """Một trong: chua_toi, tu_xem, chua_co_so, co, khong."""
    kiem = date.fromisoformat(dh.ngay_kiem)
    if hom_nay < kiem:
        return "chua_toi"
    if not dh.chuoi:
        return "tu_xem"
    so = [d.gia_tri for d in doc(dh.chuoi, du_lieu) if d.ky == dh.ky and d.trang_thai == "nhan"]
    if not so:
        return "chua_co_so"
    # Số công bố lần đầu, như khi chấm dự báo.
    dung = so[0] > dh.nguong if dh.dieu_kien == ">" else so[0] < dh.nguong
    return "co" if dung else "khong"


def dau_hieu_toi_han(
    bo: BoKichBan, du_lieu: Path, hom_nay: date, truoc_ngay: int = 14
) -> Iterable[tuple[KichBan, DauHieu, str]]:
    for kb in bo.kich_ban:
        for dh in kb.dau_hieu:
            if date.fromisoformat(dh.ngay_kiem) <= hom_nay + timedelta(days=truoc_ngay):
                yield kb, dh, xet_dau_hieu(dh, du_lieu, hom_nay)
