"""Lập bang-chung.json; chép tệp chữ dùng lại vào van-ban/; dừng nếu câu trích không có trong tệp."""
import json,re,shutil,unicodedata
from pathlib import Path
B=Path(__file__).resolve().parent.parent; S=Path('kho-tam'); R=S/'gop/kho/docs/research'
nz=lambda t: re.sub(r'\s+',' ',unicodedata.normalize('NFC',t)).strip()
U='https://www.nso.gov.vn/wp-content/uploads/'; TN='https://thanhnien.vn/'
CPI={'2024_12':('nso_cpi_2025_01_pdf0',U+'2025/01/Tong-quan-CPI-thang-12-quy-IV-va-nam-2024.pdf'),'2025_08':('nso_cpi_2025_09_pdf0',U+'2025/09/Tong-quan-CPI-thang-8-va-8-thang-nam-2025.pdf'),
'2025_10':('nso_cpi_2025_11_pdf0',U+'2025/11/Tong-quan-CPI-thang-10-va-10-thang-nam-2025.pdf'),'2025_11':('nso_cpi_2025_12_pdf0',U+'2025/12/Loi-van-CPI-thang-11.2025.pdf'),
'2026_01':('nso_cpi_2026_02_pdf0',U+'2026/02/Tong-quan-CPI-thang-01-nam-2026.pdf'),'2026_02':('nso_cpi_2026_03_pdf0',U+'2026/03/Tong-quan-CPI-thang-02-nam-2026-1.pdf'),
'2026_03':('nso_cpi_2026_04_pdf0',U+'2026/04/Tong-quan-CPI-thang-3-va-quy-I-nam-2026.pdf'),'2026_09':('nso_cpi_2026_10_pdf0',U+'2026/10/Tong-quan-CPI-chi-so-gia-vang-do-la-My-thang-9-QIII-va-9-thang-nam-2026.pdf'),
'2026_11':('nso_cpi_2026_12_docx',U+'2026/12/Tong-quan-CPI-thang-11-va-11-thang-nam-2026.docx')}
A=[]; TK='Cục Thống kê'
def them(id,kd,tr,tep,url,gd,cl,ng,kc,nuoc='Việt Nam',tt='da_mo_nguon'):
    p=B/'van-ban'/(tep+'.txt')
    assert len(tr.split())<40,(id,len(tr.split()))
    if tt=='da_mo_nguon': assert nz(tr) in nz(p.read_text(errors='replace')),(id,tr)
    A.append(dict(id=id,khang_dinh=kd,trich_nguyen_van=tr,dia_chi=url,ngay_lay='2026-12-25',nuoc=nuoc,giai_doan=gd,cach_lam=cl,nguon_goc=ng,trang_thai=tt,khong_chung_minh=kc,tep_van_ban=f'van-ban/{tep}.txt'))
def cpi(id,k,kd,tr,kc='Lời giải thích của cơ quan, không phải phép đo nguyên nhân',cl='số công bố'):
    t,u=CPI[k]; shutil.copy(S/'the-mau/van-ban'/(t+'.txt'),B/'van-ban'/(t+'.txt')); them(id,kd,tr,t,u,k.replace('_','-'),cl,TK,kc)
def chu(id,n,gd,kd,tr,kc='Lời giải thích của cơ quan, không phải phép đo nguyên nhân'):
    f=S/f'the-mau/tai-ve/nso/chu/{n}.txt'; shutil.copy(f,B/f'van-ban/nso_{n}.txt'); them(id,kd,tr,f'nso_{n}',f.read_text().split('\n')[1],gd,'số công bố',TK,kc)
