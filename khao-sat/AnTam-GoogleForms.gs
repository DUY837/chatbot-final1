/**
 * TẠO 3 GOOGLE BIỂU MẪU KHẢO SÁT CHO ĐỀ TÀI "AN TÂM"
 * Học phần Tương tác người – máy
 *
 * Cách dùng:
 *  1. Vào https://script.google.com → Dự án mới (New project)
 *  2. Xóa hết code mẫu, dán toàn bộ file này vào, bấm Lưu (Ctrl+S)
 *  3. Chọn hàm "taoTatCa" ở thanh trên → bấm Chạy (Run)
 *  4. Lần đầu Google hỏi quyền → chọn tài khoản → Nâng cao (Advanced) → Đi tới dự án → Cho phép
 *  5. Mở "Nhật ký thực thi" (Execution log) để lấy link 3 biểu mẫu + 1 trang tính câu trả lời
 *     (các file cũng nằm trong Google Drive của bạn)
 */

const L5_QT = ['Rất không quan trọng', 'Không quan trọng', 'Bình thường', 'Quan trọng', 'Rất quan trọng'];
const L5_DY = ['Hoàn toàn không đồng ý', 'Không đồng ý', 'Bình thường', 'Đồng ý', 'Hoàn toàn đồng ý'];
const LOI_MO =
  'Em là sinh viên, đang thiết kế ứng dụng điện thoại “An Tâm” giúp người cao tuổi nhắc uống thuốc và theo dõi sức khỏe. ' +
  'Ý kiến của quý vị giúp ứng dụng dễ dùng hơn. Không có câu trả lời đúng hay sai; quý vị có thể bỏ qua câu không muốn trả lời. ' +
  'Thông tin chỉ dùng cho bài học, không ghi tên, không chia sẻ ra ngoài.';

function taoTatCa() {
  const ss = SpreadsheetApp.create('An Tâm – Câu trả lời khảo sát');
  const f1 = taoPhieu1_();
  const f2 = taoPhieu2_();
  const f3 = taoPhieu3_();
  [f1, f2, f3].forEach(f => f.setDestination(FormApp.DestinationType.SPREADSHEET, ss.getId()));
  const out = [
    ['Phiếu 1 – Người cao tuổi', f1],
    ['Phiếu 2 – Người chăm sóc', f2],
    ['Phiếu 3 – Đánh giá sau dùng thử', f3],
  ];
  out.forEach(([ten, f]) => {
    Logger.log(ten);
    Logger.log('   Link gửi người trả lời: ' + f.shortenFormUrl(f.getPublishedUrl()));
    Logger.log('   Link chỉnh sửa:         ' + f.getEditUrl());
  });
  Logger.log('Trang tính câu trả lời: ' + ss.getUrl());
}

/* ---------- tiện ích ---------- */
function moForm_(tieuDe, moTa) {
  const f = FormApp.create(tieuDe);
  f.setDescription(moTa)
    .setProgressBar(true)
    .setCollectEmail(false)
    .setShowLinkToRespondAgain(true) // người phỏng vấn điền nhiều phiếu liên tiếp
    .setConfirmationMessage('Xin chân thành cảm ơn quý vị đã dành thời gian!');
  return f;
}
function dongY_(f) {
  const q = f.addMultipleChoiceItem().setTitle('Quý vị có đồng ý tham gia khảo sát không?').setHelpText(LOI_MO).setRequired(true);
  q.setChoices([
    q.createChoice('Tôi đồng ý tham gia', FormApp.PageNavigationType.CONTINUE),
    q.createChoice('Tôi không đồng ý', FormApp.PageNavigationType.SUBMIT),
  ]);
}
function phan_(f, ten, moTa) { return f.addPageBreakItem().setTitle(ten).setHelpText(moTa || ''); }
function mot_(f, tieuDe, luaChon, khac) { // chọn 1
  const q = f.addMultipleChoiceItem().setTitle(tieuDe).setChoiceValues(luaChon);
  if (khac) q.showOtherOption(true);
  return q;
}
function nhieu_(f, tieuDe, luaChon, khac, toiDa) { // chọn nhiều
  const q = f.addCheckboxItem().setTitle(tieuDe).setChoiceValues(luaChon);
  if (khac) q.showOtherOption(true);
  if (toiDa) q.setValidation(FormApp.createCheckboxValidation().requireSelectAtMost(toiDa).setHelpText('Chọn tối đa ' + toiDa + ' ý').build());
  return q;
}
function luoi_(f, tieuDe, hang, cot) { return f.addGridItem().setTitle(tieuDe).setRows(hang).setColumns(cot); }
function mo_(f, tieuDe) { return f.addParagraphTextItem().setTitle(tieuDe); }

