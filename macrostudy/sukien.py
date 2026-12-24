"""Bằng chứng, sổ sự kiện và giai đoạn cao nhất mà bằng chứng cho phép."""

import hashlib
import posixpath
import re
import unicodedata
from collections.abc import Callable
from dataclasses import MISSING, dataclass, fields, replace
from datetime import date, timedelta
from itertools import combinations, pairwise
from pathlib import Path
from urllib.parse import urlsplit

from macrostudy.chuoi import LoiKhuonMau, doc_yaml, la_chu, ngay_dau
from macrostudy.phien import LanChay

GIAI_DOAN = [
    "tin_don",
    "phat_tin_hieu",
    "de_xuat",
    "thong_nhat_nguyen_tac",
    "da_ban_hanh",
    "co_hieu_luc",
    "het_han",
]
_DA_BAN_HANH = GIAI_DOAN.index("da_ban_hanh")
TRUOC_BAN_HANH, TU_BAN_HANH = GIAI_DOAN[:_DA_BAN_HANH], GIAI_DOAN[_DA_BAN_HANH:]
NGOAI_CHUOI = ["tam_ngung", "bi_thay_the"]
GIAI_DOAN_CHINH_TRI = ["am_i", "leo_thang", "xay_ra", "ha_nhiet", "ket_thuc"]
_GIAI_DOAN_CUA = {
    "chinh_sach": [*GIAI_DOAN, *NGOAI_CHUOI],
    "chinh_tri": GIAI_DOAN_CHINH_TRI,
}
TEN_GIAI_DOAN = {
    "tin_don": "tin đồn",
    "phat_tin_hieu": "phát tín hiệu",
    "de_xuat": "đề xuất",
    "thong_nhat_nguyen_tac": "thống nhất nguyên tắc",
    "da_ban_hanh": "đã ban hành",
    "co_hieu_luc": "có hiệu lực",
    "het_han": "hết hạn",
    "tam_ngung": "tạm ngưng",
    "bi_thay_the": "bị thay thế",
    "am_i": "âm ỉ",
    "leo_thang": "leo thang",
    "xay_ra": "xảy ra",
    "ha_nhiet": "hạ nhiệt",
    "ket_thuc": "kết thúc",
}
_BAN_GOC = ("toan_van_co_quan", "tep_chu_app")
_LOAI_BANG_CHUNG = (*_BAN_GOC, "trang_luat", "bao")
_TRANG_THAI = ("da_mo_nguon", "chi_thay_tom_tat")
_CHUA_DOI_CHIEU = "chưa đối chiếu bản gốc"
# Gạch nối, gạch ngang và dấu trừ, viết để đặt trong [...] của regex.
_GACH = r"\-\u2010-\u2015\u2212\ufe58\ufe63\uff0d"
# Chỗ không nằm giữa một con số: 8% không phải là một phần của 18%, 10 không phải của 10,5,
# 5% không phải của -5%, 98 không phải của 98 000. Bốn chữ số thì là năm: "năm 2026 100 người".
_NGOAI_CON_SO = (
    r"(?!(?<=\d)[.,]?\d)(?!(?<=\d[.,])\d)"
    rf"(?!(?<=[{_GACH}])\d)"
    r"(?!(?<=\d)(?<!\d{4}) \d{3}(?!\d))(?!(?<=\d )(?<!\d{4} )\d{3}(?!\d))"
)
# PE-CONS là bản của EU đã thống nhất mà chưa ký; dấu ba chấm là chỗ còn để trống số.
_CHUA_BAN_HANH = re.compile(r"dự thảo|dự án|tờ trình|draft|proposed|\bttr\b|pe-cons|\.{3}|…")
# Câu dẫn của luật đã thông qua: quy định của EU và nghị định Việt Nam bản tiếng Anh.
_CAU_DAN_DE_NGHI = re.compile(r"having regard to the (?:joint )?proposal|at the proposal of")
_CHU_DE_XUAT = re.compile(r"\w*propos\w*")
_XIN_Y_KIEN = re.compile(r"requests? for (?:[\w-]+ ){0,2}comments?|comment period")
_QUY_DINH = re.compile(r"\b(?:final|interim|temporary) rule")
_ACTION_DA_BAN_HANH = re.compile(
    r"\bnotice of (?:[\w-]+ ){0,2}"
    r"(?:modification|action|suspension|termination|extension|withdrawal|revocation)"
    r"|\bfinal (?:determination|results)|(?<!\bin )\border\b"
)
_THOI_AP_DUNG = re.compile(
    r"thay thế|bãi bỏ|ngưng|hết hiệu lực|rút(?! gọn)"
    r"|suspend|terminat|rescind|revok|repeal(?!ing)|withdr|supersed"
)