def lai(id,nhom,ma):
    r=[x for x in json.load(open(R/nhom/'bang-chung.json')) if x['id']==ma][0]; src=R/nhom/r['tep_van_ban']
    if not src.exists(): src=S/'the-mau'/r['tep_van_ban']
    if not src.exists(): src=[x for x in S.rglob(Path(r['tep_van_ban']).name) if 'kho/cp' not in str(x)][0]
    t=f"{nhom[:8]}_{Path(r['tep_van_ban']).stem}"; shutil.copy(src,B/f'van-ban/{t}.txt')
    them(id,r['khang_dinh'],r['trich_nguyen_van'],t,r['dia_chi'],r['giai_doan'],r['cach_lam']+f'; lấy từ {nhom}/{ma}',r['nguon_goc'],r['khong_chung_minh'],r['nuoc'],r['trang_thai'])
# ===== thẻ 19
cpi('p01','2026_11','Tháng 11/2026 nhóm ăn uống giảm 0,78%, kéo CPI xuống 0,28 điểm','Chỉ số giá nhóm hàng ăn và dịch vụ ăn uống tháng 11/2026 giảm 0,78% so với tháng trước, góp phần làm CPI chung giảm 0,28 điểm phần trăm','Số một tháng')
cpi('p02','2026_11','Thực phẩm giảm 1,19%, kéo CPI xuống 0,26 điểm','nhóm thực phẩm giảm 1,19%, góp phần giảm 0,26 điểm phần trăm','Số một tháng')
cpi('p03','2026_11','Bình quân 11 tháng 2026 nhóm ăn uống tăng 4,35%, góp 1,56 điểm','Chỉ số giá nhóm hàng ăn và dịch vụ ăn uống tăng 4,35%, tác động làm CPI chung tăng 1,56 điểm phần trăm','Không tách theo nguyên nhân')
cpi('p04','2026_11','Bình quân 11 tháng 2026 ăn uống ngoài tăng 7,06% do nhiên liệu và nhân công','chỉ số giá ăn uống ngoài gia đình tăng 7,06% do chi phí nguyên nhiên liệu và nhân công tăng')
cpi('p05','2026_11','Tháng 11/2026 thịt lợn giảm 3,39% do nguồn cung dồi dào','Giá thịt lợn giảm 3,39% do nguồn cung trên thị trường dồi dào')
cpi('p06','2026_11','Từ cuối 2025 tới 11/2026 ăn ngoài tăng 6,15%, lương thực giảm 0,78%, thực phẩm giảm 0,68%','giá ăn uống ngoài gia đình tăng 6,15%; ngược lại giá lương thực giảm 0,78%; thực phẩm giảm 0,68%','Số cộng dồn, không nói nguyên nhân')
cpi('p07','2026_11','Tháng 11/2026 gạo trong nước giảm 0,23% dù gạo thế giới tăng','giá gạo giảm 0,23% so với tháng trước trong bối cảnh thị trường xuất khẩu gạo Việt Nam chịu sức ép cạnh tranh')
cpi('p08','2024_12','Năm 2024 gạo tăng 15,93% theo giá xuất khẩu, lương thực góp 0,45 điểm','Nhóm lương thực tăng 12,19%, tác động làm CPI tăng 0,45 điểm phần trăm, trong đó giá gạo tăng 15,93% theo giá gạo xuất khẩu')
cpi('p09','2025_08','Bằng chứng ngược: 8/2025 dịch tả lợn làm giá thịt lợn giảm 2,42%','Giá thịt lợn giảm 2,42% do dịch tả lợn châu Phi diễn biến phức tạp tại một số địa phương khiến người tiêu dùng lo lắng về an toàn thực phẩm')
cpi('p10','2025_10','Tháng 10/2025 hai cơn bão liên tiếp làm thực phẩm tăng 0,69%','tăng 0,69% so với tháng trước chủ yếu do chịu ảnh hưởng của hai cơn bão liên tiếp số 11 và số 12')
cpi('p11','2025_11','Tháng 11/2025 thực phẩm ở nơi bị lũ tăng mạnh: Gia Lai 3,72%, Đà Nẵng 3,55%, Khánh Hòa 3,31%','Gia Lai tăng 3,72%; Đà Nẵng tăng 3,55%; Khánh Hòa tăng 3,31%','Cơ quan chọn nêu nơi tăng mạnh')
cpi('p12','2025_11','Tháng 11/2025 rau cả nước tăng 12,71%','Giá nhóm rau tươi, khô và chế biến tháng Mười Một tăng 12,71% so với tháng trước')
cpi('p13','2026_01','Tháng 1/2026 thịt lợn tăng 3,76% vì đàn chưa hồi phục','Chỉ số giá thịt lợn tăng 3,76% do nguồn cung thịt lợn chưa phục hồi hoàn toàn sau giai đoạn tái đàn chậm')
cpi('p14','2026_02','Tháng 2/2026 thịt lợn tăng 7,43%, có cả nhu cầu Tết','Chỉ số giá thịt lợn tăng 7,43% do nhu cầu tiêu thụ mạnh trong dịp Tết','Lẫn hai nguyên nhân: Tết và thiếu cung')
cpi('p15','2026_03','Tháng 3/2026 thịt lợn giảm 2,9%, kéo CPI xuống 0,12 điểm','Chỉ số giá thịt lợn giảm 2,9% so với tháng trước, tác động làm CPI giảm 0,12 điểm phần trăm','Số một tháng')
cpi('p16','2026_09','Tháng 9/2026 rau tăng 2,98% do mưa lớn kéo dài','Giá nhóm rau tươi, khô và chế biến tăng 2,98% so với tháng trước do mưa lớn kéo dài')
chu('p17',18810,'2019-12','Tháng 12/2019 nhóm ăn uống tăng 3,42% do dịch tả lợn làm thiếu thịt','nhóm hàng ăn và dịch vụ ăn uống tăng cao nhất 3,42% do dịch tả lợn châu Phi làm nguồn cung thịt lợn giảm')
chu('p18',18824,'2019','Năm 2019 gần 6 triệu con lợn bị tiêu hủy vì dịch','tổng số lợn tiêu hủy gần 6 triệu con, tương đương với tổng trọng lượng 340,8 nghìn tấn','Không nói gì về giá')
chu('p19',24292,'2020-09','Thịt lợn 9 tháng 2020 tăng 70,55%, đẩy CPI 2,39 điểm','riêng giá thịt lợn tăng 70,55% (làm CPI chung tăng 2,39%)')
chu('p20',26475,'2020-10','Tháng 10/2020 bão lũ miền Trung làm rau tăng 1,86%','do ảnh hưởng mưa bão, lũ lụt tại các tỉnh miền Trung nên giá rau tươi tăng 1,86%')
chu('p21',40374,'2022-10','Tháng 10/2022 rau tăng 2,22%, chủ yếu do mưa bão','Giá rau tươi, khô và chế biến tăng 2,22% so với tháng trước, chủ yếu do mưa bão ảnh hưởng đến thu hoạch rau')
chu('p22',53351,'2024-09','Tháng 9/2024 bão số 3, số 4 làm giá thực phẩm tăng cục bộ','ảnh hưởng của bão số 3, số 4 và hoàn lưu bão gây mưa lũ, ngập lụt diện rộng, làm đứt gãy giao thông vận chuyển hàng hóa')
lai('p23','gia-xang-cpi','c37')
W='https://www.imf.org/external/pubs/ft/wp/2015/wp1589.pdf'
them('p24','El Niño làm giá tăng trong ngắn hạn ở phần lớn các nước được xét','most countries in our sample experience short-run inflationary pressures following an El Niño shock','imf_wp1589',W,'1979–2013','mô hình 21 nền kinh tế','IMF','Không đo riêng Việt Nam','Nhiều nước')
them('p25','El Niño đẩy lạm phát Indonesia thêm 0,87, Thái Lan 0,55 điểm','Indonesia (0:87% after two quarters), and Thailand (0:55% after four quarters)','imf_wp1589',W,'1979–2013','mô hình 21 nền kinh tế','IMF','Không đo riêng Việt Nam','Indonesia, Thái Lan')
them('p26','Tác động của El Niño lên giá thường trễ ít nhất khoảng 6 tháng, đợt này dồn vào 2027 (dự báo)','tác động của El Nino thường có độ trễ ít nhất khoảng 6 tháng so với diễn biến thời tiết và khí hậu','gao_elnino',TN+'sieu-el-nino-ham-nong-gia-gao-viet-185261101213605172.htm','11/2026','báo dẫn chuyên gia','Thanh Niên','Là dự báo, không phải số đo')
them('p27','Đợt 2023–2024 Ấn Độ ngừng xuất gạo, giá gạo Việt Nam và Thái Lan vượt 600 USD/tấn','Ấn Độ tạm ngưng xuất khẩu gạo để đảm bảo nhu cầu lương thực nội địa, qua đó gây nên cơn sốt giá trên phạm vi toàn cầu','gao_ando',TN+'an-do-can-nhac-ap-thue-xuat-khau-gao-viet-nam-co-duoc-loi-185261127141137418.htm','2023–2024','báo dẫn chuyên gia','Thanh Niên','Không tách phần do El Niño')
them('p28','Tháng 11/2026 gạo 5% tấm Việt Nam tăng 16 USD lên 455 USD/tấn','gạo 5% tấm của Việt Nam tăng 16 USD lên 455 USD/tấn','gao_phi12',TN+'philippines-du-bao-tang-nhap-ki-luc-co-hoi-nao-cho-gao-viet-18526121110320879.htm','11/2026','báo dẫn báo cáo của Bộ Nông nghiệp Mỹ','Bộ Nông nghiệp Mỹ','Giá xuất khẩu, không phải giá bán lẻ')
them('p29','Đầu tháng 12/2026 thị trường gạo trầm lắng vì Philippines chưa cấp phép nhập','từ đầu tháng 12 đến nay, thị trường trầm lắng vì chính phủ Philippines chưa cấp giấy phép nhập khẩu (SPS) mới','gao_phi12',TN+'philippines-du-bao-tang-nhap-ki-luc-co-hoi-nao-cho-gao-viet-18526121110320879.htm','12/2026','báo hỏi doanh nghiệp','Thanh Niên','Lời kể của vài doanh nghiệp')
them('p30','25/12/2026 heo hơi 48.000–52.000 đồng/kg','Giá thu mua cao nhất cả nước hiện là 52.000 đồng/kg, trong khi mức thấp nhất đã lùi xuống 48.000 đồng/kg','heo_2512',TN+'gia-heo-hoi-hom-nay-25122026-ap-luc-giam-keo-dai-185261225073729477.htm','25/12/2026','báo ghi giá các tỉnh','Thanh Niên','Giá tại chuồng, không phải giá chợ')
them('p31','12/12/2026 heo hơi thấp hơn cùng kỳ khoảng 10.000 đồng/kg','Giá heo hơi bình quân cả nước là 50.500 đồng/kg, thấp hơn cùng kỳ năm trước khoảng 10.000 đồng/kg','heo_1212',TN+'gia-heo-hoi-hom-nay-12122026-mien-bac-mat-moc-50000-dong-kg-18526121114492822.htm','12/12/2026','báo ghi giá các tỉnh','Thanh Niên','Giá tại chuồng')
tt=B/'van-ban/tom-tat-tim-kiem.txt'
tt.write_text('Bản tóm tắt của công cụ tìm kiếm, chưa mở được trang gốc (máy chủ bị chặn).\nNOAA 10/12/2026 qua watchers.news: 96% El Niño rất mạnh, 25% đạt mức kỷ lục.\nRIETI 25e037: doanh nghiệp trong nước giảm việc làm khi lương tối thiểu tăng (cải cách 2011), doanh nghiệp vốn nước ngoài ít đổi.\nIDE 11/2025, Nguyễn Việt Cường: 2012–2020 không thấy giảm rõ việc làm, có giảm giờ làm.\n')
them('p32','NOAA 10/12/2026: khả năng cao El Niño rất mạnh','','tom-tat-tim-kiem','https://watchers.news/2026/12/10/noaa-lowers-chance-of-historic-strength-el-nino-to-25-but-very-strong-event-remains-likely/','12/2026','tóm tắt tìm kiếm','NOAA','Chưa mở được trang gốc','Thế giới','chi_thay_tom_tat')
# ===== thẻ 18
X3=U+'2026/10/3.1.-BC-phan-tich-xu-huong-SXKD-nganh-CNXD_QuyIII.2026-02.10.pdf'; XC='Chỉ hỏi doanh nghiệp công nghiệp chế biến, không hỏi hộ kinh doanh'
them('p41','Quý III/2026: 31,3% doanh nghiệp chế biến báo chi phí tăng','có 94,7% doanh nghiệp nhận định chi phí sản xuất một đơn vị sản phẩm tăng và giữ nguyên (31,3% tăng, 63,4% giữ nguyên)','xh_q3',X3,'quý III/2026','điều tra doanh nghiệp',TK,XC)
them('p42','Quý III/2026: 20,0% doanh nghiệp chế biến báo giá bán tăng','tăng và giữ nguyên là 93,6% (20,0% tăng, 73,6% giữ nguyên)','xh_q3',X3,'quý III/2026','điều tra doanh nghiệp',TK,XC)
them('p43','45,2% doanh nghiệp xin giảm lãi vay','Có 45,2% doanh nghiệp kiến nghị các ngân hàng tiếp tục giảm lãi suất cho vay, tăng 1,8 điểm phần trăm so với quý II/2026','xh_q3',X3,'quý III/2026','điều tra doanh nghiệp',TK,'Xin giảm lãi không đo được lãi nặng bao nhiêu')
them('p44','40,7% doanh nghiệp xin bình ổn giá nguyên vật liệu, năng lượng','Có 40,7% doanh nghiệp kiến nghị Nhà nước có các biện pháp bình ổn giá nguyên vật liệu, năng lượng','xh_q3',X3,'quý III/2026','điều tra doanh nghiệp',TK,XC)
u22=[l.split(',')[-1].strip() for l in open(B/'du-lieu/chi_phi_gia_ban_theo_quy.csv') if l.startswith('2022Q2,chi_phi')][0]
them('p45','Quý II/2022, xăng dầu đắt nhất: 53% doanh nghiệp báo chi phí tăng','quý II/2022 có 95,5% doanh nghiệp nhận định tăng và giữ nguyên (53,0% tăng, 42,5% giữ nguyên)','xhp_2022_06',u22,'quý II/2022','điều tra doanh nghiệp',TK,XC)
QK=TN+'nguyen-nhan-hang-quan-kho-giam-gia-185261106204807779.htm'
them('p46','Suất ăn bình dân: nguyên liệu 35–40% giá bán, nhân công 19–21%, mặt bằng 8–12%','nguyên liệu chiếm khoảng 35 - 40% giá bán, nhân công 19 - 21%, mặt bằng 8 - 12%','quan_kho',QK,'11/2026','ước của người trong nghề','Hiệp hội Ẩm thực TP.HCM','Lời ước của một người, không phải điều tra')
them('p47','Giá bán hàng quán đi chậm hơn thị trường 2–3 tháng','thường chậm hơn biến động thị trường khoảng 2 - 3 tháng','quan_kho',QK,'11/2026','ước của người trong nghề','Hiệp hội Ẩm thực TP.HCM','Không có số đo kèm theo')
them('p48','Gần 60% nhà hàng, quán ăn đã tăng giá năm 2025','có tới gần 60% nhà hàng, quán ăn đã điều chỉnh tăng giá trong năm 2025','quan_60',TN+'60-hang-quan-tang-gia-ban-185260409163141094.htm','2025','khảo sát hơn 3.000 cơ sở','iPOS.vn và Nestlé Professional','Không rõ cách chọn mẫu; bên khảo sát bán dịch vụ cho quán')
them('p49','Hơn 40% chỉ tăng giá dưới 5%','Hơn 40% đơn vị chỉ điều chỉnh dưới 5%, khoảng 16% tăng từ 5-10%, trong khi tỉ lệ tăng trên 10% chỉ chiếm hơn 2%','quan_60',TN+'60-hang-quan-tang-gia-ban-185260409163141094.htm','2025','khảo sát hơn 3.000 cơ sở','iPOS.vn và Nestlé Professional','Như p48')
them('p50','Năm 2022 giá nguyên liệu bình ổn lại mà hàng quán không giảm giá','sau khi giá nguyên liệu bình ổn trở lại, vẫn không nơi nào có động thái giảm giá','quan_de',TN+'vi-sao-hang-quan-tang-gia-de-giam-kho-185260424204234606.htm','2022','báo kể','Thanh Niên','Lời kể, không phải số đo')
them('p51','Bằng chứng ngược: quán nhỏ chịu lời ít để giữ khách thay vì tăng giá','Dù lợi nhuận giảm, nhiều tiểu thương vẫn chấp nhận bán lời ít để giữ chân khách quen','quan_gas',TN+'gia-gas-thuc-pham-tang-cao-hang-quan-gong-minh-giu-gia-tang-vai-ngan-la-thay-met-roi-185260312163255738.htm','3/2026','báo hỏi vài quán','Thanh Niên','Vài quán ở một con đường')
them('p52','Hộ kinh doanh nói không tăng được giá vì sức mua giảm','giá bán không thể tăng, sức mua giảm','hkd_ap',TN+'giam-ap-luc-cho-ho-kinh-doanh-185260616213836758.htm','6/2026','báo hỏi hộ kinh doanh','Thanh Niên','Lời một hộ')
them('p53','63–64% hộ kinh doanh lo chi phí làm thủ tục thuế','lo ngại về chi phí tuân thủ cao xuất hiện ở khoảng 63 - 64% hộ','hkd_cp',TN+'chi-phi-ho-kinh-doanh-tang-manh-185260519220242954.htm','2–4/2026','khảo sát hơn 1.000 hộ','VCCI','Lo ngại, không phải số tiền')
them('p54','Một hộ trả 3 triệu đồng/tháng thuê kê khai thuế','bà phải thuê dịch vụ kế toán thực hiện thay với phí 3 triệu đồng/tháng','hkd_cp',TN+'chi-phi-ho-kinh-doanh-tang-manh-185260519220242954.htm','2026','báo hỏi một hộ','Thanh Niên','Một hộ')
them('p55','Bộ Nội vụ ước: lương tối thiểu tăng 7,2% thì chi phí doanh nghiệp tăng 0,5–0,6%','Dự báo chi phí của doanh nghiệp tăng bình quân khoảng 0,5 - 0,6%, trong đó ngành dệt may, da giày tăng khoảng 1,1 - 1,2%','ltt_dn26',TN+'tang-luong-toi-thieu-tu-nam-2026-tac-dong-the-nao-den-doanh-nghiep-185251002121949877.htm','2026','dự báo của cơ quan soạn thảo','Bộ Nội vụ','Là dự báo trước khi tăng, không phải số đo sau đó')
them('p56','Phần lớn doanh nghiệp đã trả cao hơn mức tối thiểu, nên chủ yếu tăng tiền bảo hiểm','khi thực hiện mức lương tối thiểu mới chủ yếu chỉ làm tăng chi phí đóng các khoản bảo hiểm bắt buộc','ltt_dn26',TN+'tang-luong-toi-thieu-tu-nam-2026-tac-dong-the-nao-den-doanh-nghiep-185251002121949877.htm','2026','nhận định của cơ quan soạn thảo','Bộ Nội vụ','Nhận định; hộ không đóng bảo hiểm thì khác')
lai('p57','bai-gia-dinh-mam-non','gd12')
them('p58','Người thuê lao động đóng bảo hiểm thông thường 21,5% lương','doanh nghiệp đóng thông thường 21,5% , người lao động đóng 10,5%','bhxh_lvn','https://luatvietnam.vn/bao-hiem/ty-le-dong-bhxh-cua-doanh-nghiep-va-nguoi-lao-dong-563-100379-article.html','2026','trang luật giải thích','LuatVietnam','Có trường hợp mức đóng thấp hơn')
lai('p59','lai-suat-viet-nam','l38'); lai('p60','no-xau-nha-o','n55')
them('p61','Giá điện bình quân giảm 2% từ 1/11/2026','Giá bán lẻ điện bình quân mới là 2.159,9037 đồng/kWh, chưa bao gồm thuế giá trị gia tăng (VAT), giảm 2%','dien_cp','https://xaydungchinhsach.chinhphu.vn/dieu-chinh-giam-gia-ban-le-dien-binh-quan-tu-ngay-1-11-2026-119261101071241627.htm','11/2026','thông báo giá','Chính phủ','Giá bình quân, từng nhóm khách khác nhau')
lai('p62','gia-xang-cpi','c59'); lai('p63','gia-xang-cpi','c75')
i24=re.sub(r'\s+',' ',(B/'van-ban/imf_ar24.txt').read_text())
them('p64','IMF 2024: lương tối thiểu và giá do Nhà nước quản có thể đẩy lạm phát','rising public and minimum wages and pensions, as well as expected further increases in administrative prices, could put additional pressure on inflation','imf_ar24','https://www.imf.org/-/media/files/publications/cr/2024/english/1vnmea2024001-print-pdf.pdf','2024','nhận định','IMF','Là cảnh báo, không có số đo')
wb=B/'van-ban/wb_dieu_tra_dn.txt'
if not wb.exists():
    import urllib.request
    L=[]
    for k in('OBS.OBST1','OBS.OBST10','OBS.OBST8','FIN.FIN14'):
        L.append(urllib.request.urlopen(f'https://api.worldbank.org/v2/country/VNM/indicator/IC.FRM.{k}?source=13&format=json').read().decode())
    wb.write_text('\n'.join(L))
