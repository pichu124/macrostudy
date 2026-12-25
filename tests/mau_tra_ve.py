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
             "transfer": chuyen_khoan, "trading_date": ngay}
            for ten, mua, chuyen_khoan, ban, ngay in [
                ("VCB_VND-USD", 11000.0, 11055.0, 11111.0, "24/12/2026"),
                ("VCB_VND-EUR", 22000.0, 22055.0, 22222.0, "24/12/2026"),
                ("VCB_VND-USD", 10900.0, 10955.0, 10999.0, "23/12/2026"),
            ]
        ]
    }
}  # fmt: skip
# Lãi suất ghi dạng phân số: 0.099 là 9,9%.
LAI_SUAT_FINHAY = {
    "no_bank": 20,
    "effective_date": "24/12/2026",
    "bank_interest_rates": [
        {
            "bank_name": ngan_hang,
            "rates": [
                {"effective_date": "24/12/2026", "percent": phan_tram, "value": so,
                 "duration_name": ky_han, "bank_icon_url": "https://vidu.vn/a.png"}
                for phan_tram, so, ky_han in cac_so
            ],
        }
        for ngan_hang, cac_so in [
            ("Ngân hàng A", [("8,8%", 0.088, "6 Tháng"), ("9,9%", 0.099, "12 Tháng")]),
            ("Ngân hàng B", [("7,7%", 0.077, "12 Tháng")]),
        ]
    ],
    "updated_at": "2026-12-24T09:25:51.216Z",
}  # fmt: skip
LICH_SU_GIA = {
    "symbol": "BZ",
    "resolution": "1D",
    "series": [
        {"t": 1797440400, "o": 75.1, "h": 76.9, "l": 74.5, "c": 76.2, "v": 45, "date": "2026-12-17"},
        {"t": 1797526800, "o": 76.1, "h": 78.0, "l": 75.5, "c": 77.5, "v": 123, "date": "2026-12-18"},
    ],
}  # fmt: skip
# Có tháng công cụ chỉ trả giá đóng cửa. Vàng và tỷ giá không có khối lượng `v`.
LICH_SU_CHI_GIA_DONG_CUA = {
    "symbol": "BZ",
    "resolution": "1D",
    "series": [
        {"t": 1797440400, "c": 76.2, "date": "2026-12-17"},
        {"t": 1797526800, "o": 76.1, "h": 78.0, "l": 75.5, "c": 77.5, "date": "2026-12-18"},
    ],
}  # fmt: skip
# Chỉ số có thêm điểm tham chiếu và mức thay đổi của phiên.
LICH_SU_CHI_SO = {
    "symbol": "VNINDEX",
    "resolution": "1D",
    "series": [
        {"t": 1797440400, "o": 1111.1, "h": 1211.1, "l": 1101.1, "c": 1200, "v": 45,
         "reference": 1111, "change": 89, "change_percent": 8.01, "date": "2026-12-17"},
        {"t": 1797526800, "o": 1201.1, "h": 1233.3, "l": 1199.9, "c": 1222.22, "v": 123,
         "reference": 1200, "change": 22.22, "change_percent": 1.85, "date": "2026-12-18"},
    ],
}  # fmt: skip
# Trái phiếu chính phủ có `yield` (lợi suất, %) thay cho giá.
LICH_SU_LOI_SUAT = {
    "symbol": "VN10Y",
    "resolution": "1D",
    "series": [
        {"t": 1797440400, "yield": 7.65, "date": "2026-12-17"},
        {"t": 1797526800, "yield": 7.77, "date": "2026-12-18"},
    ],
}
# Mọi con số đều viết dạng chữ.
CHI_SO_SSI = {
    "status": "ok",
    "data": {
        "indices": [
            {"symbol": ma, "open": "1111.1", "close": dong_cua, "volume": "123",
             "trading_date": ngay, "ref_price": "0"}
            for ma, dong_cua, ngay in [
                ("VNINDEX", "1222.22", "24/12/2026"),
                ("VN30", "1333.3", "24/12/2026"),
                ("VNINDEX", "1200", "23/12/2026"),
            ]
        ]
    },
    "error": None,
    "meta": {"asOfUtc": "2026-12-24T01:02:03.1234567+00:00", "nextCursor": None},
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
CACH_LAI_SUAT_FINHAY = {
    "truong_ky": "effective_date",
    "truong": "value",
    "loc": {"bank_name": "Ngân hàng A", "duration_name": "12 Tháng"},
    "dang_ngay": "%d/%m/%Y",
    "he_so": 100,
}
CACH_LICH_SU_GIA = {"truong_ky": "date", "truong": "c", "loc": {"symbol": "BZ"}}
CACH_CHI_SO_SSI = {
    "truong_ky": "trading_date",
    "truong": "close",
    "loc": {"symbol": "VNINDEX"},
    "dang_ngay": "%d/%m/%Y",
}