_DUOI_NHA_NUOC = ("gov", "go", "gouv", "gob")
_DUOI_KHAC = ("com", "net", "org", "edu", "co", "or", "ac", "ne")
_MAY_CO_QUAN = re.compile(
    r"(?:[a-z0-9-]+\.)*"
    r"(?:[a-z0-9-]+\.gov|(?:gov|gouv|gob)\.[a-z]{2}"
    # Chỉ vài nước dùng go. cho cơ quan nhà nước; go.vn là một cổng thương mại.
    r"|go\.(?:cr|id|jp|ke|kr|th|tz|ug)"
    r"|chinhphu\.vn|quochoi\.vn|europa\.eu|opec\.org|bankofengland\.co\.uk|boj\.or\.jp)"
)

_TRANG_LUAT = ("luatvietnam.vn", "thuvienphapluat.vn")
_DUOI_TEP = "pdf doc docx xls xlsx txt md html htm png jpg jpeg".split()

_TEN_REPO = "macrostudy"
_THU_MUC_CUA_APP = ("lanchay", "dubao", "dulieu", "docs")


@dataclass(frozen=True)
class BangChung:
    id: str
    url: str
    ngay_lay: str
    khang_dinh: str
    doan_trich: str
    loai: str
    nguon_goc: str
    trang_thai: str
    ma_van_ban: str = ""  # SHA-256 của văn bản đã dùng để đối chiếu đoạn trích
    ma_doan_trich: str = ""  # SHA-256 của đoạn trích lúc đối chiếu, để biết nó bị sửa sau đó
    du_thao: str = ""  # cụm chữ cho thấy văn bản mới là đề xuất


@dataclass(frozen=True)
class SuKien:
    id: str
    loai: str
    ten: str
    ban_hanh: str
    so_hieu: str
    thay_doi: str
    ngay_cong_bo: str
    ngay_hieu_luc: str
    ngay_het_han: str
    sau_khi_het_han: str
    kenh: str
    the: list[str]
    giai_doan: str
    bang_chung: list[str]
    thay_the_boi: str | None


def xac_nhan_trich(bc: BangChung, van_ban: str) -> BangChung:
    """Bản mới của `bc`: `da_mo_nguon` chỉ khi đoạn trích có nguyên văn trong `van_ban`."""
    trich = _gop(bc.doan_trich)
    khuon = _NGOAI_CON_SO + re.escape(trich) + _NGOAI_CON_SO
    if trich and re.search(khuon, _gop(van_ban)):
        return replace(
            bc,
            trang_thai="da_mo_nguon",
            ma_van_ban=_sha256(van_ban),
            ma_doan_trich=_sha256(trich),
            du_thao=_chu_de_xuat(van_ban),
        )
    return replace(bc, trang_thai="chi_thay_tom_tat", ma_van_ban="", ma_doan_trich="", du_thao="")


def _chu_de_xuat(van_ban: str) -> str:
    """Cụm chữ cho thấy văn bản tiếng Anh mới là đề xuất; rỗng khi không thấy.

    Không dò chữ "dự thảo": trang của nghị định thật cũng có chữ này ở thực đơn.
    """
    gop = _gop(van_ban)
    # Mục không nói văn bản là gì ("Notice.", hay tên mục ở mục lục) thì xét tiếp đoạn sau.
    for muc in re.findall(r"\bACTION:(.{0,500}?)\bSUMMARY:", gop):
        muc = muc.lower()
        if cum := _cum_de_xuat(muc):
            return cum
        if _QUY_DINH.search(muc) or _ACTION_DA_BAN_HANH.search(muc):
            return ""
    return _cum_de_xuat(_CAU_DAN_DE_NGHI.sub("", gop.lower())[:2000])


def _cum_de_xuat(doan: str) -> str:
    cum = _CHU_DE_XUAT.search(doan)
    # Quy định đã ban hành vẫn có thể vừa áp dụng vừa xin ý kiến.
    if cum is None and not _QUY_DINH.search(doan):
        cum = _XIN_Y_KIEN.search(doan)
    return cum[0] if cum else ""


def con_da_doi_chieu(bc: BangChung) -> bool:
    """Đã qua `xac_nhan_trich`, và đoạn trích chưa bị sửa từ lúc đó."""
    return (
        bc.trang_thai == "da_mo_nguon"
        and bc.ma_van_ban != ""
        and bc.ma_doan_trich == _sha256(_gop(bc.doan_trich))
    )


def _sha256(chu: str) -> str:
    return hashlib.sha256(chu.encode("utf-8")).hexdigest()


# --- Luật giai đoạn ---


