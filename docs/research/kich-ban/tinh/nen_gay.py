"""Trong quá khứ, sau sáu tháng thì bao nhiêu lần thất nghiệp Mỹ tăng từ 0,8 điểm, VN-Index giảm từ 25%.

Chạy sau nen_dau.py: python nen_gay.py <LNS14000000.json của DBnomics> <vnindex-thang-ifs.csv> <ket-qua.json>
Số gốc: https://api.db.nomics.world/v22/series/BLS/ln/LNS14000000?observations=1 ; IMF IFS M.VN.FPE_EOP_IX.
0,8 điểm là từ 4,0% (11/2026) lên 4,8%; 1.180 là 75% của 1.571,11 điểm (24/12/2026).
"""

import csv
import json
import sys

tep_my, tep_vn, ra = sys.argv[1:]
d = json.load(open(tep_my, encoding="utf-8"))["series"]["docs"][0]
my = [(k, float(v)) for k, v in zip(d["period"], d["value"], strict=True) if v not in ("NA", None)]
vn = [
    (r["thang"], float(r["chi_so_2010_100"]))
    for r in csv.DictReader(open(tep_vn, encoding="utf-8"))
]
so = [x for x in json.load(open(ra, encoding="utf-8"))["so"] if not x["id"].startswith("gay_")]
for ma, chuoi, tu, dat, cach in (
    (
        "gay_my_tu_1948",
        my,
        "1948",
        lambda a, b: b - a >= 0.8 - 1e-9,
        "thất nghiệp Mỹ tăng từ 0,8 điểm",
    ),
    (
        "gay_my_tu_1985",
        my,
        "1985",
        lambda a, b: b - a >= 0.8 - 1e-9,
        "thất nghiệp Mỹ tăng từ 0,8 điểm",
    ),
    ("gay_vn_tu_2000", vn, "2000", lambda a, b: b / a <= 1180 / 1571.11, "VN-Index giảm từ 25%"),
    ("gay_vn_tu_2010", vn, "2010", lambda a, b: b / a <= 1180 / 1571.11, "VN-Index giảm từ 25%"),
):
    cap = [(k, a, chuoi[i + 6][1]) for i, (k, a) in enumerate(chuoi[:-6]) if k >= tu]
    ty_le = round(100 * sum(dat(a, b) for _, a, b in cap) / len(cap), 1)
    so.append(
        {"id": ma, "gia_tri": ty_le, "don_vi": "% số tháng", "cach": f"{cach} sau sáu tháng",
         "n": len(cap), "ky": f"{cap[0][0]}–{chuoi[-1][0]}",
         "ghi_chu": "các cửa sổ chồng lên nhau nên số lần độc lập ít hơn n nhiều"}
    )  # fmt: skip
    print(ma, ty_le, len(cap))
with open(ra, "w", encoding="utf-8") as f:
    json.dump({"so": so}, f, ensure_ascii=False, indent=1)