/* ---------- PHIẾU 1 ---------- */
function taoPhieu1_() {
  const f = moForm_('Phiếu 1 – Khảo sát nhu cầu người cao tuổi (ứng dụng An Tâm)',
    'Về việc dùng thuốc, theo dõi sức khỏe và sử dụng điện thoại. Khoảng 15 phút. ' +
    'Nếu ông/bà khó đọc, người phỏng vấn có thể đọc to và điền giúp.');
  f.addTextItem().setTitle('Mã phiếu (người phỏng vấn ghi)');
  dongY_(f);

  phan_(f, 'Phần A. Thông tin chung');
  mot_(f, 'Ông/bà bao nhiêu tuổi?', ['60 – 64', '65 – 69', '70 – 74', '75 – 79', '80 trở lên']);
  mot_(f, 'Giới tính', ['Nam', 'Nữ']);
  mot_(f, 'Hiện ông/bà sống cùng ai?', ['Một mình', 'Với vợ/chồng', 'Với con cháu'], true);
  mot_(f, 'Nơi ở', ['Thành phố', 'Thị trấn / thị xã', 'Nông thôn']);

  phan_(f, 'Phần B. Sức khỏe và thuốc');
  nhieu_(f, 'Ông/bà đang điều trị bệnh nào lâu dài?', ['Tăng huyết áp', 'Tiểu đường', 'Mỡ máu cao', 'Tim mạch', 'Xương khớp, loãng xương'], true);
  mot_(f, 'Mỗi ngày ông/bà uống bao nhiêu loại thuốc (kể cả thuốc bổ)?', ['1 – 2 loại', '3 – 4 loại', '5 – 9 loại', '10 loại trở lên']);
  mot_(f, 'Mỗi ngày ông/bà uống thuốc mấy lần?', ['1 lần', '2 lần', '3 lần', 'Từ 4 lần trở lên']);
  nhieu_(f, 'Ông/bà nhớ giờ uống thuốc bằng cách nào?', ['Tự nhớ', 'Hộp chia thuốc', 'Con cháu nhắc', 'Báo thức điện thoại', 'Ghi giấy, dán tường'], true);
  mot_(f, 'Trong 1 tháng qua, ông/bà có lần nào QUÊN uống thuốc không?', ['Không lần nào', '1 – 2 lần', '3 – 5 lần', 'Trên 5 lần']);
  mot_(f, 'Đã bao giờ ông/bà KHÔNG CHẮC mình đã uống thuốc hay chưa?', ['Chưa bao giờ', 'Thỉnh thoảng', 'Thường xuyên']);
  nhieu_(f, 'Khó khăn lớn nhất khi dùng thuốc là gì?', ['Quên giờ uống', 'Nhầm thuốc', 'Chữ trên vỏ thuốc nhỏ', 'Không nhớ đã uống chưa',
    'Hết thuốc mà không biết', 'Uống nhiều loại, rối', 'Không nhớ uống trước hay sau ăn'], true, 3);
  nhieu_(f, 'Ông/bà có tự đo các chỉ số tại nhà không?', ['Huyết áp', 'Đường huyết', 'Cân nặng', 'Không đo']);
  nhieu_(f, 'Nếu có đo, ông/bà ghi kết quả ở đâu?', ['Không ghi lại', 'Sổ tay / giấy', 'Máy đo tự lưu', 'Điện thoại', 'Báo cho con/bác sĩ']);

  phan_(f, 'Phần C. Sử dụng điện thoại');
  const qDT = f.addMultipleChoiceItem().setTitle('Ông/bà đang dùng loại điện thoại nào?');
  mot_(f, 'Ông/bà tự đánh giá mức độ thành thạo điện thoại', ['1 – Rất kém', '2 – Kém', '3 – Tạm được', '4 – Khá', '5 – Thành thạo']);
  nhieu_(f, 'Ông/bà thường dùng điện thoại để làm gì?', ['Nghe gọi', 'Zalo / Messenger', 'Gọi video', 'Xem tin tức, YouTube', 'Chụp ảnh',
    'Chuyển tiền / thanh toán', 'Báo thức / nhắc việc'], true);
  mot_(f, 'Ông/bà gõ chữ trên điện thoại như thế nào?', ['Gõ có dấu', 'Gõ không dấu', 'Nói vào máy (giọng nói)', 'Không gõ chữ được']);
  nhieu_(f, 'Khi dùng điện thoại, điều gì làm ông/bà thấy khó?', ['Chữ nhỏ, khó đọc', 'Nút nhỏ, hay bấm nhầm', 'Nhiều chữ tiếng Anh',
    'Không biết bấm vào đâu', 'Sợ bấm hỏng máy', 'Phải vuốt, giữ ngón tay', 'Âm báo nhỏ, khó nghe'], true);

  phan_(f, 'Phần D. Mong muốn về ứng dụng');
  luoi_(f, 'Mỗi chức năng dưới đây quan trọng với ông/bà ở mức nào?', [
    'Nhắc giờ uống thuốc bằng chuông to và rung', 'Hiện hình viên thuốc để dễ nhận biết', 'Bấm một nút “Tôi đã uống” để ghi lại',
    'Nhắc lại nếu chưa uống', 'Báo khi thuốc sắp hết', 'Ghi huyết áp, đường huyết hằng ngày', 'Xem biểu đồ chỉ số theo tuần',
    'Báo cho con cháu khi quên thuốc', 'Nút gọi khẩn cấp cho người thân / 115', 'Hỏi đáp bằng giọng nói (trợ lý ảo)',
    'Đọc to lời nhắc và câu trả lời', 'Chỉnh chữ to hơn'], L5_QT);
  mot_(f, 'Ông/bà có muốn nói chuyện với “trợ lý” trên điện thoại (ví dụ hỏi “hôm nay tôi uống thuốc gì?”) không?', ['Rất muốn', 'Có thể thử', 'Không muốn', 'Không biết']);
  mot_(f, 'Ông/bà muốn trợ lý xưng hô thế nào?', ['“Cháu” – gọi “ông/bà”', '“Cháu” – gọi “bác/cô/chú”', '“Tôi” – gọi “anh/chị”'], true);
  mot_(f, 'Ông/bà có đồng ý cho con cháu xem việc uống thuốc và chỉ số sức khỏe của mình không?', ['Đồng ý tất cả', 'Chỉ khi quên thuốc hoặc chỉ số bất thường', 'Không đồng ý']);

  const pE = phan_(f, 'Phần E. Ý kiến khác');
  mo_(f, 'Nếu có một ứng dụng giúp việc uống thuốc, điều ông/bà mong muốn nhất là gì?');
  mo_(f, 'Ông/bà có lo ngại gì khi dùng ứng dụng như vậy không?');

  // rẽ nhánh: không dùng điện thoại cảm ứng → bỏ qua Phần C, D, tới thẳng Phần E
  qDT.setChoices([
    qDT.createChoice('Điện thoại cảm ứng', FormApp.PageNavigationType.CONTINUE),
    qDT.createChoice('Điện thoại bàn phím (“cục gạch”)', pE),
    qDT.createChoice('Không dùng điện thoại', pE),
  ]);
  return f;
}