def giai_doan_cho_phep(sk: SuKien, bc: list[BangChung], hom_nay: date) -> tuple[str, str]:
    """Trả (giai đoạn, nhãn). Chỉ hạ giai đoạn đã khai; riêng `co_hieu_luc` tự thành `het_han`."""
    loi = _loi_giai_doan(sk)
    if loi:
        raise LoiKhuonMau(f"{sk.id}: {loi}")
    da_mo = [b for b in bc if b.trang_thai == "da_mo_nguon"]
    if sk.loai == "chinh_tri":
        if sk.giai_doan != "am_i" and not _co_hai_nguon(da_mo):
            return "am_i", "cần hai nguồn độc lập"
        return sk.giai_doan, ""

    co_ban_goc = any(b.loai in _BAN_GOC for b in da_mo)
    if sk.giai_doan in NGOAI_CHUOI:
        if not da_mo:
            return "phat_tin_hieu", "chưa đủ bằng chứng"
        # Đề xuất cũ của chính luật đó thường vẫn còn trong hồ sơ, và không nói gì tới việc này.
        noi_thoi_ap_dung = [
            b for b in da_mo if b.loai in _BAN_GOC and _noi_thoi_ap_dung(b, _so_hieu(sk))
        ]
        if any(not b.du_thao for b in noi_thoi_ap_dung):
            return sk.giai_doan, ""
        if noi_thoi_ap_dung:
            b = noi_thoi_ap_dung[0]
            chua_du = f"chưa đủ để ghi là {TEN_GIAI_DOAN[sk.giai_doan]}"
            return "phat_tin_hieu", f"{b.id} là {_moi_la_de_xuat(b.du_thao)}, {chua_du}"
        return sk.giai_doan, _CHUA_DOI_CHIEU

    khai = GIAI_DOAN.index(sk.giai_doan)
    thieu_van_ban = ""
    if khai >= _DA_BAN_HANH:
        so_hieu = _so_hieu(sk)
        neu_so_hieu = [b for b in da_mo if b.loai != "bao" and _neu_so_hieu(b, so_hieu)]
        khop = [b for b in neu_so_hieu if not b.du_thao]
        de_xuat = [b.du_thao for b in neu_so_hieu if b.du_thao]
        goc_khop = any(b.loai in _BAN_GOC for b in khop)
        if goc_khop or _co_hai_trang_luat(khop):
            giai_doan, ly_do = _theo_ngay(sk, hom_nay)
            nhan = ["" if goc_khop else _CHUA_DOI_CHIEU, ly_do]
            return giai_doan, "; ".join(filter(None, nhan))
        if not so_hieu:
            thieu_van_ban = "chưa có số hiệu" + ("" if co_ban_goc else "; chưa có toàn văn")
        elif de_xuat:
            thieu_van_ban = _moi_la_de_xuat(de_xuat[0])
        elif co_ban_goc:
            thieu_van_ban = "toàn văn chưa nêu số hiệu"
        elif _co_hai_trang_luat(da_mo):
            thieu_van_ban = "đoạn trích trên trang luật chưa nêu số hiệu"
        else:
            thieu_van_ban = "chưa có toàn văn"

    if not bc:
        tran, nhan = "tin_don", "chưa có bằng chứng"
    elif not da_mo:
        tran, nhan = "phat_tin_hieu", "chưa mở nguồn nào để đọc"
    elif co_ban_goc or _co_tin_cua_co_quan(sk.ban_hanh, da_mo):
        tran, nhan = "thong_nhat_nguyen_tac", thieu_van_ban
    else:
        tran = "de_xuat"
        nhan = thieu_van_ban or "chưa có tin từ chính cơ quan ban hành"
    if khai <= GIAI_DOAN.index(tran):
        return sk.giai_doan, ""
    return tran, nhan


def _noi_thoi_ap_dung(bc: BangChung, so_hieu: str) -> bool:
    if _THOI_AP_DUNG.search(_chuan(bc.doan_trich)):
        return True
    # Tên luật EU hay kèm "and repealing Regulation (EU) ..." của luật khác, nên phải nêu đúng số
    # của luật này. Mỗi nơi gọi loại văn bản một khác: bỏ phần chữ đứng trước số.
    trich = _chuan_so_hieu(bc.doan_trich)
    sau = replace(bc, doan_trich=trich.partition("repealing")[2])
    if _neu_so_hieu(sau, re.sub(r"^[^\d(]+", "", so_hieu)):
        return True
    # Đề xuất không nêu số nào, như "repealing the duties", thì vẫn nghi là nói về luật này.
    return bc.du_thao != "" and re.search(r"repealing\D*$", trich) is not None


def _moi_la_de_xuat(cum: str) -> str:
    return f'văn bản có chữ "{cum}", mới là đề xuất'


def ha_vi_bang_chung(sk: SuKien, giai_doan: str) -> bool:
    """Giai đoạn được phép thấp hơn giai đoạn khai vì thiếu bằng chứng, không phải vì ngày.

    Đủ bằng chứng thì ngày chỉ đưa về `da_ban_hanh` trở lên; thiếu thì không bao giờ tới đó.
    """
    return giai_doan != sk.giai_doan and giai_doan not in TU_BAN_HANH


def la_buoc_tien(tu: str, den: str) -> bool:
    return tu in GIAI_DOAN and den in GIAI_DOAN and GIAI_DOAN.index(tu) < GIAI_DOAN.index(den)


