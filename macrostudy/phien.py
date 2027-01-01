"""Nhật ký từng lần chạy, kết luận, và trạng thái của lần đang chạy trong ngày."""

import json
from dataclasses import asdict, dataclass, field, fields
from datetime import date, timedelta
from pathlib import Path

from macrostudy.chuoi import LoiKhuonMau, la_chu, ngay_dau

_LOAI_THAY_DOI = ("xac_suat_kich_ban", "trang_thai_the", "giai_doan_su_kien", "ke_hoach")


@dataclass(frozen=True)
class LanChay:
    ngay: str
    bat_buoc: list[str]
    lay_duoc: list[str]
    thieu: dict[str, str]  # mã -> lý do
    thay_doi: list[dict]
    hoan_tat: bool
    so_voi: str | None  # ngày của lần hoàn tất dùng để so
    khoang_trong: list[str]  # các Chủ nhật bị bỏ từ lần đó tới nay
    giai_doan: dict[str, str] = field(default_factory=dict)  # sự kiện -> giai đoạn được phép
    nhan: dict[str, str] = field(default_factory=dict)  # sự kiện -> điều phải lưu ý, nếu có
    moc: dict[str, str] = field(default_factory=dict)  # sự kiện -> ngày hiệu lực, ngày hết hạn
    # Trang quét đã tải và đọc được ngày, kể cả trang chưa lùi đủ nên vẫn nằm ở `thieu`.
    trang_da_mo: list[str] = field(default_factory=list)
    xac_suat: dict[str, int] = field(default_factory=dict)  # kịch bản -> phần trăm lúc chạy

    def __post_init__(self) -> None:
        _kiem_kieu(self)
        if ngay_dau(self.ngay, "ngay") is None:
            raise LoiKhuonMau(f"ngay {self.ngay!r} phải là ngày có thật, dạng 2026-12-27")
        for muc in self.thay_doi:
            if muc.get("loai") not in _LOAI_THAY_DOI:
                raise LoiKhuonMau(
                    f"thay_doi {muc!r}: loai phải là một trong: {', '.join(_LOAI_THAY_DOI)}"
                )
            if not la_chu(muc.get("id")):
                raise LoiKhuonMau(f"thay_doi {muc!r}: thiếu id")


@dataclass
class DangChay:
    ngay: str
    buoc: list[str] = field(default_factory=list)  # các bước đã xong
    lay_duoc: list[str] = field(default_factory=list)
    thieu: dict[str, str] = field(default_factory=dict)
    giai_doan: dict[str, str] = field(default_factory=dict)
    tep_su_kien: dict[str, str] = field(default_factory=dict)  # tệp su-kien đã đọc -> SHA-256
    # Ba trường dưới ghi mỗi nguồn kết nối dạng "chuỗi/nguồn".
    da_hoi: dict[str, str] = field(default_factory=dict)  # nguồn đã trả lời -> kỳ mới nhất nó có
    bi_tu_choi: list[str] = field(default_factory=list)  # mỗi lần nhập bị từ chối là một mục
    ly_do_tu_choi: dict[str, str] = field(default_factory=dict)  # nguồn vừa bị từ chối -> vì sao
    nguon_loi: dict[str, str] = field(default_factory=dict)  # chuỗi -> vì sao `tai` không lấy được
    # Ba trường dưới như trong LanChay.
    nhan: dict[str, str] = field(default_factory=dict)
    moc: dict[str, str] = field(default_factory=dict)
    trang_da_mo: list[str] = field(default_factory=list)


def thieu_gi(lc: LanChay) -> set[str]:
    """Nguồn bắt buộc không nằm ở lay_duoc lẫn thieu thì cũng là chưa lấy được."""
    return lc.thieu.keys() | (set(lc.bat_buoc) - set(lc.lay_duoc))


