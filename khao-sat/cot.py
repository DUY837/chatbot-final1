"""Tên cột đúng như khi xuất câu trả lời Google Biểu mẫu (tạo bởi AnTam-GoogleForms.gs) ra CSV."""
DONG_Y = 'Quý vị có đồng ý tham gia khảo sát không?'
# Phiếu 1
P1 = dict(
    tuoi='Ông/bà bao nhiêu tuổi?', gioi='Giới tính', song='Hiện ông/bà sống cùng ai?', noi='Nơi ở',
    benh='Ông/bà đang điều trị bệnh nào lâu dài?', soloai='Mỗi ngày ông/bà uống bao nhiêu loại thuốc (kể cả thuốc bổ)?',
    solan='Mỗi ngày ông/bà uống thuốc mấy lần?', cachnho='Ông/bà nhớ giờ uống thuốc bằng cách nào?',
    quen='Trong 1 tháng qua, ông/bà có lần nào QUÊN uống thuốc không?', khongchac='Đã bao giờ ông/bà KHÔNG CHẮC mình đã uống thuốc hay chưa?',
    khokhan='Khó khăn lớn nhất khi dùng thuốc là gì?', do='Ông/bà có tự đo các chỉ số tại nhà không?', ghi='Nếu có đo, ông/bà ghi kết quả ở đâu?',
    dt='Ông/bà đang dùng loại điện thoại nào?', thao='Ông/bà tự đánh giá mức độ thành thạo điện thoại', dung='Ông/bà thường dùng điện thoại để làm gì?',
    go='Ông/bà gõ chữ trên điện thoại như thế nào?', khodt='Khi dùng điện thoại, điều gì làm ông/bà thấy khó?',
    luoi='Mỗi chức năng dưới đây quan trọng với ông/bà ở mức nào?',
    troly='Ông/bà có muốn nói chuyện với “trợ lý” trên điện thoại (ví dụ hỏi “hôm nay tôi uống thuốc gì?”) không?',
    xung='Ông/bà muốn trợ lý xưng hô thế nào?', chiase='Ông/bà có đồng ý cho con cháu xem việc uống thuốc và chỉ số sức khỏe của mình không?',
    mongmuon='Nếu có một ứng dụng giúp việc uống thuốc, điều ông/bà mong muốn nhất là gì?')
P1_TINHNANG = ['Nhắc giờ uống thuốc bằng chuông to và rung', 'Hiện hình viên thuốc để dễ nhận biết', 'Bấm một nút “Tôi đã uống” để ghi lại',
               'Nhắc lại nếu chưa uống', 'Báo khi thuốc sắp hết', 'Ghi huyết áp, đường huyết hằng ngày', 'Xem biểu đồ chỉ số theo tuần',
               'Báo cho con cháu khi quên thuốc', 'Nút gọi khẩn cấp cho người thân / 115', 'Hỏi đáp bằng giọng nói (trợ lý ảo)',
               'Đọc to lời nhắc và câu trả lời', 'Chỉnh chữ to hơn']
P1_OPT = dict(
    tuoi=['60 – 64', '65 – 69', '70 – 74', '75 – 79', '80 trở lên'],
    benh=['Tăng huyết áp', 'Tiểu đường', 'Mỡ máu cao', 'Tim mạch', 'Xương khớp, loãng xương'],
    soloai=['1 – 2 loại', '3 – 4 loại', '5 – 9 loại', '10 loại trở lên'],
    quen=['Không lần nào', '1 – 2 lần', '3 – 5 lần', 'Trên 5 lần'],
    khongchac=['Chưa bao giờ', 'Thỉnh thoảng', 'Thường xuyên'],
    khokhan=['Quên giờ uống', 'Nhầm thuốc', 'Chữ trên vỏ thuốc nhỏ', 'Không nhớ đã uống chưa', 'Hết thuốc mà không biết', 'Uống nhiều loại, rối', 'Không nhớ uống trước hay sau ăn'],
    cachnho=['Tự nhớ', 'Hộp chia thuốc', 'Con cháu nhắc', 'Báo thức điện thoại', 'Ghi giấy, dán tường'],
    dt=['Điện thoại cảm ứng', 'Điện thoại bàn phím (“cục gạch”)', 'Không dùng điện thoại'],
    thao=['1 – Rất kém', '2 – Kém', '3 – Tạm được', '4 – Khá', '5 – Thành thạo'],
    go=['Gõ có dấu', 'Gõ không dấu', 'Nói vào máy (giọng nói)', 'Không gõ chữ được'],
    khodt=['Chữ nhỏ, khó đọc', 'Nút nhỏ, hay bấm nhầm', 'Nhiều chữ tiếng Anh', 'Không biết bấm vào đâu', 'Sợ bấm hỏng máy', 'Phải vuốt, giữ ngón tay', 'Âm báo nhỏ, khó nghe'],
    troly=['Rất muốn', 'Có thể thử', 'Không muốn', 'Không biết'],
    xung=['“Cháu” – gọi “ông/bà”', '“Cháu” – gọi “bác/cô/chú”', '“Tôi” – gọi “anh/chị”'],
    chiase=['Đồng ý tất cả', 'Chỉ khi quên thuốc hoặc chỉ số bất thường', 'Không đồng ý'],
)
L5_QT = ['Rất không quan trọng', 'Không quan trọng', 'Bình thường', 'Quan trọng', 'Rất quan trọng']
L5_DY = ['Hoàn toàn không đồng ý', 'Không đồng ý', 'Bình thường', 'Đồng ý', 'Hoàn toàn đồng ý']
# Phiếu 2
P2 = dict(qh='Quan hệ của anh/chị với người cao tuổi', song='Anh/chị có sống cùng người cao tuổi không?',
          cach='Anh/chị theo dõi việc uống thuốc của bố/mẹ bằng cách nào?', tg='Mỗi ngày anh/chị dành khoảng bao lâu cho việc nhắc/kiểm tra thuốc?',
          lo='Anh/chị lo lắng nhất điều gì?', luoi='Mức độ quan trọng của các tính năng dành cho người chăm sóc', kenh='Anh/chị muốn nhận thông báo qua kênh nào?')