def thieu_bang_chung_moi(
    sk: SuKien, truoc: str, giai_doan: str, bc: list[BangChung], tu_ngay: str
) -> bool:
    """Đổi từ `truoc` sang giai đoạn này phải có bằng chứng lấy sau `tu_ngay`, mà chưa có.

    Vào hay ra khỏi `NGOAI_CHUOI` thì bằng chứng cũ của chính luật đó cũng qua được các luật khác.
    Riêng hết hạn là do ngày, không cần tin mới.
    """
    can_moi = (
        sk.loai == "chinh_tri"
        or giai_doan in NGOAI_CHUOI
        or (truoc in NGOAI_CHUOI and giai_doan != "het_han")
    )
    return can_moi and not any(b.trang_thai == "da_mo_nguon" and b.ngay_lay > tu_ngay for b in bc)


# --- Xét một sự kiện trong một lần chạy ---


@dataclass(frozen=True)
class XetSuKien:
    giai_doan: str  # rỗng thì hôm nay chưa kết luận được, nhật ký giữ giai đoạn cũ
    nhan: str
    thieu: list[str]  # vì sao sự kiện này tính là thiếu
    nhac: list[str]
    giai_doan_xet_moc: str  # dùng khi tìm mốc sắp đến hạn


def xet_su_kien(
    sk: SuKien, cac_bc: dict[str, BangChung], cac_lan: list[LanChay], hom_nay: date
) -> XetSuKien:
    """`cac_bc` là các bằng chứng dùng được, `cac_lan` là các lần hoàn tất trước, cũ đứng trước."""
    truoc = cac_lan[-1].giai_doan.get(sk.id, "") if cac_lan else ""
    nhac = _moc_qua_luc_tam_ngung(sk, cac_lan, hom_nay)
    khong_dung = [ma for ma in sk.bang_chung if ma not in cac_bc]
    if khong_dung:
        ly_do = f"bằng chứng thiếu hoặc hỏng: {', '.join(khong_dung)}"
        return XetSuKien("", "", [ly_do], nhac, _xet_moc_theo(truoc, sk.giai_doan) or "tin_don")

    bc = [cac_bc[ma] for ma in dict.fromkeys(sk.bang_chung)]
    giai_doan, nhan = giai_doan_cho_phep(sk, bc, hom_nay)
    thieu, nhac_moc = _xet_moc_da_toi(sk, giai_doan, hom_nay)
    nhac += nhac_moc
    if truoc not in ("", giai_doan):
        ten_truoc = TEN_GIAI_DOAN.get(truoc, truoc)
        if ha_vi_bang_chung(sk, giai_doan) and not la_buoc_tien(truoc, giai_doan):
            ly_do = f"bằng chứng nay không còn đủ cho giai đoạn {ten_truoc} của lần trước: {nhan}"
            return XetSuKien("", "", [ly_do], nhac, _xet_moc_theo(truoc, giai_doan))
        tu_ngay = _ngay_du_gan_nhat(sk.id, cac_lan)
        if tu_ngay and thieu_bang_chung_moi(sk, truoc, giai_doan, bc, tu_ngay):
            ly_do = (
                f"đổi từ {ten_truoc} sang {TEN_GIAI_DOAN[giai_doan]} mà chưa có bằng chứng nào"
                f" lấy sau lần chạy {tu_ngay}"
            )
            return XetSuKien("", "", [ly_do], nhac, _xet_moc_theo(truoc, giai_doan))
    return XetSuKien(
        giai_doan, nhan, thieu, nghi_ngay_hieu_luc(sk, giai_doan, bc) + nhac, giai_doan
    )


def _xet_moc_theo(truoc: str, nay: str) -> str:
    """Khi thiếu thì xét mốc theo giai đoạn trước. Riêng sự kiện bị thay thế thì không còn mốc
    nào, mà nay không còn chắc là bị thay thế, nên phải theo giai đoạn `nay`."""
    return nay if truoc == "bi_thay_the" else truoc


def _ngay_du_gan_nhat(ma: str, cac_lan: list[LanChay]) -> str:
    """Ngày của lần gần nhất mà sự kiện này không bị thiếu gì; rỗng khi chưa có lần nào."""
    du = [lc.ngay for lc in cac_lan if ma in lc.giai_doan and f"su_kien:{ma}" not in lc.thieu]
    return du[-1] if du else ""


def _xet_moc_da_toi(sk: SuKien, giai_doan: str, hom_nay: date) -> tuple[list[str], list[str]]:
    """Trả (lý do thiếu, lời nhắc) khi một mốc đã tới mà giai đoạn được phép chưa theo kịp."""
    moc = moc_da_toi(sk, hom_nay)
    if not moc:
        return [], []
    if giai_doan == "da_ban_hanh":
        if sk.ngay_hieu_luc:
            can_sua = "giai_doan vẫn khai là đã ban hành; hãy sửa giai_doan"
        else:  # mốc đã tới chỉ có thể là ngày hết hạn
            can_sua = (
                "chưa ghi ngay_hieu_luc nên chỉ được tính là đã ban hành;"
                " hãy ghi ngay_hieu_luc và khai giai_doan là het_han"
            )
        return [f"{moc} mà {can_sua}, hoặc sửa ngày nếu ngày đã đổi"], []
    if sk.giai_doan in TRUOC_BAN_HANH:
        return [], [f"{moc} mà giai_doan vẫn khai là {TEN_GIAI_DOAN[sk.giai_doan]}"]
    if sk.giai_doan in TU_BAN_HANH and ha_vi_bang_chung(sk, giai_doan):
        tinh_la = f"chỉ được tính là {TEN_GIAI_DOAN[giai_doan]}"
        return [], [f"{moc} mà còn thiếu bằng chứng nên {tinh_la}, cần tìm văn bản gốc"]
    return [], []