/* ---------- PHIẾU 2 ---------- */
function taoPhieu2_() {
  const f = moForm_('Phiếu 2 – Khảo sát người chăm sóc người cao tuổi (ứng dụng An Tâm)',
    'Dành cho con, cháu hoặc người chăm sóc người cao tuổi. Khoảng 8 phút.');
  dongY_(f);

  phan_(f, 'Phần A. Thông tin chung');
  mot_(f, 'Quan hệ của anh/chị với người cao tuổi', ['Con', 'Cháu', 'Vợ/chồng', 'Người chăm sóc thuê'], true);
  mot_(f, 'Anh/chị có sống cùng người cao tuổi không?', ['Sống cùng', 'Cùng tỉnh/thành, khác nhà', 'Khác tỉnh/thành', 'Ở nước ngoài']);

  phan_(f, 'Phần B. Việc chăm sóc hiện nay');
  nhieu_(f, 'Anh/chị theo dõi việc uống thuốc của bố/mẹ bằng cách nào?', ['Gọi điện nhắc', 'Nhắn Zalo', 'Chia thuốc sẵn vào hộp',
    'Nhờ người ở cùng nhắc', 'Không theo dõi được'], true);
  mot_(f, 'Mỗi ngày anh/chị dành khoảng bao lâu cho việc nhắc/kiểm tra thuốc?', ['Dưới 5 phút', '5 – 15 phút', '15 – 30 phút', 'Trên 30 phút']);
  nhieu_(f, 'Anh/chị lo lắng nhất điều gì?', ['Bố/mẹ quên thuốc', 'Uống nhầm / uống trùng', 'Thuốc hết mà không biết',
    'Chỉ số bất thường không ai biết', 'Có chuyện khẩn cấp khi ở một mình'], true, 3);

  phan_(f, 'Phần C. Mong muốn');
  luoi_(f, 'Mức độ quan trọng của các tính năng dành cho người chăm sóc', [
    'Nhận thông báo khi bố/mẹ quên thuốc quá 30 phút', 'Xem lịch sử uống thuốc hằng ngày', 'Nhận báo cáo chỉ số sức khỏe hằng tuần',
    'Cảnh báo ngay khi chỉ số bất thường', 'Nhập/sửa đơn thuốc từ xa giúp bố/mẹ', 'Nhận cuộc gọi + vị trí khi bố/mẹ bấm khẩn cấp',
    'Nhắc mua thuốc khi sắp hết'], L5_QT);
  nhieu_(f, 'Anh/chị muốn nhận thông báo qua kênh nào?', ['Ứng dụng riêng', 'Zalo', 'Tin nhắn SMS', 'Cuộc gọi']);
  mo_(f, 'Anh/chị có lo ngại gì về quyền riêng tư khi xem dữ liệu sức khỏe của bố/mẹ?');
  mo_(f, 'Góp ý khác');
  return f;
}

