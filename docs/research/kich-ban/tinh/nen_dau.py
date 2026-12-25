"""Trong quá khứ, bình quân Brent của tháng thứ 4 tới thứ 6 sau một ngày cao hay thấp hơn ngày đó bao nhiêu.

Chạy: python nen_dau.py <tệp Brent theo ngày, hai cột ngày và giá> <ket-qua.json>
Số gốc: EIA, loạt RBRTE, qua https://github.com/datasets/oil-prices (data/brent-daily.csv).
"""

import csv
import json
import math
import statistics
import sys
from datetime import date, timedelta

MOC, THAP, CAO = 87.99, 75, 100  # giá 24/12/2026 và hai ngưỡng của kịch bản
TU, DEN = 97, 188  # 24/12 cộng 97 ngày là 31/3, cộng 188 ngày là 30/6

tep, ra = sys.argv[1:]
gia = {}
for hang in list(csv.reader(open(tep, encoding="utf-8")))[1:]:
    gia[date.fromisoformat(hang[0])] = float(hang[1])
ngay = sorted(gia)
lien_tuc, n, i = {}, ngay[0], 0
while n <= ngay[-1]:
    while i + 1 < len(ngay) and ngay[i + 1] <= n:
        i += 1
    lien_tuc[n] = gia[ngay[i]]
    n += timedelta(days=1)

cap = []
for i in range(60, len(ngay), 5):
    t = ngay[i]
    if t + timedelta(days=DEN) > ngay[-1]:
        break
    cua_so = [lien_tuc[t + timedelta(days=k)] for k in range(TU, DEN + 1)]
    buoc = [math.log(gia[ngay[j]] / gia[ngay[j - 1]]) for j in range(i - 59, i + 1)]
    cap.append((t, statistics.mean(cua_so) / gia[t], statistics.stdev(buoc) * math.sqrt(252)))

so = []
for ma, ten, loc in (
    ("tat_ca", "từ 1987", lambda x: True),
    ("tu_2010", "từ 2010", lambda x: x[0] >= date(2010, 1, 1)),
    ("dang_bien_dong", "chỉ lúc giá dao động mạnh (trên 40% một năm)", lambda x: x[2] > 0.4),
):
    chon = [x[1] for x in cap if loc(x)]
    for duoi, dem in (
        ("tren_100", sum(q > CAO / MOC for q in chon)),
        ("khong_qua_100", sum(q <= CAO / MOC for q in chon)),
        ("duoi_75", sum(q < THAP / MOC for q in chon)),
    ):
        so.append(
            {"id": f"{ma}_{duoi}", "gia_tri": round(100 * dem / len(chon), 1), "don_vi": "% số lần",
             "cach": f"tỷ số bình quân ngày thứ {TU}–{DEN} trên giá hôm đó, so với ngưỡng/{MOC}; {ten}",
             "n": len(chon), "ky": f"{min(x[0] for x in cap if loc(x))}–{ngay[-1]}",
             "ghi_chu": "giá giao ngay của EIA; các cửa sổ chồng lên nhau nên số lần độc lập ít hơn n nhiều"}
        )  # fmt: skip
with open(ra, "w", encoding="utf-8") as f:
    json.dump({"so": so}, f, ensure_ascii=False, indent=1)
for x in so:
    print(x["id"], x["gia_tri"], x["n"])