def _moc_qua_luc_tam_ngung(sk: SuKien, cac_lan: list[LanChay], hom_nay: date) -> list[str]:
    """Mốc vừa qua từ sau lần chạy trước; lần sau thì không nhắc lại."""
    if sk.giai_doan != "tam_ngung" or not cac_lan:
        return []
    tu = date.fromisoformat(cac_lan[-1].ngay)
    return [
        f"đã tới {ten} {ngay} mà giai_doan đang khai là tạm ngưng"
        for truong, ten in (("ngay_hieu_luc", "ngày hiệu lực"), ("ngay_het_han", "ngày hết hạn"))
        if (ngay := _ngay(sk, truong)) and tu < ngay <= hom_nay
    ]


def moc_da_toi(sk: SuKien, hom_nay: date) -> str:
    """Mốc mới nhất đã tới, viết thành lời; rỗng khi chưa tới mốc nào."""
    hieu_luc, het_han = _ngay(sk, "ngay_hieu_luc"), _ngay(sk, "ngay_het_han")
    if het_han is not None and hom_nay > het_han:
        return f"đã qua ngày hết hạn {het_han}"
    if hieu_luc is not None and hom_nay >= hieu_luc:
        return f"đã tới ngày hiệu lực {hieu_luc}"
    return ""


def nghi_ngay_hieu_luc(sk: SuKien, giai_doan: str, bc: list[BangChung]) -> list[str]:
    """Những điều đáng ngờ về ngày hiệu lực đã ghi. `giai_doan` là giai đoạn được phép."""
    hieu_luc, cong_bo = _ngay(sk, "ngay_hieu_luc"), _ngay(sk, "ngay_cong_bo")
    if hieu_luc is None:
        return []
    nghi = []
    da_mo = [b for b in bc if b.trang_thai == "da_mo_nguon"]
    if giai_doan in TU_BAN_HANH and not any(_neu_ngay(b, hieu_luc) for b in da_mo):
        nghi.append(f"ngay_hieu_luc {hieu_luc} không có trong đoạn trích nào đã mở")
    if cong_bo is not None and hieu_luc < cong_bo:
        nghi.append(f"ngay_hieu_luc {hieu_luc} đứng trước ngay_cong_bo {cong_bo}")
    return nghi


def _neu_ngay(bc: BangChung, ngay: date) -> bool:
    d, m, y = f"0?{ngay.day}", f"0?{ngay.month}", ngay.year
    cach_viet = f"{d}[/-]{m}[/-]{y}|{ngay}|{d} tháng {m} năm {y}|{ngay:%B} {d}, {y}".lower()
    return re.search(rf"(?<!\d)(?:{cach_viet})(?!\d)", _chuan(bc.doan_trich)) is not None


def _theo_ngay(sk: SuKien, hom_nay: date) -> tuple[str, str]:
    """(giai đoạn, lý do hạ) theo lịch, khi đã đủ bằng chứng là văn bản được ban hành."""
    if sk.giai_doan == "da_ban_hanh":
        return "da_ban_hanh", ""
    hieu_luc, het_han = _ngay(sk, "ngay_hieu_luc"), _ngay(sk, "ngay_het_han")
    if hieu_luc is None:
        return "da_ban_hanh", "chưa ghi ngày hiệu lực"
    if hom_nay < hieu_luc:
        return "da_ban_hanh", "chưa tới ngày hiệu lực"
    if het_han is not None and hom_nay > het_han:
        return "het_han", ""
    if sk.giai_doan == "co_hieu_luc":
        return "co_hieu_luc", ""
    return "co_hieu_luc", "chưa ghi ngày hết hạn" if het_han is None else "chưa qua ngày hết hạn"


def _so_hieu(sk: SuKien) -> str:
    """Rỗng khi chưa có. Số hiệu thật có cả chữ lẫn số, và không phải của bản chưa ban hành.

    Chữ số phải có ở trước dấu / đầu tiên: '/2026/NĐ-CP' là mẫu còn để trống số.
    """
    chu = _chuan_so_hieu(sk.so_hieu)
    co_that = any(map(str.isdigit, chu.partition("/")[0])) and any(map(str.isalpha, chu))
    return chu if co_that and not _CHUA_BAN_HANH.search(chu) else ""


def _neu_so_hieu(bc: BangChung, so_hieu: str) -> bool:
    # Chặn hai đầu: 80/2026/NĐ-CP không phải là 180/2026/NĐ-CP.
    khuon = rf"(?<![\w/-]){re.escape(so_hieu)}(?![\w/-])"
    return so_hieu != "" and re.search(khuon, _chuan_so_hieu(bc.doan_trich)) is not None