def ket_luan(lc: LanChay) -> str:
    if not lc.bat_buoc:
        return "CHƯA ĐỦ DỮ LIỆU"
    thieu = thieu_gi(lc)
    if lc.thay_doi:
        return "CÓ THAY ĐỔI" + (f" (thiếu {len(thieu)} nguồn)" if thieu else "")
    if thieu or not lc.hoan_tat:
        return "CHƯA ĐỦ DỮ LIỆU"
    return "KHÔNG ĐỔI" if lc.so_voi else "LẦN ĐẦU, CHƯA CÓ GÌ ĐỂ SO"


# --- Nhật ký ---


def ghi_lan_chay(lc: LanChay, thu_muc: Path) -> Path:
    tep = thu_muc / f"{lc.ngay}.json"
    if not lc.hoan_tat and tep.exists() and doc_lan_chay(tep).hoan_tat:
        raise LoiKhuonMau(f"{tep.name}: đã có bản hoàn tất, không ghi đè bằng bản chưa hoàn tất")
    _ghi_json(tep, asdict(lc) | {"ket_luan": ket_luan(lc)})
    return tep


def doc_lan_chay(tep: Path) -> LanChay:
    # Nhật ký cũ chưa có xac_suat.
    lc = _doc_json(tep, LanChay, them=("ket_luan",), mac_dinh={"xac_suat": {}})
    if f"{lc.ngay}.json" != tep.name:
        raise LoiKhuonMau(f"{tep.name}: ngay {lc.ngay} phải trùng tên tệp")
    return lc


def lan_hoan_tat_truoc(thu_muc: Path, hom_nay: date) -> LanChay | None:
    """Lần hoàn tất gần nhất trước `hom_nay`, không tính các lần chạy trong chính ngày đó."""
    lan = cac_lan_hoan_tat_truoc(thu_muc, hom_nay)
    return lan[-1] if lan else None


def cac_lan_hoan_tat_truoc(thu_muc: Path, hom_nay: date) -> list[LanChay]:
    """Mọi lần hoàn tất trước `hom_nay`, cũ đứng trước."""
    return _cac_lan_hoan_tat(thu_muc, date.min, hom_nay)


def da_chay_chu_nhat(thu_muc: Path, hom_nay: date) -> bool:
    """Có lần hoàn tất nào từ Chủ nhật gần nhất đến hôm nay không."""
    tu = chu_nhat_gan_nhat(hom_nay)
    return bool(_cac_lan_hoan_tat(thu_muc, tu, hom_nay + timedelta(days=1)))


def chu_nhat_gan_nhat(hom_nay: date) -> date:
    """Chủ nhật mở đầu tuần này; hôm nay là Chủ nhật thì là hôm nay."""
    return hom_nay - timedelta(days=hom_nay.isoweekday() % 7)


def _cac_lan_hoan_tat(thu_muc: Path, tu: date, truoc: date) -> list[LanChay]:
    """Các lần hoàn tất từ ngày `tu` đến trước ngày `truoc`, cũ đứng trước. Tệp hỏng thì báo lỗi."""
    if not thu_muc.is_dir():
        return []
    cac_lan = []
    for tep in sorted(thu_muc.iterdir()):
        if not tep.name.lower().endswith(".json"):
            continue
        ngay = ngay_dau(tep.name.removesuffix(".json"), "ngay")
        if ngay is None:
            raise LoiKhuonMau(f"{tep.name}: tên tệp phải là ngày chạy, dạng 2026-12-27.json")
        if tu <= ngay < truoc:
            cac_lan.append(doc_lan_chay(tep))
    return [lc for lc in cac_lan if lc.hoan_tat]


# --- So với lần trước ---


def chu_nhat_bi_bo(so_voi: date | None, hom_nay: date) -> list[str]:
    """Các Chủ nhật không có lần chạy nào từ sau `so_voi`.

    Chủ nhật gần nhất không tính, vì lần chạy hôm nay là cho Chủ nhật đó.
    """
    if so_voi is None:
        return []
    so_ngay = (chu_nhat_gan_nhat(hom_nay) - so_voi).days
    o_giua = (so_voi + timedelta(days=n) for n in range(1, so_ngay))
    return [ngay.isoformat() for ngay in o_giua if ngay.isoweekday() == 7]


