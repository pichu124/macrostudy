"""Bằng chứng, sổ sự kiện và giai đoạn cao nhất mà bằng chứng cho phép."""

import hashlib
import posixpath
import re
import unicodedata
from calendar import monthrange
from collections.abc import Callable
from dataclasses import MISSING, dataclass, fields, replace
from datetime import date, datetime, timedelta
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
    r"|suspend|terminat|rescind|revok|repeal|withdr|supersed"
)

_LOAI_VAN_BAN = (
    r"(?:(?:bộ )?luật|pháp lệnh|nghị quyết|nghị định|quyết định|thông tư|chỉ thị|công văn"
    r"|công điện|thông báo|kết luận|kế hoạch|văn bản)"
)
# Số hiệu của bất kỳ văn bản nào, sau `_chuan_so_hieu`.
_SO_BAT_KY = (
    r"(?:\d+\w?(?:/\d{4})?[/-][a-zđ][\w/-]*|\d+ fr \d+|(?:executive order|proclamation) \d+)"
)

_DANG_NGAY = (
    (r"\d{1,2}/\d{1,2}/\d{4}", "%d/%m/%Y"),
    (r"\d{1,2}-\d{1,2}-\d{4}", "%d-%m-%Y"),
    (r"\d{1,2} tháng \d{1,2} năm \d{4}", "%d tháng %m năm %Y"),
    (r"\d{4}-\d\d-\d\d", "%Y-%m-%d"),
    (r"[a-z]+ \d{1,2}, \d{4}", "%B %d, %Y"),
)
_NGAY_DU = rf"(?:{'|'.join(khuon for khuon, _ in _DANG_NGAY)})"
_THANG_NAM = re.compile(
    r"(cuối |hết )?(?:(?:tháng )?(\d{1,2})(?:/| năm )(\d{4})|năm (\d{4}))(?![\d/])"
)

# Chữ của bản dự thảo. Chỉ dò trong đoạn trích, ngay trước nó và ở dòng đứng riêng đầu văn bản:
# trang của nghị định thật cũng có chữ "dự thảo" ở thực đơn.
_DU_THAO = re.compile(rf"dự thảo|dự án {_LOAI_VAN_BAN}|\bdraft\b")
# Mấy chữ này cũng có trong nội dung luật thật ("nhà ở đang xây dựng"), nên chỉ tính khi đứng
# trước số hiệu trong cùng câu, hoặc ngay sau nó.
_SAP_BAN_HANH = (
    r"(?:(?<!hồ sơ )(?<!theo )đề xuất"
    r"|đang(?: được)? (?:soạn thảo|xây dựng|hoàn thiện|lấy ý kiến)"
    r"|dự kiến (?:có hiệu lực|áp dụng)|(?:sẽ|chưa|sớm|dự kiến)(?: được)?(?: ký)?"
    r" (?:ký|ban hành|thông qua|trình)(?! [\w ]*(?:hướng dẫn|chi tiết)))"
)
_DU_THAO_NGAY_TRUOC = re.compile(rf"(dự thảo|dự án)(?: {_LOAI_VAN_BAN})?(?: số)? ?:? ?$")
_DONG_DU_THAO = re.compile(
    r"\W*(?:DỰ THẢO(?: (?:LẦN|NGÀY|SỐ))?|[Dd]ự thảo (?:lần|ngày|số) ?(?:thứ )?\d)[\W\d]*"
)

# --- Đoạn trích có phải của chính văn bản mang số hiệu đó không ---

# Trước số chỉ có loại, tên văn bản hay nhãn "số ký hiệu". Tên của luật sửa đổi và của Luật Ban
# hành văn bản có nêu loại văn bản khác ở bên trong.
_TEN_TRUOC_SO = re.compile(
    r"(?:\bluật (?:sửa đổi|ban hành văn bản)[^.;:?/\d]*"
    rf"|\b{_LOAI_VAN_BAN}(?:(?!\b{_LOAI_VAN_BAN}\b)[\w ,()-])*|\bsố(?:[ /](?:ký )?hiệu)?):? ?$"
)
_NHAN_DAU_TRANG = re.compile(r"(?:(?:bộ )?luật |nghị quyết )?số ?: ?")
_DIEU_KHOAN = re.compile(r"(?:,? ?(?:và )?\b(?:điểm|khoản|điều) \w{1,4}\b)+(?: của)? ?$")
# Trước nữa là đầu câu, hoặc chữ cho thấy văn bản đó đang được nêu ra để dẫn.
_DAN_VAO = re.compile(
    r"(?:(?:^|[.;?\"“(\[-]) ?(?:tại|với|thực hiện|xem chi tiết|tải về)?"
    r"|\b(?:ban hành|thông qua|ký|công bố|toàn văn|giới thiệu|có|theo"
    r"|(?:theo|được) quy định tại|bằng|bởi|từ ngày)) ?$"
)
# Các chữ này dẫn vào được cả hai kiểu, nên phần câu phía trước phải không nói về văn bản khác.
_DAN_VAO_CHUA_CHAC = re.compile(r"(?:[,:]|\btại) ?$")
_CO_HIEU_LUC_TU = re.compile(r" có hiệu lực(?: thi hành)?(?: kể)? từ\b")
_NOI_VAN_BAN_KHAC = re.compile(
    r"\b(?:căn cứ|sửa đổi|bổ sung|hướng dẫn|thi hành|ý kiến|góp ý|thẩm định|trình|trước đây|so với"
    r"|thay (?:thế|cho)|bãi bỏ|h[ủu][ỷy]|ngưng|ngừng|dừng|hoãn|lùi|thôi|chấm dứt|hết hiệu lực)\b"
)
_SO_HIEU_VIET = re.compile(r"\d+\w?[/-]\S+")
# Hai loại này của Quốc hội đánh số riêng, nên trùng số hiệu được.
_LOAI_QUOC_HOI = re.compile(r"(?<!pháp )luật|nghị quyết")