def _chuan_so_hieu(chu: str | None) -> str:
    """Bỏ khác biệt mắt không thấy: chữ Ð (eth) thay cho Đ, các loại gạch ngang, ký tự ẩn."""
    chu = "".join(c for c in chu or "" if unicodedata.category(c) != "Cf")
    return re.sub(f"[{_GACH}]", "-", _chuan(chu)).replace("ð", "đ")


def _co_hai_trang_luat(ds: list[BangChung]) -> bool:
    return _co_hai_nguon([b for b in ds if b.loai == "trang_luat"])


def _co_hai_nguon(ds: list[BangChung]) -> bool:
    # Khác cả tên lẫn địa chỉ: một trang ghi dưới hai tên vẫn là một trang.
    return any(
        _khac_nguon(a.nguon_goc, b.nguon_goc) and _khac_nguon(a.url, b.url)
        for a, b in combinations(ds, 2)
    )


def _co_tin_cua_co_quan(ban_hanh: str, da_mo: list[BangChung]) -> bool:
    co_quan = _chuan(ban_hanh)
    return co_quan != "" and any(_chuan(b.nguon_goc) == co_quan for b in da_mo)


def _gop(chu: str | None) -> str:
    return " ".join(unicodedata.normalize("NFC", chu or "").split())


def _chuan(chu: str | None) -> str:
    return _gop(chu).lower()


def _khac_nguon(mot: str | None, hai: str | None) -> bool:
    (ten_1, nuoc_1), (ten_2, nuoc_2) = _ten_nguon(mot), _ten_nguon(hai)
    if not ten_1 or not ten_2:
        return False
    return ten_1 != ten_2 or (nuoc_1 != nuoc_2 and "" not in (nuoc_1, nuoc_2))


def _ten_nguon(chu: str | None) -> tuple[str, str]:
    """(tên, nước). 'Luật Việt Nam' và 'https://m.luatvietnam.vn/a' đều ra 'luatvietnam'.

    Chỉ địa chỉ nhà nước mới có nước: mofa.go.jp và mofa.gov.vn là hai cơ quan.
    """
    chu = unicodedata.normalize("NFKD", _chuan(chu)).replace("đ", "d")
    # Bỏ dấu và các ký tự không nhìn thấy.
    chu = "".join(c for c in chu if unicodedata.category(c) not in ("Mn", "Cf"))
    nuoc = ""
    dia_chi = re.fullmatch(r"(?:https?://)?([^\s/?#:]+)\.([a-z]{2,})\.?(?:[/?#:].*)?", chu)
    if dia_chi:
        # english.www.gov.cn là bản tiếng Anh của www.gov.cn.
        phan = re.sub(r"^(?:.*\.)?www\.|^m\.", "", dia_chi[1]).split(".")
        if dia_chi[2] == "gov" or phan[-1] in _DUOI_NHA_NUOC:
            nuoc = dia_chi[2]
        # Trong www.gov.uk thì 'gov' là tên trang, không phải một nửa của đuôi.
        if len(phan) > 1 and phan[-1] in (*_DUOI_NHA_NUOC, *_DUOI_KHAC):
            phan.pop()
        chu = phan[-1]
    return "".join(filter(str.isalnum, chu)), nuoc


def viet_moc(sk: SuKien) -> str:
    """Ngày hiệu lực và ngày hết hạn viết thành lời; rỗng khi chưa ghi ngày nào."""
    cac_moc = (("hiệu lực", sk.ngay_hieu_luc), ("hết hạn", sk.ngay_het_han))
    return ", ".join(f"{ten} {ngay}" for ten, ngay in cac_moc if ngay)


def sap_den_han(
    ds: list[SuKien], hom_nay: date, so_ngay: int = 60
) -> list[tuple[date, SuKien, str]]:
    """Các mốc từ hôm nay đến hết `so_ngay` ngày nữa, trừ của sự kiện `bi_thay_the`.

    Người gọi đưa vào sự kiện đã thay `giai_doan` bằng giai đoạn được phép: chỉ khai
    `bi_thay_the` mà chưa có bằng chứng thì không được mất mốc.
    """
    cuoi = hom_nay + timedelta(days=so_ngay)
    moc = []
    for sk in ds:
        if sk.giai_doan == "bi_thay_the":
            continue
        for truong, viec in (("ngay_hieu_luc", "có hiệu lực"), ("ngay_het_han", "hết hạn")):
            ngay = _ngay(sk, truong)
            if ngay is not None and hom_nay <= ngay <= cuoi:
                moc.append((ngay, sk, viec))
    return sorted(moc, key=lambda m: m[0])


# --- Kiểm khuôn ---


