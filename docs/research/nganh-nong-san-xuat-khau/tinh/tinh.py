"""Ba phép tính của bài nông sản. Chạy: python3 tinh/tinh.py"""
import json
from pathlib import Path

B = Path(__file__).resolve().parent.parent
so = []


def them(id, v, dv, cach, ky, kc=None):
    so.append(dict(id=id, gia_tri=v, don_vi=dv, cach=cach, ky=ky, n=1, khong_chac=kc, dung_ket_noi=False))


def kh(a, b):
    return dict(thap=a, cao=b, kieu="khoảng từ giá thấp nhất và cao nhất trong nguồn")


them("kq_gia_cf", round(7.54e9 / 1.7e6, -2), "USD/tấn", "7,54 tỷ USD chia 1,7 triệu tấn (ns03), làm tròn trăm; chia cho 1,67 triệu tấn thì ra khoảng 4.500", "11 tháng 2026", dict(thap=4400, cao=4500, kieu="hai số lượng khác nhau"))
them("kq_con_lai", 13000, "đồng/kg", "giá tươi trừ công hái (ns12, ns13): 14.000 − 2.000 tới 15.000 − 1.700; giá trị giữa làm tròn nghìn", "12/2026", kh(12000, 13300))
them("kq_nam_truoc", 23500, "đồng/kg", "giá tươi năm trước = nay + 10.000 (24.000–25.000), trừ công hái năm trước = 1.700/1,7 và 2.000/2 = 1.000", "vụ trước, suy ra", kh(23000, 24000))
(B / "ket-qua.json").write_text(json.dumps(dict(phuong_phap_sha256=None, so=so), ensure_ascii=False, indent=1))