# --- Đoạn trích nói văn bản có số hiệu đó thôi áp dụng, hoặc bị lùi ngày ---

# Động từ đứng trước số hiệu: chỉ tính khi giữa hai bên không còn gì ngoài các chữ ở `_CHU_NOI`.
_THOI_TRUOC = re.compile(
    r"(?<!không )(?<!chưa )\b(?:thay(?: thế)?(?: cho)?|bãi bỏ|h(?:ủy|uỷ)(?: bỏ)?|đình chỉ|ngưng"
    r"|ngừng|dừng|thu hồi|rút(?! gọn)|chấm dứt|hết hiệu lực"
    r"|(?:không|thôi)(?: tiếp tục)? (?:áp dụng|thi hành|thực hiện))\b"
)
_LUI_TRUOC = re.compile(
    r"\b(?:lùi|hoãn|(?:dời|chuyển|kéo dài|điều chỉnh|thay đổi|sửa đổi) (?:ngày|thời điểm)"
    r"|chưa (?:áp dụng|thi hành|thực hiện))\b"
)
_CHU_NOI = re.compile(
    rf"{_SO_BAT_KY}|(?:\b(?:kể )?từ )?(?:\bngày )?{_NGAY_DU}|\b(?:[a-zđ]|\d+)[).]|[,;:()\"“”-]"
    rf"|\b(?:{_LOAI_VAN_BAN}(?: quy phạm pháp luật)?|(?:thủ tướng )?chính phủ|quốc hội|số|việc"
    r"|toàn bộ|các|một số|hiệu lực|có|bắt đầu|thi hành|thực hiện|áp dụng|thời điểm|thời hạn|ngày"
    r"|của|sau|đây|gồm|và)\b"
)
# Có chữ này trong phần tên thì động từ nhắm vào một phần, hoặc vào văn bản khác.
_KHONG_NHAM_VAO = re.compile(
    r"\b(?:theo|tại|khoản|điều|(?<!thời )điểm|bằng|ban hành|hướng dẫn|chi tiết|quy định)\b"
)

# Sau số hiệu là vị ngữ của chính nó, cách nhau nhiều nhất là ngày, nơi ban hành, tên gọi.
_SAU_SO = (
    rf"^(?: ?\([^)]*\))?(?:,? ngày {_NGAY_DU})?(?:,? của (?:(?:thủ tướng )?chính phủ|\w+ \w+))?"
    r"(?:,? về [^.;,]{0,90}?)?,?"
)
_BO = r"(?:bãi bỏ|thay thế|h(?:ủy|uỷ)(?: bỏ)?|đình chỉ|(?:tạm )?(?:ngưng|ngừng|dừng)|thu hồi)"
_THOI_SAU = re.compile(
    rf"{_SAU_SO}(?: (?:đã|sẽ|nay|tạm|tạm thời))*"
    r" (?:(?:hết|mất|không còn|chấm dứt|ngưng|ngừng) hiệu lực|(?:bị )?(?:tuyên )?vô hiệu"
    rf"|(?:bị|được)(?: {_LOAI_VAN_BAN}[^.;,]{{0,60}}?)? {_BO}(?: hiệu lực)?|hết thời hạn"
    r"|(?:không|không còn|thôi|ngưng|ngừng|dừng)(?: được)?(?: tiếp tục)?)"
    r"(?: (?:áp dụng|thi hành|thực hiện|toàn bộ))*"
    r"(?= (?:kể|từ|vào|đến|cho|khi|ngày|bởi|bằng|theo|do|và|nhưng|nên|thì|để|trước|sau)\b"
    r"|[ ,.;)]*$|[,.;])"
)
_LUI_SAU = re.compile(
    rf"{_SAU_SO}(?: (?:đã|sẽ|nay|được|bị|tạm|tạm thời))*"
    r" (?:chưa (?:có hiệu lực|áp dụng|thi hành|thực hiện)|(?:lùi|hoãn|dời)"
    r"(?: (?:việc|ngày|thời điểm|có|hiệu lực|thi hành|áp dụng|thực hiện))*)"
    r"(?= (?:kể|từ|đến|tới|sang|cho)\b|[ ,.;)]*$|[,.;])"
)
_TINH_TRANG = (
    rf"^(?:(?!{_SO_BAT_KY}|tình trạng).)*tình trạng(?: hiệu lực)?:? (?:(?:đã|tạm) )?"
    r"(?:hết|mất|không còn|ngưng|ngừng|chưa có) hiệu lực(?! (?:thi hành )?một phần)"
)
_TINH_TRANG_THOI = re.compile(_TINH_TRANG)
# Số hiệu đứng sau các chữ này thì vị ngữ phía sau là của điều, phụ lục hay văn bản khác.
_KHONG_CHU_NGU = re.compile(
    r"(?:\b(?:của|theo|tại|ngày|thời điểm|khi|sửa đổi|bổ sung|chi tiết|hướng dẫn|hướng dẫn thi hành"
    r"|thay thế|thay cho|bãi bỏ|điểm \w)|\d) ?$"
)
_MOT_PHAN = re.compile(r"^[^.;]*\b(?:đối với|with respect to)\b")