def so_giai_doan(
    truoc: dict[str, str] | None, nay: dict[str, str], da_dong_y_bo: list[str] = []
) -> tuple[list[dict], dict[str, str]]:
    """Trả (thay_doi, thieu). `truoc` là None ở lần chạy đầu tiên, khi chưa có gì để so."""
    if truoc is None:
        return [], {}
    thay_doi = [
        {"loai": "giai_doan_su_kien", "id": ma, "tu": truoc.get(ma), "den": giai_doan}
        for ma, giai_doan in nay.items()
        if truoc.get(ma) != giai_doan
    ]
    thieu = {
        f"su_kien:{ma}": "có ở lần chạy trước, nay không đọc được"
        for ma in _vang_mat(truoc, nay, da_dong_y_bo)
    }
    return thay_doi, thieu


def giu_giai_doan(
    truoc: dict[str, str] | None, nay: dict[str, str], da_dong_y_bo: list[str]
) -> dict[str, str]:
    """Giai đoạn để ghi vào nhật ký. Sự kiện đang vắng mặt giữ giai đoạn cũ, để các tuần sau
    vẫn báo thiếu và khi nó quay lại vẫn có cái mà so."""
    return _vang_mat(truoc or {}, nay, da_dong_y_bo) | nay


def giu_nhan(truoc: LanChay | None, dc: DangChay, da_dong_y_bo: list[str]) -> dict[str, str]:
    """Nhãn để ghi vào nhật ký: giai đoạn cũ được giữ thì đi kèm nhãn cũ."""
    return _vang_mat(truoc.nhan if truoc else {}, dc.giai_doan, da_dong_y_bo) | dc.nhan


def giu_moc(truoc: LanChay | None, dc: DangChay, da_dong_y_bo: list[str]) -> dict[str, str]:
    """Mốc để ghi vào nhật ký: giai đoạn cũ được giữ thì đi kèm mốc cũ."""
    return _vang_mat(truoc.moc if truoc else {}, dc.giai_doan, da_dong_y_bo) | dc.moc


def doi_moc(truoc: LanChay | None, dc: DangChay) -> dict[str, tuple[str, str]]:
    """Sự kiện -> (mốc lần trước, mốc nay), chỉ gồm sự kiện đã có ở lần trước mà mốc đã đổi."""
    cu = truoc.giai_doan if truoc else {}
    hai_moc = {ma: (truoc.moc.get(ma, ""), dc.moc.get(ma, "")) for ma in dc.giai_doan if ma in cu}
    return {ma: (tu, den) for ma, (tu, den) in hai_moc.items() if tu != den}


def _vang_mat(
    truoc: dict[str, str], nay: dict[str, str], da_dong_y_bo: list[str]
) -> dict[str, str]:
    return {
        ma: giai_doan
        for ma, giai_doan in truoc.items()
        if ma not in nay and f"su_kien:{ma}" not in da_dong_y_bo
    }


def nguon_bat_buoc(
    khai_bao: list[str], da_dong_y_bo: list[str], truoc: LanChay | None
) -> list[str]:
    """Danh sách khai báo, cộng các nguồn lần trước còn bắt buộc mà chủ app chưa đồng ý bỏ."""
    cu = truoc.bat_buoc if truoc else []
    return list(dict.fromkeys([*khai_bao, *(ma for ma in cu if ma not in da_dong_y_bo)]))


# --- Trạng thái đang chạy ---


