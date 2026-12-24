"""Khuôn thật của những gì các công cụ trả về, với số giả, và cách khai để lấy số."""

HOM_NAY = "2026-12-24"
CHI_BAO = {
    "indicator": "vn-cpi-yoy",
    "name": "CPI",
    "unit": "percent",
    "series": [{"period": "2026-10", "value": 1.11}, {"period": "2026-11", "value": 1.23}],
}
HANG_HOA = {
    "symbol": "BZ", "name": "Dầu", "currency": "USD", "price": 77.5, "open": 76.1,
    "reference": 75.9, "change": 1.6, "volume": 123, "updated_at": f"{HOM_NAY}T08:35:33+07:00",
}  # fmt: skip
NGOAI_TE = {
    "symbol": "USDVND", "bid": 11111, "ask": 11222, "open": {},
    "reference": {"bid": 11100, "ask": 11200}, "change": {"bid": 11, "ask": 22},
    "updated_at": f"{HOM_NAY}T08:35:33+07:00",
}  # fmt: skip
LAI_SUAT_SSI = {
    "status": "ok",
    "data": {
        "rates": [
            {
                "bank_name": ngan_hang,
                "update_date": ngay,
                "interests": [
                    {"interest_term": "NoFixTerm", "value": 0.1},
                    {"interest_term": "6", "value": sau_thang},
                    {"interest_term": "12", "value": mot_nam},
                ],
            }
            for ngan_hang, ngay, sau_thang, mot_nam in [
                ("Ngân hàng A", "12/24/2026 00:00:00", 8.8, 9.9),
                ("Ngân hàng B", "12/24/2026 00:00:00", 6.6, 7.7),
                ("Ngân hàng A", "12/17/2026 00:00:00", 8.5, 9.5),
            ]
        ]
    },
    "error": None,
    "meta": {"asOfUtc": "2026-12-24T01:02:03.1234567+00:00", "nextCursor": None},
}
NGOAI_TE_SSI = {
    "data": {
        "rates": [
            {"currency_code": "VND", "currency_name": ten, "buy": mua, "sell": ban,
             "trading_date": ngay}
            for ten, mua, ban, ngay in [
                ("VCB_VND-USD", 11000.0, 11111.0, "24/12/2026"),
                ("VCB_VND-EUR", 22000.0, 22222.0, "24/12/2026"),
                ("VCB_VND-USD", 10900.0, 10999.0, "23/12/2026"),
            ]
        ]
    }
}  # fmt: skip
CACH_CHI_BAO = {"truong_ky": "period", "truong": "value", "loc": {"indicator": "vn-cpi-yoy"}}
CACH_HANG_HOA = {"truong_ky": "updated_at", "truong": "price", "loc": {"symbol": "BZ"}}
CACH_NGOAI_TE = {"truong_ky": "updated_at", "truong": "ask", "loc": {"symbol": "USDVND"}}
CACH_LAI_SUAT = {
    "truong_ky": "update_date",
    "truong": "interests.value",
    "loc": {"bank_name": "Ngân hàng A", "interest_term": "12"},
    "dang_ngay": "%m/%d/%Y",
}
CACH_NGOAI_TE_SSI = {
    "truong_ky": "trading_date",
    "truong": "sell",
    "loc": {"currency_name": "VCB_VND-USD"},
    "dang_ngay": "%d/%m/%Y",
}