def kiem_khuon(sk: SuKien) -> None:
    loi = _loi_kieu_chu(sk, tru=("the", "bang_chung"))
    for truong in ("the", "bang_chung"):
        muc = getattr(sk, truong)
        if not isinstance(muc, list) or not all(la_chu(m) for m in muc):
            loi.append(f"{truong} phải là danh sách, mỗi mục là chữ")
    _bao(loi)

    if not re.fullmatch(r"[a-z0-9-]+", sk.id or ""):
        loi.append("id chỉ được gồm chữ thường không dấu, số và dấu gạch ngang")
    loi += _loi_trong(sk, ("ten", "thay_doi", "kenh"))
    if la_chu(sk.so_hieu) and not _so_hieu(sk):
        loi.append(
            "so_hieu phải có cả chữ lẫn số, có số ở trước dấu / đầu tiên và không còn dấu ba chấm,"
            " ví dụ 80/2026/NĐ-CP; chưa có, hoặc mới là dự thảo, tờ trình hay bản chưa ký, thì hãy"
            " để trống"
        )
    loi_giai_doan = _loi_giai_doan(sk)
    if loi_giai_doan:
        loi.append(loi_giai_doan)
    ngay = {}
    for truong in ("ngay_cong_bo", "ngay_hieu_luc", "ngay_het_han"):
        try:
            ngay[truong] = _ngay(sk, truong)
        except LoiKhuonMau as sai:
            loi.append(str(sai))
    hieu_luc, het_han = ngay.get("ngay_hieu_luc"), ngay.get("ngay_het_han")
    if hieu_luc and het_han and het_han < hieu_luc:
        loi.append("ngay_het_han không được trước ngay_hieu_luc")
    if sk.ngay_het_han and not la_chu(sk.sau_khi_het_han):
        loi.append("có ngay_het_han thì sau_khi_het_han phải nói điều gì áp dụng sau đó")
    _bao(loi)


def kiem_bang_chung(bc: BangChung) -> None:
    _bao(_loi_kieu_chu(bc))

    loi = _loi_trong(bc, ("id", "khang_dinh", "nguon_goc"))
    for truong, cho_phep in (("loai", _LOAI_BANG_CHUNG), ("trang_thai", _TRANG_THAI)):
        if getattr(bc, truong) not in cho_phep:
            loi.append(f"{truong} phải là một trong: {', '.join(cho_phep)}")
    if ngay_dau(bc.ngay_lay, "ngay") is None:
        loi.append("ngay_lay phải là ngày có thật, dạng 2026-12-24")
    if bc.trang_thai == "da_mo_nguon" and not la_chu(bc.doan_trich):
        loi.append("da_mo_nguon thì phải có doan_trich")
    for truong in ("ma_van_ban", "ma_doan_trich"):
        ma = getattr(bc, truong)
        if ma and not re.fullmatch(r"[0-9a-f]{64}", ma):
            loi.append(f"{truong} phải là mã SHA-256: 64 chữ số hex thường")
    url = bc.url or ""
    if _la_cua_app(url):
        loi.append("url trỏ về báo cáo của app, không được dùng làm bằng chứng")
    elif bc.loai == "tep_chu_app":
        if not _la_duong_dan_tuong_doi(url):
            loi.append(
                "url phải là đường dẫn tương đối tới tệp chủ app gửi, ví dụ tep/nghi-dinh.pdf;"
                " không nhận trang web, đường dẫn có .. hay tệp trong tam/"
            )
        elif _duoi_tep(url) not in _DUOI_TEP:
            loi.append(
                "url phải là tên một tệp chủ app gửi, có đuôi thuộc một trong các loại:"
                f" {', '.join(_DUOI_TEP)}"
            )
    elif not re.match(r"https?://[^/\s]", url, re.IGNORECASE):
        loi.append("url phải bắt đầu bằng http:// hoặc https://")
    elif bc.loai == "toan_van_co_quan" and not _MAY_CO_QUAN.fullmatch(_may_chu(url)):
        loi.append(
            "url không thuộc cơ quan nhà nước: hãy ghi loại bao,"
            f" hoặc trang_luat nếu là {' hay '.join(_TRANG_LUAT)}"
        )
    elif bc.loai == "trang_luat" and not any(_thuoc(_may_chu(url), t) for t in _TRANG_LUAT):
        if _MAY_CO_QUAN.fullmatch(_may_chu(url)):
            loi.append("url thuộc cơ quan nhà nước: hãy ghi loại toan_van_co_quan")
        else:
            loi.append(f"url không thuộc {' hay '.join(_TRANG_LUAT)}: hãy ghi loại bao")
    _bao(loi)


def _bao(loi: list[str]) -> None:
    if loi:
        raise LoiKhuonMau("; ".join(loi))


def _loi_kieu_chu(muc: BangChung | SuKien, tru: tuple[str, ...] = ()) -> list[str]:
    return [
        f"{f.name} phải là chữ, nên đặt trong ngoặc kép"
        for f in fields(muc)
        if f.name not in tru and not isinstance(getattr(muc, f.name), str | None)
    ]


def _loi_trong(muc: BangChung | SuKien, truong: tuple[str, ...]) -> list[str]:
    return [f"{t} không được để trống" for t in truong if not la_chu(getattr(muc, t))]