/* ---------- PHIẾU 3 ---------- */
function taoPhieu3_() {
  const f = moForm_('Phiếu 3 – Đánh giá sau khi dùng thử ứng dụng An Tâm',
    'Điền sau khi người tham gia đã thử các tác vụ trên bản mẫu. Khoảng 7 phút. Người quan sát điền Phần D.');
  f.addTextItem().setTitle('Mã người tham gia (P1, P2, … – trùng với file thực nghiệm)').setRequired(true)
    .setValidation(FormApp.createTextValidation().requireTextMatchesPattern('^P[0-9]+$').setHelpText('Nhập dạng P1, P2, …').build());

  phan_(f, 'Phần A. Đánh giá chung (thang SUS)', 'Ông/bà đồng ý với mỗi câu ở mức nào?');
  luoi_(f, 'Thang đo SUS', [
    '1. Tôi nghĩ tôi sẽ muốn dùng ứng dụng này thường xuyên.', '2. Tôi thấy ứng dụng này phức tạp một cách không cần thiết.',
    '3. Tôi thấy ứng dụng này dễ sử dụng.', '4. Tôi nghĩ tôi cần người hướng dẫn mới dùng được ứng dụng này.',
    '5. Tôi thấy các chức năng được sắp xếp hợp lý.', '6. Tôi thấy ứng dụng có nhiều chỗ không nhất quán.',
    '7. Tôi nghĩ hầu hết mọi người sẽ học dùng ứng dụng này rất nhanh.', '8. Tôi thấy ứng dụng này rất khó dùng.',
    '9. Tôi cảm thấy tự tin khi dùng ứng dụng này.', '10. Tôi phải học nhiều thứ trước khi dùng được ứng dụng này.'], L5_DY)
    .setRequired(true);

  phan_(f, 'Phần B. Đánh giá từng phần');
  luoi_(f, 'Ông/bà đồng ý với mỗi nhận xét ở mức nào?', [
    'Chữ trên màn hình đủ to, dễ đọc', 'Nút bấm đủ lớn, ít bấm nhầm', 'Lời nhắc uống thuốc dễ thấy, dễ hiểu',
    'Hình viên thuốc giúp tôi nhận ra thuốc', 'Ghi huyết áp bằng nút + / − dễ dàng', 'Trợ lý An hiểu đúng điều tôi nói/gõ',
    'Câu trả lời của Trợ lý An dễ hiểu', 'Nút gọi khẩn cấp (giữ 2 giây) dễ dùng', 'Tôi tin tưởng thông tin ứng dụng hiển thị'], L5_DY);

  phan_(f, 'Phần C. Câu hỏi mở');
  mo_(f, 'Ông/bà thích nhất điều gì ở ứng dụng?');
  mo_(f, 'Chỗ nào làm ông/bà thấy khó hoặc bối rối?');
  mot_(f, 'Ông/bà có muốn dùng ứng dụng này hằng ngày không?', ['Có', 'Có thể', 'Không']);
  mo_(f, 'Vì sao?');

  phan_(f, 'Phần D. Dành cho người quan sát', 'Không đọc phần này cho người tham gia.');
  const tacVu = ['T1. Xác nhận đã uống thuốc', 'T2a. Ghi HA bằng biểu mẫu', 'T2b. Ghi HA bằng Trợ lý An', 'T3. Thêm thuốc mới',
    'T4. Gọi con gái', 'T5. Tìm thuốc sắp hết', 'T6. Hỏi lịch thuốc qua trợ lý'];
  luoi_(f, 'Kết quả từng tác vụ', tacVu, ['Hoàn thành, không cần giúp', 'Hoàn thành, cần gợi ý', 'Không hoàn thành']);
  tacVu.forEach(t => {
    f.addTextItem().setTitle('Thời gian (giây) – ' + t)
      .setValidation(FormApp.createTextValidation().requireNumberGreaterThanOrEqualTo(0).setHelpText('Nhập số giây').build());
  });
  tacVu.forEach(t => {
    f.addTextItem().setTitle('Số lỗi – ' + t)
      .setValidation(FormApp.createTextValidation().requireWholeNumber().setHelpText('Nhập số nguyên').build());
  });
  mo_(f, 'Các câu người tham gia nói/gõ với Trợ lý An (ghi nguyên văn, mỗi câu một dòng; đánh dấu [SAI] nếu trợ lý hiểu sai)');
  mo_(f, 'Ghi chú quan sát (do dự, bấm nhầm, nhận xét bằng lời)');
  return f;
}
