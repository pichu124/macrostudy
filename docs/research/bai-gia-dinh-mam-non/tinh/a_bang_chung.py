import json, shutil, yaml
from pathlib import Path
S=Path('/tmp/claude-0/s/526894030384/scratchpad'); D=S/'kho/bai-gia-dinh-mam-non'; V=D/'van-ban'
T=D/'tai'; M=S/'that/macrostudy/tam'; H=S/'kho/hogiadinh/van-ban'; BC=S/'gop/kho/bangchung'
out=[]
def them(id,kd,q,url,gd,cl,ng,kc,src):
    shutil.copy(src,V/Path(src).name)
    out.append(dict(id=id,khang_dinh=kd,trich_nguyen_van=q,dia_chi=url,ngay_lay='2026-12-25',nuoc='Việt Nam',giai_doan=gd,cach_lam=cl,nguon_goc=ng,trang_thai='da_mo_nguon',khong_chung_minh=kc,tep_van_ban='van-ban/'+Path(src).name))
L48='https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/01/luat48.pdf'
them('gd01','Dạy học không chịu thuế giá trị gia tăng, nên học phí không bị cộng thuế này.','13. Hoạt động dạy học, dạy nghề theo quy định của pháp luật về giáo dục, giáo dục nghề nghiệp',L48,'có hiệu lực','Văn bản luật','Luật 48/2024/QH15','Không nói tiền ăn, đồng phục hay dịch vụ khác của trường.',T/'l48.txt')
them('gd02','Thuế trên thứ mình mua chỉ được trừ lại nếu dùng cho hàng, dịch vụ chịu thuế.','chỉ được khấu trừ số thuế giá trị gia tăng đầu vào của hàng hóa, dịch vụ sử dụng cho sản xuất, kinh doanh hàng hóa, dịch vụ chịu thuế giá trị gia tăng',L48,'có hiệu lực','Văn bản luật','Luật 48/2024/QH15','Không cho biết một trường tốn thêm bao nhiêu.',T/'l48.txt')
them('gd03','Nông sản, thịt cá chưa chế biến chịu mức 5% (hoặc không chịu thuế khi người nuôi trồng tự bán).','d) Sản phẩm cây trồng, rừng trồng (trừ gỗ, măng), chăn nuôi, thủy sản nuôi trồng, đánh bắt chưa chế biến thành các sản phẩm khác hoặc chỉ qua sơ chế thông thường',L48,'có hiệu lực','Văn bản luật','Luật 48/2024/QH15','Giá rau thịt vẫn đổi vì lý do khác.',T/'l48.txt')
them('gd04','Học phí mầm non được trừ vào thu nhập chịu thuế, tối đa 24 triệu đồng/năm.','nước tổng không quá 24 triệu đồng/năm, cụ thể: Khoản tiền học phí giáo dục mầm non, giáo dục phổ thông, giáo dục nghề nghiệp và giáo dục đại học','https://congbaocdn.chinhphu.vn/180507251028987904/2026/7/16/469959-1784171413_v1_1784174315_signed.pdf','có hiệu lực 1/7/2026, áp dụng từ kỳ tính thuế 2026','Văn bản luật, Công báo','Nghị định 253/2026/NĐ-CP','Chỉ lợi cho người đang phải nộp thuế.',T/'cb402.txt')
TN286='https://thanhnien.vn/chinh-thuc-thu-nhap-tren-286-trieu-thang-moi-phai-nop-thue-thu-nhap-ca-nhan-18526070309005151.htm'
TN31='https://thanhnien.vn/sap-quyet-toan-thue-thu-nhap-ca-nhan-dung-de-mat-quyen-giam-tru-vi-lo-han-3112-185261218113016462.htm'
them('gd05','Từ năm 2026 mỗi người được trừ 15,5 triệu đồng/tháng cho mình và 6,2 triệu cho mỗi người phụ thuộc.','mức giảm trừ đối với người nộp thuế được nâng lên 15,5 triệu đồng/tháng (186 triệu đồng/năm); mức giảm trừ đối với mỗi người phụ thuộc được nâng lên 6,2 triệu đồng/tháng',TN286,'từ kỳ tính thuế 2026','Báo dẫn luật','Báo Thanh Niên','Báo dẫn, chưa mở nghị quyết gốc.',T/'tn286.txt')
them('gd06','Thuế suất bắt đầu từ 5%. Người có 1 người phụ thuộc và trừ đủ mọi khoản thì trên 28,63 triệu đồng/tháng mới phải nộp.','người nộp thuế có thu nhập trên 28,63 triệu đồng/tháng mới phải nộp thuế với mức thuế suất bắt đầu từ 5%',TN286,'từ kỳ tính thuế 2026','Báo dẫn lời cơ quan thuế','Bộ Tài chính','Tính với khoản giảm trừ y tế, giáo dục ở mức tối đa.',T/'tn286.txt')
CB='https://congbaocdn.chinhphu.vn/180507251028987904/2026/7/16/469959-1784171413_v1_1784174315_signed.pdf'
them('gd07','Muốn trừ tiền học phải tự quyết toán thuế.','mà người nộp thuế có yêu cầu thực hiện giảm trừ vào thu nhập trước khi tính thuế thì người nộp thuế phải tự quyết toán thuế',CB,'có hiệu lực, từ kỳ tính thuế 2026','Văn bản luật, Công báo','Nghị định 253/2026/NĐ-CP','Không nói các bước nộp hồ sơ.',T/'cb402.txt')
them('gd08','Hạn đăng ký người phụ thuộc là trước 31/12 của năm tính thuế.','Thời hạn đăng ký người phụ thuộc cùng với hồ sơ chứng minh người phụ thuộc trước ngày 31 tháng 12 của năm tính thuế',CB,'có hiệu lực, từ kỳ tính thuế 2026','Văn bản luật, Công báo','Nghị định 253/2026/NĐ-CP','Không nói rõ lỡ hạn thì sửa thế nào.',T/'cb402.txt')
TNC='https://thanhnien.vn/tphcm-18-phuong-co-ty-le-truong-mam-non-dat-chuan-quoc-gia-thap-nhat-185260805120558019.htm'
them('gd09','TP.HCM có 285 nhóm trẻ tối đa 7 trẻ (đầu 8/2026).','285 nhóm trẻ độc lập có quy mô tối đa 7 trẻ',TNC,'nêu 8/2026','Báo dẫn Sở GD-ĐT','Sở GD-ĐT TP.HCM','Chỉ TP.HCM; không có số trẻ.',T/'tnchuan.txt')
them('gd10','Người muốn tiếp tục thì làm thủ tục lập cơ sở mầm non độc lập.','hướng dẫn tổ chức, cá nhân có nhu cầu tiếp tục hoạt động thực hiện thủ tục thành lập cơ sở giáo dục mầm non độc lập',TNC,'nêu 8/2026','Báo dẫn Sở GD-ĐT','Sở GD-ĐT TP.HCM','Không nói bao nhiêu nhóm chuyển được.',T/'tnchuan.txt')
them('gd11','Tiền hỗ trợ giáo viên trường tư nằm ngoài lương, không thay cho lương trường trả.','Mức hỗ trợ này nằm ngoài mức lương thỏa thuận','https://luatvietnam.vn/giao-duc/nghi-dinh-443-2026-nd-cp-sua-doi-nghi-dinh-105-2020-nd-cp-giao-duc-mam-non-461291-d1.html','đã ban hành, hiệu lực 1/2/2027','Văn bản luật','Nghị định 443/2026/NĐ-CP','Mức cụ thể do tỉnh quyết.',H/'nd443.txt')
them('gd12','Lương tối thiểu tháng vùng I đang là 5.310.000 đồng, lên 5.700.000; ba vùng kia 4.730.000, 4.140.000, 3.700.000 lên 5.080.000, 4.450.000, 4.040.000.','Vùng I 5.310.000 5.700.000 390.000 Vùng II 4.730.000 5.080.000 350.000 Vùng III 4.140.000 4.450.000 310.000 Vùng IV 3.700.000 4.040.000 340.000','https://xaydungchinhsach.chinhphu.vn/nghi-dinh-so-399-2026-nd-cp-quy-dinh-muc-luong-toi-thieu-tu-01-01-2027-11926110315241276.htm','đã ban hành, hiệu lực 1/1/2027','Trang Chính phủ','Nghị định 399/2026/NĐ-CP','Là mức sàn, không phải lương thật.',M/'bc/8564d9c074.txt')
# Chép lại từ bangchung/ của kho
def chep(id,cu,src,gd,kc):
    d=yaml.safe_load((BC/f'{cu}.yaml').read_text())
    them(id,d['khang_dinh'],d['doan_trich'],d['url'],gd,f'Văn bản luật; chép từ bangchung/{cu}',d['nguon_goc'],kc,src)