v=re.search(r'"Percent of firms choosing access to finance as their biggest obstacle"\},"country":\{"id":"VN","value":"Vietnam"\},"countryiso3code":"VNM","date":"2015","value":[\d.]+',wb.read_text())[0]
WB='https://api.worldbank.org/v2/country/VNM/indicator/IC.FRM.OBS.OBST1?source=13&format=json'
them('p65','Năm 2015, 21,8% doanh nghiệp coi khó vay vốn là trở ngại lớn nhất',v,'wb_dieu_tra_dn',WB,'2015','điều tra doanh nghiệp','Ngân hàng Thế giới','Đã 11 năm; khó vay khác với lãi cao')
v=re.search(r'"Percent of firms choosing labor regulations as their biggest obstacle"\},"country":\{"id":"VN","value":"Vietnam"\},"countryiso3code":"VNM","date":"2015","value":[\d.]+',wb.read_text())[0]
them('p66','Năm 2015 chỉ 3,4% coi quy định lao động là trở ngại lớn nhất',v,'wb_dieu_tra_dn',WB.replace('OBST1','OBST10'),'2015','điều tra doanh nghiệp','Ngân hàng Thế giới','Đã 11 năm; quy định lao động rộng hơn lương tối thiểu')
them('p67','Nghiên cứu Nhật: doanh nghiệp trong nước giảm việc làm khi lương tối thiểu tăng','','tom-tat-tim-kiem','https://www.rieti.go.jp/jp/publications/dp/25e037.pdf','2011','tóm tắt tìm kiếm','RIETI','Chưa mở được trang gốc',tt='chi_thay_tom_tat')
them('p68','Nghiên cứu 2012–2020: không thấy giảm rõ việc làm, có giảm giờ làm','','tom-tat-tim-kiem','https://www.ide.go.jp/English/ResearchColumns/Columns/2025/nguyen.html','2012–2020','tóm tắt tìm kiếm','IDE-JETRO','Chưa mở được trang gốc',tt='chi_thay_tom_tat')
json.dump(A,open(B/'bang-chung.json','w'),ensure_ascii=False,indent=1); print(len(A),sum(a['trang_thai']=='da_mo_nguon' for a in A))
print([ (a['id'],a['trich_nguyen_van'][-40:]) for a in A if a['id'] in('p65','p66')])