_BO_ANH = (
    r"(?:(?:repeal|supersed|suspen|terminat|resci|revo[ck]|withdr|vacat|enjoin|remov|cancel"
    r"|invalidat|nullif|annul|paus)\w*|stay(?:s|ed)?|sets? aside|str(?:ikes?|uck)(?: down)?)"
)
_LUI_ANH = r"(?:delay|postpon)\w*"
# Có "by" ngay sau động từ thì chính văn bản đó làm việc ấy. Danh từ đứng sát số hiệu thì cả cụm
# là tên của văn bản: "Suspension of Additional Duties (91 FR 12345)".
_TOI_SO_ANH = (
    r"(?! by\b)(?:(?: (?:the|of|to|effective|date|action|final|rule|notice|order|published|at|in|by"
    r"|under|imposed|additional|duties|tariffs))* (?:of|at|by|in|under|to|the|decree))? \(?$"
)
_THOI_TRUOC_ANH = re.compile(rf"\b{_BO_ANH}{_TOI_SO_ANH}")
_LUI_TRUOC_ANH = re.compile(rf"\b{_LUI_ANH}{_TOI_SO_ANH}")
_SAU_SO_ANH = r"^(?: of [a-z]+ \d+, \d{4})?(?: \([^)]*\))?,?(?: which)?"
_TRO_ANH = r" (?:is|are|was|were|has been|have been|shall|will)(?: be)?(?: hereby)?"
_THOI_SAU_ANH = re.compile(
    rf"{_SAU_SO_ANH}(?:{_TRO_ANH} (?:{_BO_ANH}|no longer|unlawful|invalid|void)"
    r"| (?:has )?expire[ds]| terminate[ds])\b"
)
_LUI_SAU_ANH = re.compile(rf"{_SAU_SO_ANH}{_TRO_ANH} {_LUI_ANH}")
# Văn bản tiếng Anh thì chỉ loại khi chữ ngay trước số hiệu cho thấy là văn bản khác.
_ANH_NOI_VE_VAN_BAN_KHAC = re.compile(rf"\b(?:amend\w*|{_BO_ANH}|{_LUI_ANH}){_TOI_SO_ANH}")

# Câu lạ hơn các khuôn ở trên thì không kết luận, chỉ nhắc phiên mở lại văn bản mà đọc.
_THOI_PHAN_NAO = re.compile(
    r"(?<!ngày )(?:hết|mất|không còn|ngưng|ngừng|chấm dứt) hiệu lực|vô hiệu"
    r"|là trái (?!phiếu)|(?:bị|được)(?: tạm)? (?:bãi bỏ|thay (?:thế|bằng)|h(?:ủy|uỷ) bỏ|đình chỉ)"
    r"|(?:thôi|ngưng|ngừng|dừng|chưa|không)(?: tiếp tục)?"
    r" (?:áp dụng|thi hành|thực hiện)(?! đối với)"
)
_CO_THE_THOI = re.compile(
    rf"{_THOI_PHAN_NAO.pattern}|\b(?:ngưng|ngừng|dừng|hoãn|lùi|dời|thôi|đình chỉ|chấm dứt|kết thúc"
    r"|bãi bỏ|h[ủu][ỷy]|thay (?:thế|cho)|trái (?:pháp )?luật|(?:hết|không còn) hạn"
    r"|(?:kéo dài|điều chỉnh|thay đổi|sửa đổi) (?:ngày|thời điểm))\b"
    r"|\b(?:no longer|set aside|str(?:uck|iking)|stayed|abeyance|unlawful|invalid\w*"
    r"|(?:vacat|enjoin|nullif|annul|paus|expir|rescind|revok|repeal)\w*|withdraws"
    r"|(?:is|are|was|were|been|be|hereby) (?:hereby )?(?:suspended|terminated|withdrawn))\b"
)

_TU_NGAY = re.compile(r"\b(?:từ|vào|effective|beginning|on)(?: ngày)? ")
_DEN_NGAY = re.compile(r"\b(?:đến|tới|sang|until|through)(?: hết)?(?: ngày)? ")
# "Từ ngày Luật Thuế mới có hiệu lực" thì không biết đã tới chưa. "Từ ngày ký", "từ ngày Nghị định
# này có hiệu lực" thì coi như đã tới, vì văn bản nói câu đó đã ra rồi.
_TU_NGAY_CHUA_RO = re.compile(
    rf"\btừ ngày (?!\d|ký\b|ban hành|thông qua|công bố|{_LOAI_VAN_BAN} này)"
)