P2_TINHNANG = ['Nhận thông báo khi bố/mẹ quên thuốc quá 30 phút', 'Xem lịch sử uống thuốc hằng ngày', 'Nhận báo cáo chỉ số sức khỏe hằng tuần',
               'Cảnh báo ngay khi chỉ số bất thường', 'Nhập/sửa đơn thuốc từ xa giúp bố/mẹ', 'Nhận cuộc gọi + vị trí khi bố/mẹ bấm khẩn cấp', 'Nhắc mua thuốc khi sắp hết']
P2_OPT = dict(song=['Sống cùng', 'Cùng tỉnh/thành, khác nhà', 'Khác tỉnh/thành', 'Ở nước ngoài'],
              tg=['Dưới 5 phút', '5 – 15 phút', '15 – 30 phút', 'Trên 30 phút'],
              lo=['Bố/mẹ quên thuốc', 'Uống nhầm / uống trùng', 'Thuốc hết mà không biết', 'Chỉ số bất thường không ai biết', 'Có chuyện khẩn cấp khi ở một mình'],
              kenh=['Ứng dụng riêng', 'Zalo', 'Tin nhắn SMS', 'Cuộc gọi'])
# cặp tính năng tương ứng NCT – người chăm sóc (để so sánh)
CAP = [('Báo cho con cháu khi quên thuốc', 'Nhận thông báo khi bố/mẹ quên thuốc quá 30 phút', 'Báo người thân khi quên thuốc'),
       ('Nút gọi khẩn cấp cho người thân / 115', 'Nhận cuộc gọi + vị trí khi bố/mẹ bấm khẩn cấp', 'Gọi khẩn cấp'),
       ('Báo khi thuốc sắp hết', 'Nhắc mua thuốc khi sắp hết', 'Báo thuốc sắp hết'),
       ('Xem biểu đồ chỉ số theo tuần', 'Nhận báo cáo chỉ số sức khỏe hằng tuần', 'Báo cáo chỉ số theo tuần')]
# Phiếu 3
P3_MA = 'Mã người tham gia (P1, P2, … – trùng với file thực nghiệm)'
SUS = 'Thang đo SUS'
SUS_ITEMS = ['1. Tôi nghĩ tôi sẽ muốn dùng ứng dụng này thường xuyên.', '2. Tôi thấy ứng dụng này phức tạp một cách không cần thiết.',
             '3. Tôi thấy ứng dụng này dễ sử dụng.', '4. Tôi nghĩ tôi cần người hướng dẫn mới dùng được ứng dụng này.',
             '5. Tôi thấy các chức năng được sắp xếp hợp lý.', '6. Tôi thấy ứng dụng có nhiều chỗ không nhất quán.',
             '7. Tôi nghĩ hầu hết mọi người sẽ học dùng ứng dụng này rất nhanh.', '8. Tôi thấy ứng dụng này rất khó dùng.',
             '9. Tôi cảm thấy tự tin khi dùng ứng dụng này.', '10. Tôi phải học nhiều thứ trước khi dùng được ứng dụng này.']
PHAN = 'Ông/bà đồng ý với mỗi nhận xét ở mức nào?'
PHAN_ITEMS = ['Chữ trên màn hình đủ to, dễ đọc', 'Nút bấm đủ lớn, ít bấm nhầm', 'Lời nhắc uống thuốc dễ thấy, dễ hiểu',
              'Hình viên thuốc giúp tôi nhận ra thuốc', 'Ghi huyết áp bằng nút + / − dễ dàng', 'Trợ lý An hiểu đúng điều tôi nói/gõ',
              'Câu trả lời của Trợ lý An dễ hiểu', 'Nút gọi khẩn cấp (giữ 2 giây) dễ dùng', 'Tôi tin tưởng thông tin ứng dụng hiển thị']
TACVU = ['T1. Xác nhận đã uống thuốc', 'T2a. Ghi HA bằng biểu mẫu', 'T2b. Ghi HA bằng Trợ lý An', 'T3. Thêm thuốc mới',
         'T4. Gọi con gái', 'T5. Tìm thuốc sắp hết', 'T6. Hỏi lịch thuốc qua trợ lý']
KQ = 'Kết quả từng tác vụ'
KQ_OPT = ['Hoàn thành, không cần giúp', 'Hoàn thành, cần gợi ý', 'Không hoàn thành']
TG = 'Thời gian (giây) – '
LOI = 'Số lỗi – '
CAU = 'Các câu người tham gia nói/gõ với Trợ lý An (ghi nguyên văn, mỗi câu một dòng; đánh dấu [SAI] nếu trợ lý hiểu sai)'
MUON = 'Ông/bà có muốn dùng ứng dụng này hằng ngày không?'