def _loi_giai_doan(sk: SuKien) -> str:
    cho_phep = _GIAI_DOAN_CUA.get(sk.loai)
    if cho_phep is None:
        return f"loai phải là một trong: {', '.join(_GIAI_DOAN_CUA)}"
    if sk.giai_doan not in cho_phep:
        return f"giai_doan của {sk.loai} phải là một trong: {', '.join(cho_phep)}"
    return ""


def _ngay(sk: SuKien, truong: str) -> date | None:
    """None khi để trống. Ngày sai thì báo lỗi, vì bỏ qua là lặng lẽ mất một mốc."""
    chu = getattr(sk, truong)
    if not chu:
        return None
    ngay = ngay_dau(chu, "ngay")
    if ngay is None:
        raise LoiKhuonMau(f"{truong} phải là ngày có thật, dạng 2026-12-24, hoặc để trống")
    return ngay


def _la_cua_app(url: str) -> bool:
    chu = url.strip().lower().replace("\\", "/")
    dia_chi = re.sub(r"^(?:[a-z][a-z0-9+.-]*://|file:)", "", chu)
    may = _may_chu(f"//{dia_chi}")
    doan = re.split(r"[/?#]+", dia_chi)[1:]
    if _thuoc(may, "claude.ai") or _thuoc(may, "claude.site"):
        return True
    if _thuoc(may, "github.com") or _thuoc(may, "githubusercontent.com"):
        if doan[:1] == ["repos"]:  # api.github.com/repos/<chủ>/<tên>
            del doan[0]
        return len(doan) > 1 and doan[1].removesuffix(".git") == _TEN_REPO
    if _thuoc(may, "github.io"):
        return doan[:1] == [_TEN_REPO]
    if chu.startswith(("http://", "https://")):
        return False
    doan = [d for d in posixpath.normpath(dia_chi).split("/") if d not in ("", "..")]
    # Đường dẫn tính từ gốc repo, hoặc đường dẫn đầy đủ đi qua thư mục của repo.
    return any(
        cha == _TEN_REPO and con in _THU_MUC_CUA_APP for cha, con in pairwise([_TEN_REPO, *doan])
    )


def _la_duong_dan_tuong_doi(url: str) -> bool:
    chu = url.strip().replace("\\", "/")
    dau, *con_lai = chu.split("/")
    # Có dấu chấm ở đoạn đầu thì là tên miền, như bao.vn/bai-1, trừ khi đó đã là tên tệp.
    la_tuong_doi = dau not in ("", "~") and ":" not in dau and not (con_lai and "." in dau)
    return la_tuong_doi and "tam" not in (dau, *con_lai) and ".." not in chu and "://" not in chu


def _duoi_tep(url: str) -> str:
    return posixpath.splitext(url.strip().replace("\\", "/"))[1].removeprefix(".").lower()


def _may_chu(url: str) -> str:
    """Tên máy chủ như trình duyệt hiểu, không kèm user@ và cổng. Rỗng khi địa chỉ hỏng."""
    try:
        return (urlsplit(url.replace("\\", "/")).hostname or "").rstrip(".")
    except ValueError:
        return ""


def _thuoc(may: str, ten_mien: str) -> bool:
    return may == ten_mien or may.endswith(f".{ten_mien}")


# --- Đọc tệp ---


def doc_su_kien(tep: Path) -> SuKien:
    return _doc(tep, SuKien, kiem_khuon)


def doc_bang_chung(tep: Path) -> BangChung:
    return _doc(tep, BangChung, kiem_bang_chung)


def _doc[T: (SuKien, BangChung)](tep: Path, lop: type[T], kiem: Callable[[T], None]) -> T:
    noi_dung = doc_yaml(tep)
    kieu = {f.name: f.type for f in fields(lop)}
    thieu = [f.name for f in fields(lop) if f.default is MISSING and f.name not in noi_dung]
    la = [str(t) for t in noi_dung if t not in kieu]
    loi = []
    if thieu:
        loi.append(f"thiếu trường: {', '.join(thieu)}")
    if la:
        loi.append(f"trường lạ: {', '.join(la)}")
    try:
        _bao(loi)
        # 'so_hieu:' bỏ trống thì YAML cho None.
        muc = lop(**{
            ten: "" if gia_tri is None and kieu[ten] is str else _ngay_ve_chu(gia_tri)
            for ten, gia_tri in noi_dung.items()
        })
        kiem(muc)
    except LoiKhuonMau as sai:
        raise LoiKhuonMau(f"{tep.name}: {sai}") from None
    if muc.id != tep.stem:
        raise LoiKhuonMau(f"{tep.name}: id {muc.id} phải trùng tên tệp")
    return muc


def _ngay_ve_chu(gia_tri: object) -> object:
    """YAML tự đổi 2027-01-01 không có ngoặc kép thành kiểu ngày."""
    if isinstance(gia_tri, list):
        return [g.isoformat() if isinstance(g, date) else g for g in gia_tri]
    return gia_tri.isoformat() if isinstance(gia_tri, date) else gia_tri