# "Nghị định này có hiệu lực ...", không phải của một điều, của giấy phép cấp theo nghị định, hay
# "từ ngày Nghị định này có hiệu lực đến ...".
_NAY = (
    r"(?<!\d )(?<!điểm \w )(?<!\bcủa )(?<!\btheo )(?<!\btại )(?<!\bkhi )(?<!\bngày )(?<!thời điểm )"
    rf"\b{_LOAI_VAN_BAN}"
)
_AP_DUNG = (
    r"(?: (?:đã|sẽ|chỉ|được|bắt đầu))* (?:có hiệu lực|áp dụng|thi hành|thực hiện)(?: thi hành)?"
)
_TU = r"(?: kể)? từ(?: ngày)? "
_DEN = (
    rf"(?:{_TU}(?:{_NGAY_DU}|\d{{1,2}}/\d{{1,2}}|ký(?: ban hành)?))?,?(?: cho)?"
    r" (?:đến|tới)(?: hết)?(?: ngày)? "
)
_HIEU_LUC_TU = re.compile(
    rf"{_NAY}(?:(?!\b{_LOAI_VAN_BAN}\b)[^.;])*? có hiệu lực(?: thi hành)?{_TU}"
    r"|\bngày có hiệu lực:? (?:từ )?"
    r"|\b(?:effective|take effect|applicable)(?: on| as of| from| beginning)? "
)
_HIEU_LUC_TU_SAU_SO = re.compile(rf"{_SAU_SO}{_AP_DUNG}{_TU}")
_HIEU_LUC_DEN = re.compile(
    rf"{_NAY} này{_AP_DUNG}{_DEN}|\bngày hết hiệu lực:? |\beffective[^.;]*? (?:through|until) "
)
_HIEU_LUC_DEN_SAU_SO = re.compile(rf"{_SAU_SO}{_AP_DUNG}{_DEN}")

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
    can_cu_thoi_ap_dung: str = ""  # mã của bằng chứng cho thấy luật này bị ngưng hay thay thế


def xac_nhan_trich(bc: BangChung, van_ban: str) -> BangChung:
    """Bản mới của `bc`: `da_mo_nguon` chỉ khi đoạn trích có nguyên văn trong `van_ban`."""
    trich = _gop(bc.doan_trich)
    khuon = _NGOAI_CON_SO + re.escape(trich) + _NGOAI_CON_SO
    gop = _gop(van_ban)
    cho_khop = [k.start() for k in re.finditer(khuon, gop)] if trich else []
    if cho_khop:
        return replace(
            bc,
            trang_thai="da_mo_nguon",
            ma_van_ban=_sha256(van_ban),
            ma_doan_trich=_sha256(trich),
            du_thao=_chu_de_xuat(van_ban)
            or _dong_du_thao(van_ban)
            or _chu_du_thao(trich, gop, cho_khop),
        )
    return replace(bc, trang_thai="chi_thay_tom_tat", ma_van_ban="", ma_doan_trich="", du_thao="")


def _chu_de_xuat(van_ban: str) -> str:
    """Cụm chữ cho thấy văn bản tiếng Anh mới là đề xuất; rỗng khi không thấy."""
    gop = _gop(van_ban)
    # Mục không nói văn bản là gì ("Notice.", hay tên mục ở mục lục) thì xét tiếp đoạn sau.
    for muc in re.findall(r"\bACTION:(.{0,500}?)\bSUMMARY:", gop):
        muc = muc.lower()
        if cum := _cum_de_xuat(muc):
            return cum
        if _QUY_DINH.search(muc) or _ACTION_DA_BAN_HANH.search(muc):
            return ""
    return _cum_de_xuat(_CAU_DAN_DE_NGHI.sub("", gop.lower())[:2000])


def _dong_du_thao(van_ban: str) -> str:
    """Có chữ "DỰ THẢO" đứng riêng một dòng trước Điều đầu tiên.

    Mục "Dự thảo" ở thực đơn viết chữ thường và không kèm số lần hay ngày, nên không tính.
    """
    for dong in unicodedata.normalize("NFC", van_ban).splitlines():
        dong = _gop(dong)
        if re.match(r"Điều \d", dong):
            return ""
        if _DONG_DU_THAO.fullmatch(dong):
            return "dự thảo"
    return ""


def _chu_du_thao(trich: str, van_ban: str, cho_khop: list[int]) -> str:
    """Như `_chu_de_xuat`, cho văn bản tiếng Việt. `cho_khop` là các chỗ có đoạn trích."""
    chu = _chuan_so_hieu(trich)
    if cum := _DU_THAO.search(chu) or _sap_ban_hanh(chu):
        return cum[0]
    for cho in cho_khop:
        if cum := _DU_THAO_NGAY_TRUOC.search(van_ban[max(0, cho - 60) : cho].lower()):
            return cum[1]
    return ""