def doc_dang_chay(tep: Path, hom_nay: date) -> DangChay:
    """Trạng thái của hôm nay; chưa có tệp hoặc tệp của ngày khác thì bắt đầu từ trống."""
    trong = DangChay(hom_nay.isoformat())
    try:
        # Tệp do bản cũ của chương trình ghi thì chưa có các trường này.
        dc = _doc_json(tep, DangChay, mac_dinh={"da_hoi": {}, "bi_tu_choi": [], "nguon_loi": {}})
    except FileNotFoundError:
        return trong
    return dc if dc.ngay == trong.ngay else trong


def ghi_dang_chay(dc: DangChay, tep: Path) -> None:
    _ghi_json(tep, asdict(dc))


def da_lay(dc: DangChay, ma: str) -> None:
    dc.thieu.pop(ma, None)
    if ma not in dc.lay_duoc:
        dc.lay_duoc.append(ma)


def bao_thieu(dc: DangChay, ma: str, ly_do: str) -> None:
    if ma in dc.lay_duoc:
        dc.lay_duoc.remove(ma)
    dc.thieu[ma] = ly_do


# --- Tệp JSON ---


def _la_danh_sach(gia_tri: object, kieu: type) -> bool:
    return isinstance(gia_tri, list) and all(isinstance(muc, kieu) for muc in gia_tri)


_DUNG_KIEU = {
    str: lambda g: isinstance(g, str),
    bool: lambda g: isinstance(g, bool),
    str | None: lambda g: g is None or isinstance(g, str),
    list[str]: lambda g: _la_danh_sach(g, str),
    list[dict]: lambda g: _la_danh_sach(g, dict),
    dict[str, str]: lambda g: isinstance(g, dict) and _la_danh_sach([*g, *g.values()], str),
    dict[str, int]: lambda g: (
        isinstance(g, dict)
        and _la_danh_sach([*g], str)
        and all(type(so) is int for so in g.values())
    ),
}


def _kiem_kieu(muc: LanChay | DangChay) -> None:
    sai = [f.name for f in fields(muc) if not _DUNG_KIEU[f.type](getattr(muc, f.name))]
    if sai:
        raise LoiKhuonMau(f"sai kiểu ở trường: {', '.join(sai)}")


def _doc_json[T: (LanChay, DangChay)](
    tep: Path, lop: type[T], them: tuple[str, ...] = (), mac_dinh: dict = {}
) -> T:
    """Tệp phải có đúng các trường của `lop` và các trường `them`; `them` được bỏ đi khi đọc.

    Trường có trong `mac_dinh` thì được thiếu.
    """
    try:
        noi_dung = json.loads(tep.read_bytes().decode("utf-8"))
    except ValueError as loi:
        raise LoiKhuonMau(f"{tep.name}: tệp hỏng, không phải JSON hợp lệ") from loi
    if not isinstance(noi_dung, dict):
        raise LoiKhuonMau(f"{tep.name}: tệp hỏng, phải gồm các trường của một lần chạy")
    noi_dung = mac_dinh | noi_dung
    cac_truong = [f.name for f in fields(lop)]
    lech = noi_dung.keys() ^ {*cac_truong, *them}
    if lech:
        raise LoiKhuonMau(f"{tep.name}: thiếu hoặc thừa trường: {', '.join(sorted(lech))}")
    try:
        muc = lop(**{ten: noi_dung[ten] for ten in cac_truong})
        _kiem_kieu(muc)
    except LoiKhuonMau as loi:
        raise LoiKhuonMau(f"{tep.name}: {loi}") from loi
    return muc


def _ghi_json(tep: Path, noi_dung: dict) -> None:
    """Ghi ra tệp tạm rồi đổi tên, để bị ngắt giữa chừng thì bản cũ vẫn nguyên."""
    khoi = (json.dumps(noi_dung, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    tep.parent.mkdir(parents=True, exist_ok=True)
    tam = tep.with_name(f".{tep.name}.tam")
    try:
        tam.write_bytes(khoi)
        tam.replace(tep)
    finally:
        tam.unlink(missing_ok=True)
