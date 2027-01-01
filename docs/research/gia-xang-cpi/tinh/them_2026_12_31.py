"""Thêm kết quả sau Nghị quyết 54/2026/NQ-CP. Chạy: python3 tinh/them_2026_12_31.py. Chỉ thêm mục mới, không đổi số cũ."""
import json
from pathlib import Path

B = Path(__file__).resolve().parent.parent
TRUOC = {"e5": 18144, "e10": 18904, "diesel": 21512}  # x77: giá trần từ 15h ngày 31/12/2026
SAU = {"e5": 19958, "e10": 20795, "diesel": 23664}  # x75, x76: giá trần từ 0h ngày 1/1/2027
d = json.loads((B / "ket-qua.json").read_text("utf-8"))
cu = {x["id"]: x.get("gia_tri") for x in d["so"]}
moi = []


def them(ma, v, dv, cach, ky, ghi=""):
    moi.append({"id": ma, "the": 2, "quan_he": "thue", "gia_tri": v, "don_vi": dv, "cach": cach, "ky": ky,
                "n": 1, "khong_chac": {"thap": None, "cao": None, "kieu": ""}, "ghi_chu": ghi})  # fmt: skip


for k in TRUOC:
    tang = SAU[k] - TRUOC[k]
    them(f"3B_2027-01-01_{k}", round(tang / (TRUOC[k] * 0.1), 5), "lần (giá đổi thật / theo luật)",
         f"({SAU[k]} − {TRUOC[k]}) / (10% × {TRUOC[k]}), kỳ chỉ đổi thuế, 0 giờ", "1/1/2027",
         "Quỹ bình ổn trích 0, chi 0 ở cả hai mức giá.")  # fmt: skip
for k in ("e10", "diesel"):
    them(f"3B_2027-01-01_{k}_so_du_doan", SAU[k] - TRUOC[k] - cu[f"3A_2027_{k}_phuong_an_1"], "đồng/lít",
         "mức tăng thật trừ 3A_2027_*_phuong_an_1", "1/1/2027",
         "Lệch vì giá trước thuế đổi từ 24/12 tới 31/12.")  # fmt: skip
ttdb = (TRUOC["e10"] - 1658) * 0.07 * 1.1
nk = {"e10": 1599.49792 * 102.345 / 99.972, "diesel": 1529.71895 * 118.348 / 122.928}
# Thuế tiêu thụ đặc biệt 7% trở lại cùng ngày và đánh cả trên phần thuế nhập khẩu.
nk["e10"] *= 1.07
thang4 = {"e10": 3960 + ttdb, "diesel": 2200.0}
for k in thang4:
    them(f"3A_2027_04_{k}", round(thang4[k], 1), "đồng/lít",
         "thuế môi trường về mức 2018" + (" + tiêu thụ đặc biệt 7%" if k == "e10" else "") + ", gồm VAT 10%",
         "1/4/2027 so với 1/1/2027, giá trước thuế như 31/12/2026", "Chưa kể thuế nhập khẩu.")  # fmt: skip
    them(f"3A_2027_04_{k}_nhap_khau_toi_da", round(thang4[k] + nk[k], 1), "đồng/lít",
         "như trên, cộng trọn thuế nhập khẩu trên giá thành phẩm ở thông báo 31/12" + (", có thuế tiêu thụ đặc biệt 7% trên phần đó" if k == "e10" else ""),
         "1/4/2027 so với 1/1/2027, giá trước thuế như 31/12/2026", "Chưa kể cước và phụ phí.")  # fmt: skip
d["so"] = [x for x in d["so"] if x["id"] not in {m["id"] for m in moi}] + moi
d["so_muc"] = len(d["so"])
(B / "ket-qua.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), "utf-8")
for x in moi:
    print(x["id"], x["gia_tri"])