def _sap_ban_hanh(chu: str) -> re.Match | None:
    """Chữ cho thấy văn bản có số hiệu còn đang soạn; đoạn trích không có số thì xét cả đoạn."""
    cac_so = list(re.finditer(_SO_BAT_KY, chu))
    if not cac_so:
        return re.search(_SAP_BAN_HANH, chu)
    for so in cac_so:
        truoc = re.split(r"[.;?]", chu[: so.start()])[-1]
        sau = re.match(rf"(?:{_SAU_SO[1:]}) ({_SAP_BAN_HANH})", chu[so.end() :])
        if cum := re.search(_SAP_BAN_HANH, truoc) or (sau and re.search(_SAP_BAN_HANH, sau[1])):
            return cum
    return None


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
        ma, chua_du = sk.can_cu_thoi_ap_dung, f"chưa đủ để ghi là {TEN_GIAI_DOAN[sk.giai_doan]}"
        can_cu = next((b for b in da_mo if b.id == ma), None)
        if can_cu is None:
            return "phat_tin_hieu", (
                f"can_cu_thoi_ap_dung {f'đang ghi {ma}' if ma else 'còn trống'}, {chua_du};"
                " hãy ghi ở đó mã của văn bản cho thấy luật này thôi áp dụng, có trong bang_chung và"
                " đã qua doi-chieu"
            )
        # Chưa từng thành luật thì chính đề xuất bị rút, và văn bản rút nó vẫn mang tên đề xuất.
        if can_cu.du_thao and _so_hieu(sk):
            return "phat_tin_hieu", f"{ma} là {_moi_la_de_xuat(can_cu.du_thao)}, {chua_du}"
        la_ban_goc = can_cu.loai in _BAN_GOC and not can_cu.du_thao
        noi_ro = la_ban_goc and _THOI_AP_DUNG.search(_chuan(can_cu.doan_trich))
        return sk.giai_doan, "" if noi_ro else _CHUA_DOI_CHIEU

    khai = GIAI_DOAN.index(sk.giai_doan)
    thieu_van_ban = ""
    if khai >= _DA_BAN_HANH:
        so_hieu = _so_hieu(sk)
        van_ban = [b for b in da_mo if b.loai != "bao"]
        neu_so_hieu = [b for b in van_ban if _neu_so_hieu(b, sk)]
        khop = [b for b in neu_so_hieu if not b.du_thao]
        de_xuat = [b.du_thao for b in van_ban if b.du_thao and _quanh_so_hieu(b, so_hieu)]
        goc_khop = any(b.loai in _BAN_GOC for b in khop)
        if goc_khop or _co_hai_trang_luat(khop):
            giai_doan, ly_do = _theo_ngay(sk, hom_nay)
            nhan = ["" if goc_khop else _CHUA_DOI_CHIEU, ly_do]
            return giai_doan, "; ".join(filter(None, nhan))
        if not so_hieu:
            thieu_van_ban = "chưa có số hiệu" + ("" if co_ban_goc else "; chưa có toàn văn")
        elif de_xuat:
            thieu_van_ban = _moi_la_de_xuat(de_xuat[0])
        elif not khop and any(_quanh_so_hieu(b, so_hieu) for b in van_ban):
            thieu_van_ban = (
                "đoạn trích chưa cho thấy đây là chính văn bản mang số hiệu đó;"
                " hãy trích dòng ghi số hiệu ở đầu văn bản"
            )
        elif co_ban_goc:
            thieu_van_ban = "toàn văn chưa nêu số hiệu"
        elif _co_hai_trang_luat(da_mo):
            thieu_van_ban = "đoạn trích trên trang luật chưa nêu số hiệu"
        elif khop:
            thieu_van_ban = (
                "mới có một trang luật, cần trang cơ quan nhà nước hoặc trang luật thứ hai"
            )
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

    Vào `NGOAI_CHUOI` thì bằng chứng mới phải là chính `can_cu_thoi_ap_dung`. Ra khỏi đó thì bằng
    chứng cũ của luật cũng qua được các luật khác; riêng hết hạn là do ngày, không cần tin mới.
    """
    if giai_doan in NGOAI_CHUOI:
        bc = [b for b in bc if b.id == sk.can_cu_thoi_ap_dung]
    elif sk.loai != "chinh_tri" and (truoc not in NGOAI_CHUOI or giai_doan == "het_han"):
        return False
    return not any(b.trang_thai == "da_mo_nguon" and b.ngay_lay > tu_ngay for b in bc)


# --- Xét một sự kiện trong một lần chạy ---


@dataclass(frozen=True)
class XetSuKien:
    giai_doan: str  # rỗng thì hôm nay chưa kết luận được, nhật ký giữ giai đoạn cũ
    nhan: str
    thieu: list[str]  # vì sao sự kiện này tính là thiếu
    nhac: list[str]
    giai_doan_xet_moc: str  # dùng khi tìm mốc sắp đến hạn; rỗng thì không còn mốc nào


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
    khac = _bang_chung_noi_khac(sk, cac_bc)
    trai, ngo = _noi_khong_hieu_luc(sk, giai_doan, bc, khac, hom_nay)
    if trai:
        ly_do = (
            f"{trai} nói luật này không còn, hoặc chưa có, hiệu lực vào hôm nay; hãy sửa giai_doan"
            " hoặc ngày theo đoạn trích đó, hay "
        ) + (
            "bỏ nó khỏi bang_chung nếu nó đã lỗi thời"
            if trai in sk.bang_chung
            else "lấy bằng chứng mới hơn cho sự kiện này nếu luật vẫn áp dụng"
        )
        return XetSuKien("", "", [ly_do], nhac, _xet_moc_theo(truoc, giai_doan) or giai_doan)
    if ngo:
        nhac.append(
            f"{', '.join(ngo)} có chữ hay ngày cho thấy luật này có thể đã thôi áp dụng, bị lùi"
            " ngày hoặc bị sửa một phần, hãy đọc lại văn bản đó"
        )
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
            if giai_doan in NGOAI_CHUOI:
                ly_do += f" để làm can_cu_thoi_ap_dung (đang ghi {sk.can_cu_thoi_ap_dung})"
            return XetSuKien("", "", [ly_do], nhac, _xet_moc_theo(truoc, giai_doan))
    nhac = nghi_ngay(sk, giai_doan, bc) + nhac
    # Còn nhãn là chưa đối chiếu bản gốc: ghi nhầm thì luật vẫn còn mốc, nên vẫn phải nhắc.
    het_moc = giai_doan == "bi_thay_the" and not nhan
    return XetSuKien(giai_doan, nhan, thieu, nhac, "" if het_moc else giai_doan)


def _xet_moc_theo(truoc: str, nay: str) -> str:
    """Khi thiếu thì xét mốc theo giai đoạn trước, trừ khi lần trước đã bị thay thế mà nay không
    còn chắc."""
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


def nghi_ngay(sk: SuKien, giai_doan: str, bc: list[BangChung]) -> list[str]:
    """Những điều đáng ngờ về các ngày đã ghi. `giai_doan` là giai đoạn được phép."""
    nghi = []
    da_mo = [b for b in bc if b.trang_thai == "da_mo_nguon"]
    for truong in ("ngay_hieu_luc", "ngay_het_han"):
        ngay = _ngay(sk, truong)
        if ngay and giai_doan in TU_BAN_HANH and not any(_neu_ngay(b, ngay) for b in da_mo):
            nghi.append(f"{truong} {ngay} không có trong đoạn trích nào đã mở")
    hieu_luc, cong_bo = _ngay(sk, "ngay_hieu_luc"), _ngay(sk, "ngay_cong_bo")
    if hieu_luc and cong_bo and hieu_luc < cong_bo:
        nghi.append(f"ngay_hieu_luc {hieu_luc} đứng trước ngay_cong_bo {cong_bo}")
    return nghi


def nhac_van_ban_moi(sk: SuKien, cac_xet: dict[str, XetSuKien]) -> list[str]:
    """Văn bản ghi ở `thay_the_boi` đã có hiệu lực mà luật cũ vẫn được tính như chưa có gì đổi."""
    moi, giai_doan = cac_xet.get(sk.thay_the_boi or ""), cac_xet[sk.id].giai_doan
    if giai_doan not in ("da_ban_hanh", "co_hieu_luc") or not moi or moi.giai_doan != "co_hieu_luc":
        return []
    return [
        f"{sk.thay_the_boi} ghi ở thay_the_boi đã có hiệu lực mà luật này vẫn được tính là"
        f" {TEN_GIAI_DOAN[giai_doan]}"
    ]


def _bang_chung_noi_khac(sk: SuKien, cac_bc: dict[str, BangChung]) -> list[BangChung]:
    """Bằng chứng của sự kiện khác, lấy không sớm hơn bằng chứng mới nhất của sự kiện này.

    Luật mới thường nêu số của luật cũ mà nó thay. Bản cũ hơn thì đã được xem lại rồi.
    """
    tu_ngay = max(cac_bc[ma].ngay_lay for ma in sk.bang_chung) if sk.bang_chung else ""
    khac = (b for ma, b in cac_bc.items() if ma not in sk.bang_chung)
    return [b for b in khac if b.ngay_lay >= tu_ngay]


def _noi_khong_hieu_luc(
    sk: SuKien, giai_doan: str, bc: list[BangChung], khac: list[BangChung], hom_nay: date
) -> tuple[str, list[str]]:
    """(mã bằng chứng nói rõ hôm nay luật này không có hiệu lực, các mã chỉ đáng ngờ).

    Luật mới ở mức đã ban hành thì không xét các đoạn trích nói nó chưa có hiệu lực.
    """
    if giai_doan not in ("da_ban_hanh", "co_hieu_luc"):
        return "", []
    da_mo = [b for b in bc if b.trang_thai == "da_mo_nguon" and not b.du_thao]
    khac = [b for b in khac if b.trang_thai == "da_mo_nguon" and not b.du_thao]
    ngo = []
    for b in [*da_mo, *khac]:
        trai = [
            _loi_quanh_so(sk, giai_doan, truoc, sau, hom_nay)
            for truoc, sau in _quanh_so_hieu(b, _so_hieu(sk))
        ]
        if giai_doan == "co_hieu_luc" and b in da_mo:
            trai.append(_ngay_noi_nguoc(sk, b, da_mo, hom_nay))
        if True in trai:
            return b.id, []
        if None in trai:
            ngo.append(b.id)
    return "", ngo


def _loi_quanh_so(sk: SuKien, giai_doan: str, truoc: str, sau: str, hom_nay: date) -> bool | None:
    """Câu có số hiệu nói hôm nay luật đó không áp dụng: True là nói rõ, None là đáng ngờ."""
    chu = f"{truoc}{_so_hieu(sk)}{sau}"
    chu_ngu = not _KHONG_CHU_NGU.search(_truoc_ten(truoc))
    if (
        _nham_ca_van_ban(_THOI_TRUOC, truoc, sau)
        or _THOI_TRUOC_ANH.search(truoc)
        or (chu_ngu and _THOI_SAU.search(sau))
        or _TINH_TRANG_THOI.search(sau)
        or _THOI_SAU_ANH.search(sau)
    ):
        return None if _MOT_PHAN.search(sau) else _da_thoi(chu, hom_nay)
    if (
        _nham_ca_van_ban(_LUI_TRUOC, truoc, sau)
        or _LUI_TRUOC_ANH.search(truoc)
        or (chu_ngu and _LUI_SAU.search(sau))
        or _LUI_SAU_ANH.search(sau)
    ):
        cac_ngay = _cac_ngay(chu) + _cac_ngay_sau(_DEN_NGAY, chu)
        return giai_doan == "co_hieu_luc" and (not cac_ngay or max(cac_ngay) > hom_nay)
    if _la_chinh_no(sk, truoc, sau) and _SO_HIEU_VIET.fullmatch(_so_hieu(sk)):
        ve_no = re.split(rf"[.;]|{_SO_BAT_KY}|\b{_LOAI_VAN_BAN}\b", sau)[0]
        return None if _THOI_PHAN_NAO.search(ve_no) else False
    return None if _CO_THE_THOI.search(chu) else False


def _nham_ca_van_ban(khuon: re.Pattern, truoc: str, sau: str) -> bool:
    """Động từ trong `khuon` nhắm vào cả văn bản có số hiệu, không phải một phần hay thứ khác."""
    for k in khuon.finditer(truoc):
        giua = truoc[k.end() :]
        if _KHONG_NHAM_VAO.search(giua) or _CHU_NOI.sub("", _truoc_ten(giua)).strip():
            continue
        # "Bãi bỏ Nghị định A, Nghị định B có hiệu lực từ ...": B là câu mới.
        if not (re.search(_SO_BAT_KY, giua) and _CO_HIEU_LUC_TU.match(sau)):
            return True
    return False


def _truoc_ten(truoc: str) -> str:
    """Phần đứng trước loại và tên của văn bản có số hiệu."""
    ten = _TEN_TRUOC_SO.search(truoc)
    return truoc[: ten.start()] if ten else truoc


def _da_thoi(chu: str, hom_nay: date) -> bool | None:
    """Lời nói luật thôi áp dụng đã ứng vào hôm nay chưa; None khi không rõ từ ngày nào."""
    tu, den = _cac_ngay_sau(_TU_NGAY, chu), _cac_ngay_sau(_DEN_NGAY, chu)
    if tu:
        if max(tu) > hom_nay:
            return False
    elif _TU_NGAY_CHUA_RO.search(chu):
        return None
    elif not den:
        if cac_ngay := _cac_ngay(chu):
            return max(cac_ngay) <= hom_nay
        return None if " sẽ " in chu else True
    return None if den and max(den) < hom_nay else True


def _ngay_noi_nguoc(sk: SuKien, b: BangChung, da_mo: list[BangChung], hom_nay: date) -> bool | None:
    """Ngày hiệu lực hay ngày hết hạn trong đoạn trích trái với việc hôm nay luật có hiệu lực."""
    chu, so_hieu = _chuan(b.doan_trich), _so_hieu(sk)
    # "Nghị định này có hiệu lực từ ..." cũng tính, miễn là không nêu số hiệu khác.
    chinh_no = _neu_so_hieu(b, sk)
    if not chinh_no and re.search(_SO_BAT_KY, _chuan_so_hieu(b.doan_trich)):
        return False
    sau_so = [
        sau
        for truoc, sau in _quanh_so_hieu(b, so_hieu)
        if not _KHONG_CHU_NGU.search(_truoc_ten(truoc)) and not _MOT_PHAN.search(sau)
    ]
    hieu_luc, het_han = _ngay(sk, "ngay_hieu_luc"), _ngay(sk, "ngay_het_han")
    if (tu := _cac_ngay_sau(_HIEU_LUC_TU_SAU_SO, *sau_so)) and min(tu) > hom_nay:
        return True
    if (tu := _cac_ngay_sau(_HIEU_LUC_TU, chu)) and min(tu) > hom_nay:
        # "Nghị định này" có khi là văn bản khác, nên đã có chỗ ghi đúng ngày kia thì chỉ nhắc.
        return None if hieu_luc and any(_neu_ngay(m, hieu_luc) for m in da_mo) else True
    # Ngày hết hạn đã ghi mà có đoạn trích làm chứng thì luật đã được kéo dài.
    if het_han and any(_neu_ngay(m, het_han) for m in da_mo):
        return False
    den = _cac_ngay_sau(_HIEU_LUC_DEN, chu) + _cac_ngay_sau(_HIEU_LUC_DEN_SAU_SO, *sau_so)
    if den and max(den) < hom_nay:
        return True
    den = _cac_ngay_sau(_DEN_NGAY, chu) if chinh_no else []
    return None if den and max(den) < hom_nay else False


def _cac_ngay_sau(khuon: re.Pattern, *cac_chu: str) -> list[date]:
    """Ngày đứng ngay sau mỗi chỗ khớp; sau đó không phải một ngày thì bỏ qua."""
    ngay = (_doc_ngay(chu[k.end() :]) for chu in cac_chu for k in khuon.finditer(chu))
    return [n for n in ngay if n]


def _doc_ngay(chu: str) -> date | None:
    """Ngày ở ngay đầu `chu`. Chỉ có tháng hay năm thì lấy ngày đầu; "cuối năm" thì ngày cuối."""
    for khuon, dang in _DANG_NGAY:
        if k := re.match(rf"{khuon}(?!\d)", chu):
            try:
                return datetime.strptime(k[0], dang).date()
            except ValueError:  # ngày không có thật, hay chữ đứng trước không phải tên tháng
                return None
    if not (k := _THANG_NAM.match(chu)) or not 1 <= int(k[2] or 1) <= 12:
        return None
    nam, thang = int(k[3] or k[4]), int(k[2] or 1)
    if not k[1]:
        return date(nam, thang, 1)
    thang = thang if k[2] else 12
    return date(nam, thang, monthrange(nam, thang)[1])


def _cac_ngay(chu: str) -> list[date]:
    ngay = []
    for khuon, dang in _DANG_NGAY:
        for k in re.findall(rf"(?<!\d){khuon}(?!\d)", chu):
            try:
                ngay.append(datetime.strptime(k, dang).date())
            except ValueError:  # ngày không có thật, hay chữ đứng trước không phải tên tháng
                continue
    return ngay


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


def _neu_so_hieu(bc: BangChung, sk: SuKien) -> bool:
    """Đoạn trích nêu số hiệu như số của chính văn bản đó, không phải nhắc tới văn bản khác."""
    so_hieu = _so_hieu(sk)
    trong_ten = set(_LOAI_QUOC_HOI.findall(_chuan(sk.ten))) if "/qh" in so_hieu else set()
    return any(
        _la_chinh_no(sk, truoc, sau)
        and (not trong_ten or trong_ten.issuperset(_LOAI_QUOC_HOI.findall(truoc)[-1:]))
        for truoc, sau in _quanh_so_hieu(bc, so_hieu)
    )


def _la_chinh_no(sk: SuKien, truoc: str, sau: str) -> bool:
    if not _SO_HIEU_VIET.fullmatch(_so_hieu(sk)):
        return not _ANH_NOI_VE_VAN_BAN_KHAC.search(truoc)
    if _nham_ca_van_ban(_THOI_TRUOC, truoc, sau) or _nham_ca_van_ban(_LUI_TRUOC, truoc, sau):
        return False
    dau = _truoc_ten(truoc)
    if dau == truoc:  # trước số hiệu không có loại văn bản
        return _DAN_VAO.search(dau) is not None
    if _NHAN_DAU_TRANG.fullmatch(truoc[len(dau) :]) or dau.strip() == _chuan(sk.ban_hanh):
        return True
    dau = _DIEU_KHOAN.sub("", dau)
    if _DAN_VAO.search(dau):
        return True
    dan_vao = _DAN_VAO_CHUA_CHAC.search(dau) or _CO_HIEU_LUC_TU.match(sau)
    return bool(dan_vao) and not _NOI_VAN_BAN_KHAC.search(re.split(r"[.;?]", dau)[-1])


def _quanh_so_hieu(bc: BangChung, so_hieu: str) -> list[tuple[str, str]]:
    """(chữ đứng trước, chữ đứng sau) ở mỗi chỗ đoạn trích nêu số hiệu."""
    # Chặn hai đầu: 80/2026/NĐ-CP không phải là 180/2026/NĐ-CP.
    khuon = rf"(?<![\w/-]){re.escape(so_hieu)}(?![\w/-])"
    chu = _chuan_so_hieu(bc.doan_trich)
    cho = re.finditer(khuon, chu) if so_hieu else []
    return [(chu[: k.start()], chu[k.end() :]) for k in cho]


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
    """Các mốc từ hôm nay đến hết `so_ngay` ngày nữa."""
    cuoi = hom_nay + timedelta(days=so_ngay)
    moc = []
    for sk in ds:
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
    # Chương trình in lại các trường này; chữ xuống dòng có thể giả làm một dòng của chương trình.
    for truong in ("ten", "ban_hanh", "so_hieu", "kenh", "can_cu_thoi_ap_dung", "thay_the_boi"):
        if len((getattr(sk, truong) or "").strip().splitlines()) > 1:
            loi.append(f"{truong} phải nằm trên một dòng")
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
