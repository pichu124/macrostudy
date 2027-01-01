"""Kiểm thử phần đọc trang chính sách. Trang giả, cùng khuôn với trang thật."""

import time
from datetime import date
from pathlib import Path

import pytest

from macrostudy.cauhinh import doc_cau_hinh
from macrostudy.phien import LanChay
from macrostudy.quet import can_lui_toi, de_doc, ly_do_chua_du

URL = "https://vidu.gov.vn/he-thong-van-ban?classid=1&mode=1&orggroupid=2"
TRANG = """


<!DOCTYPE html>
<html lang="vi">
<head><title>
	Hệ thống văn bản
</title><style>.a { color: red }</style>
<script>var a = "<div>chữ trong mã</div>";</script></head>
<body><form method="post"><input type="hidden" name="__VIEWSTATE" value="/wEPDwUKLTI5" />
<ul><li><a href="#">Lên đầu</a></li><li><a href='tim-kiem?loai=1'>Tìm   kiếm</a></li></ul>
<table>
	<tr><th>Số ký hiệu</th><th>Ngày ban hành</th></tr><tr>
		<td>
                    <a href='/?pageid=1&docid=11&orggroupid=2'>
                        <span class="code">1/2026/NĐ-CP</span>
                        <span class="issue-v2">23/12/2026</span>
                    </a>
                </td><td><div>Về việc<br/>thử &amp; kiểm</div>
                    <div><a href="https://tep.vidu.gov.vn/1.pdf" target="_blank">Đính kèm</a></div>
                </td>
	</tr>
</table>
<a href="javascript:__doPostBack(&#39;x&#39;,&#39;Page$2&#39;)">2</a>
<!-- ghi chú -->
<script src="/a.js"></script><p>Hết&nbsp;trang <a href="https://vidu.gov.vn/anh"><img src="a.png"></a>
</body></html>
"""


def test_trang_html_thanh_chu_moi_khoi_mot_dong():
    assert de_doc(TRANG, URL).split("\n") == [
        "Hệ thống văn bản",
        "Lên đầu",
        "Tìm kiếm [https://vidu.gov.vn/tim-kiem?loai=1]",
        "Số ký hiệu",
        "Ngày ban hành",
        "1/2026/NĐ-CP 23/12/2026 [https://vidu.gov.vn/?pageid=1&docid=11&orggroupid=2]",
        "Về việc",
        "thử & kiểm",
        "Đính kèm [https://tep.vidu.gov.vn/1.pdf]",
        "2",
        "Hết trang [https://vidu.gov.vn/anh]",
        "",
    ]


@pytest.mark.parametrize(
    "than, chu",
    [
        ("Điều <b>1</b>2 <i>a</i>", "Điều 12 a\n"),
        ("trước <a href='/x'>một\nhai</a>, sau", "trước một hai [https://vidu.gov.vn/x] , sau\n"),
        ("<a href='/x'><div>một</div><div>hai</div></a>", "một hai [https://vidu.gov.vn/x]\n"),
        # Thẻ không đóng: liên kết sau, hay hết trang, thì tính là đã đóng.
        ("<a href='/x'>một <a href='/y'>hai",
         "một [https://vidu.gov.vn/x] hai [https://vidu.gov.vn/y]\n"),
        ("<a name='x'>một</a><a href=''>hai</a><a href>ba</a>", "mộthaiba\n"),
        ("<a href='http://[hong'>một</a> <a href='mailto:a@vidu.gov.vn'>hai</a>", "một hai\n"),
        ("<p>một\nhai</p>\n<p>ba&bốn", "một hai\nba&bốn\n"),
        ("<script>a", ""),
    ],
)  # fmt: skip
def test_doi_tung_kieu_the(than, chu):
    assert de_doc(f"<html>{than}", URL) == chu


@pytest.mark.parametrize(
    "noi_dung",
    [
        '{"results": [{"title": "<html> và <b>đậm</b>"}]}',
        '\ufeff<?xml version="1.0"?>\n<rss>\n  <item><title>a</title></item>\n</rss>',
    ],
    ids=["json", "rss"],
)
def test_json_va_rss_giu_nguyen(noi_dung):
    assert de_doc(noi_dung, URL) == noi_dung


VB = """<html><a href='/?docid=1'><span class="code">1/2026</span>
    <span class="issue-v2">
        {}</span></a></html>"""


@pytest.mark.parametrize(
    "ten, trang_gia, cac_ngay",
    [
        ("federal_register", '{{"results": [{{"document_number": "1", "publication_date":"{}"}}]}}',
         ("2026-12-13", "2026-12-14")),
        ("fed_fomc", "<rss><item><pubDate><![CDATA[Sun, {} 19:00:00 GMT]]></pubDate></item></rss>",
         ("13 Dec 2026", "14 Dec 2026")),
        ("fed_fomc", "<rss><item><pubDate>Wed, {} 19:00:00 GMT</pubDate></item></rss>",
         ("9 Dec 2026", "14 Dec 2026")),
        *((ten, VB, ("13/12/2026", "14/12/2026"))
          for ten in ("vb_quoc_hoi", "vb_chinh_phu", "vb_thu_tuong", "vb_thong_tu")),
    ],
)  # fmt: skip
def test_mau_ngay_trong_app_yaml_doc_dung_khuon_trang(ten, trang_gia, cac_ngay):
    trang = doc_cau_hinh(Path(__file__).parents[1] / "cauhinh/app.yaml").trang_quet[ten]
    du, chua_du = map(trang_gia.format, cac_ngay)
    assert trang["dau_hieu"] in du
    can_toi, hom_nay = date(2026, 12, 13), date(2026, 12, 27)
    assert ly_do_chua_du(du, trang, can_toi, hom_nay) == ""
    assert "chỉ lùi tới ngày 2026-12-14" in ly_do_chua_du(chua_du, trang, can_toi, hom_nay)
    nam_sau = date(2027, 12, 12)  # vẫn trả đúng trang cũ
    assert "mới nhất là ngày 2026-12-" in ly_do_chua_du(du, trang, can_toi, nam_sau)


@pytest.mark.parametrize(
    "than, chu",
    [("<rss><item>một</item></rss>", None), ("<html><p>một</p></html>", "một\n")],
    ids=["rss", "html"],
)
def test_nhieu_chu_thich_o_dau_trang_khong_lam_treo_buoc_tai(than, chu):
    noi_dung = "<?xml version='1.0'?>\n" + "<!-- máy chủ -->\n" * 200 + than
    bat_dau = time.monotonic()
    assert de_doc(noi_dung, URL) == (chu or noi_dung)
    assert time.monotonic() - bat_dau < 1


def test_lui_toi_lan_da_mo_khong_phu_thuoc_cau_chu_trong_nhat_ky():
    def lan(ngay, trang_da_mo):
        ly_do = {"quet:vb": "lời báo viết kiểu nào cũng vậy"}
        return LanChay(ngay, ["quet:vb"], [], ly_do, [], True, None, [], trang_da_mo=trang_da_mo)

    cac_lan = [lan("2026-12-06", []), lan("2026-12-13", ["quet:vb"]), lan("2026-12-20", [])]
    assert can_lui_toi("quet:vb", cac_lan, date(2026, 12, 27)) == date(2026, 12, 6)


def test_dia_chi_khong_con_chu_ma_dong_lenh_hieu_rieng():
    html = """<html><body><a href="/a b'c`d$(e)?x=1&amp;y=2">x</a></body></html>"""
    assert "[https://vidu.gov.vn/a%20b%27c%60d%24(e)?x=1&y=2]" in de_doc(html, "https://vidu.gov.vn/")
