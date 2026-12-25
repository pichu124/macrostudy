# Ghi thêm, sau khi đã thấy kết quả lần đầu (25/12/2026)

Tệp `phuong-phap.md` không sửa. Những phép dưới đây được nghĩ ra SAU khi thấy kết quả, nên chỉ để giải thích, không dùng để nâng bậc.

1. **Lạm phát trượt phép dịch vòng** ở giai đoạn gộp, cả cách A lẫn C. Theo câu đã ghi trước, đo riêng lạm phát như vậy là chưa tách được. Thử tìm lý do:
   - `4P_C_tre4_*`: cách C, nhưng thay đổi lạm phát và thất nghiệp lấy trễ 4 quý (Fed phản ứng chậm).
   - `4P_dich_vong_ngan_han_*`: dịch vòng cho hệ số ngay trong quý của cách A, tránh phép chia cho (1 − ρ) làm số nhảy lung tung.
   - `4P_lan_tang_dau_*`: lạm phát lõi và thất nghiệp ở quý bắt đầu mỗi đợt tăng lãi suất.
2. **USD từ giữa tháng 9/2026:** `5P_*` tính phần đổi của USD mà chênh lệch lãi suất giải thích được, dùng hệ số của M và của E4.
3. Phép so với ngày thường (`5_ngay_thuong`) không sạch như tưởng: tin kinh tế ngày thường ra 8 giờ 30 sáng, trước giờ đo USD giữa trưa, nên khung giờ lệch. Không dùng để nói ngày thường không có quan hệ.
4. Thêm về sau, cũng chỉ để giải thích: `4P_A_sau_4_quy_*` (lãi suất đổi bao nhiêu sau một năm, theo cách A), `4P_ls_that_*` và `4P_that_nghiep_*` (mức thật từng quý), `5P_usd_15_9_toi_10_12_2026`, `5P_usd_thap_nhat_2026`, `5P_lech_2025`, `5P_ngay_9_12_2026_*`, `5P_*_moi_nhat`. `5P_R2_*` chỉ chép lại R² đã có của E và M.
5. `4B_that_nghiep_sau` ra dương (0,83, khoảng 95% chứa 0). Không đổi cách tính vì chuyện này; ghi trong `cham-diem.md`.

## Sau lượt soát độc lập (25/12/2026)

6. **Đổi cách ghi khoảng mức độ.** `phuong-phap.md` định ghi khoảng giữa các cách tính. Khoảng đó không phải sai số. Nay ghi sai số 95% của cách chính: A bản gộp cho thất nghiệp, E cho USD (`4P_A_that_nghiep_gop_95_*`, `5P_E_95_*`, chép từ khoảng đã tính). Khoảng cũ: thất nghiệp −2,0 tới −0,7; USD 1,1 tới 4,4.
7. **Lạm phát:** theo đúng điều đã ghi trước, phép đo bị coi là sai; bỏ mức độ (khoảng cũ 0,1 tới 2,8) và bỏ khỏi thẻ các số `4P_A_sau_4_quy_*`, `4P_lan_tang_dau_*`.
8. **`5P_khung_khop_*`, thêm sau, do người soát nghĩ ra sau khi thấy kết quả; tôi tự tính lại.** USD từ trưa hôm trước tới trưa hôm sau, lãi suất từ cuối hôm trước tới cuối hôm đó, để tin buổi sáng cũng nằm trong khung. Ngày thường ra 0,69 (theo lợi suất Mỹ) và 1,07 (theo chênh lệch với euro); ngày họp ra 4,75 và 4,41. Khung của hai ngày liền nhau chồng lên nhau nên dùng sai số Newey–West 2 trễ. Kết luận: mục 3 ở trên đúng là khung giờ có lệch, nhưng điều đó không giải thích được vì sao ngày thường yếu.
9. Câu "Lãi suất giải thích được −2,8% và +1,0%" (`5P_2025_5M`, `5P_tu_9_2026_5M`) là phép thêm sau; thẻ 5 nay nói rõ.