L33=M/'bc/9cd564e9f0.txt'
chep('gd21','vat8-pham-vi',H/'xd204.txt','có hiệu lực tới 31/12/2026','Còn các nhóm bị loại trừ.')
chep('gd22','luat-33-2026-suat-an',L33,'đã ban hành, hiệu lực 1/1/2027','Không nói bếp của chính trường.')
chep('gd23','luat-33-2026-truong-tu',L33,'đã ban hành, hiệu lực 1/1/2027','Chỉ trường không vì lợi nhuận; còn chờ quy định của Chính phủ.')
chep('gd25','luat-33-2026-hieu-luc',L33,'đã ban hành, hiệu lực 1/1/2027','Có vài khoản hiệu lực khác ngày.')
chep('gd26','vn-mam-non-nd443-muc-ho-tro',H/'xd443.txt','đã ban hành','Chỉ trẻ thuộc diện chính sách.')
chep('gd27','mam-non-443-tu-thang-1',H/'nd443.txt','đã ban hành','')
chep('gd28','mam-non-443-giao-vien',H/'nd443.txt','đã ban hành, hiệu lực 1/2/2027','Mức tối thiểu, tỉnh quyết.')
chep('gd29','mam-non-443-truong-tu',H/'nd443.txt','đã ban hành, hiệu lực 1/2/2027','')
chep('gd30','mam-non-443-nhieu-lao-dong',H/'nd443.txt','đã ban hành, hiệu lực 1/2/2027','Chưa biết xã nào.')
chep('gd31','mam-non-giao-vien-cu',H/'vbhn06.txt','quy định trước 1/2/2027','')
chep('gd32','mam-non-tt100-lop-mau-giao',M/'vb/tt100-cp.txt','có hiệu lực 30/11/2026','Định mức cho trường công.')
chep('gd33','bhxh-tai-nan-424-muc-03',M/'vb/nd424-lvn.txt','đã ban hành, hiệu lực 1/2/2027','')
chep('gd34','bhxh-tai-nan-424-muc-cu',M/'ht/tnld.txt','đã ban hành, hiệu lực 1/2/2027','')
# Thông tư 51: đoạn này có nguyên văn trong văn bản hợp nhất trên trang Chính phủ
them('gd35','Cơ sở độc lập tối đa 7 trẻ phải ngừng trong 6 tháng kể từ ngày Thông tư 51 có hiệu lực (15/8/2026).','Trong thời hạn tối đa 06 tháng kể từ ngày Thông tư này có hiệu lực, các cơ sở giáo dục mầm non độc lập có quy mô tối đa 07 trẻ chấm dứt hoạt động','https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/7/07-vbhn-bgddt.signed.pdf','có hiệu lực','Văn bản hợp nhất; cùng đoạn với bangchung/mam-non-tt51-nhom-7-tre','Thông tư 51/2026/TT-BGDĐT','Không nói trẻ sẽ đi đâu.',T/'vb07.txt')
json.dump(out,open(D/'bang-chung.json','w'),ensure_ascii=False,indent=1)
