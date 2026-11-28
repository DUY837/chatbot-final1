# An Tâm – Ứng dụng nhắc uống thuốc & theo dõi sức khỏe cho người cao tuổi

Bài tiểu luận học phần **Tương tác người – máy**: thiết kế giao diện ứng dụng quản lý lịch uống thuốc và theo dõi sức khỏe cho người cao tuổi, kèm **hệ thống hội thoại thông minh “Trợ lý An”** và các thực nghiệm đánh giá.

- Bản mẫu chạy trên trình duyệt: mở `prototype/index.html` (bấm đúp)
- Bản thiết kế giao diện: [`docs/Ban-thiet-ke-giao-dien-An-Tam.pdf`](docs/Ban-thiet-ke-giao-dien-An-Tam.pdf)

<p>
<img src="docs/anh/home.png" width="190"> <img src="docs/anh/reminder.png" width="190"> <img src="docs/anh/chat-demo.png" width="190"> <img src="docs/anh/chat-emerg.png" width="190">
</p>

## Cấu trúc repo

```
chatbot/        Trợ lý An bản Streamlit (Python) – hệ thống hội thoại
  app.py          giao diện chat
  loi.py          lõi: chuẩn hoá tiếng Việt, nhận diện 20 ý định, sinh câu trả lời
  kiem_thu.py     kiểm thử 135 câu + kiểm thử buổi sáng/trưa/tối
prototype/      Bản mẫu giao diện (HTML/CSS/JS, 1 file), có Trợ lý An bản web
  index.html      bản cuối (vòng 2)
  index_v1.html   bản vòng 1, giữ để so sánh
thuc-nghiem/    Thực nghiệm trên bản mẫu
  measure.py      đo tự động: tương phản, cỡ chữ, vùng chạm, số thao tác, độ chính xác NLU
  nlu_only.py     chạy riêng một bộ câu thử trên bản mẫu web
  shoot.py, shots2.py   chụp ảnh màn hình
  bo-cau-thu/     bộ câu thử có gán nhãn: boA (60), boB (20), boC (15), bo40 (40 câu mới)
  ket-qua/        kết quả đo v1, v2, dự đoán từng câu, file Excel tổng hợp
khao-sat/       Khảo sát người dùng
  AnTam-GoogleForms.gs        script tạo 3 Google Biểu mẫu
  Phieu-khao-sat-An-Tam.docx  phiếu khảo sát bản in
  phan_tich.py                phân tích câu trả lời → bảng số + 9 biểu đồ
  phan_tich_phieu1.py         phân tích mô tả Phiếu 1 cho cỡ mẫu nhỏ (từng người một)
  du-lieu-that/phieu1.csv     câu trả lời THẬT của 3 người cao tuổi (Google Biểu mẫu, 27/11/2026)
  ket-qua-that/               kết quả phân tích dữ liệu thật
  sim.py                      sinh dữ liệu MÔ PHỎNG cùng định dạng
  du-lieu-mo-phong/           phieu1–3.csv mô phỏng (phần kiểm thử Phiếu 3 dùng trong báo cáo mục 5.7.3)
  ket-qua/                    ket_qua.json + biểu đồ từ dữ liệu mô phỏng
docs/           Bản thiết kế giao diện (PDF) và ảnh minh hoạ
```

## Chạy hệ thống hội thoại (Streamlit)

```bash
cd chatbot
pip install -r requirements.txt      # Windows: py -m pip install -r requirements.txt
streamlit run app.py                 # Windows: py -m streamlit run app.py
```
Trình duyệt mở http://localhost:8501.

<img src="docs/anh/streamlit-chatbot.png" width="720">

**Kiến trúc:** câu nói (gõ có dấu/không dấu, hoặc giọng nói ở bản web) → chuẩn hoá bỏ dấu → nhận diện ý định bằng luật, luật **khẩn cấp xét trước tiên** → xử lý dữ liệu (lịch thuốc, chỉ số) → câu trả lời ngắn kèm nút hành động. Câu nằm ngoài bộ luật có thể chuyển cho mô hình ngôn ngữ (OpenAI/Gemini/Claude – tuỳ chọn, cần API key) với ràng buộc: không bao giờ khuyên đổi liều, triệu chứng nặng → gọi 115.

<img src="docs/anh/kien-truc-chatbot.png" width="720">

## Chạy lại thực nghiệm

```bash
# 1) Độ chính xác chatbot (không cần cài thêm gì)
cd chatbot && python kiem_thu.py

# 2) Đo giao diện bản mẫu (cần Playwright + Chromium)
cd thuc-nghiem
pip install -r requirements.txt && playwright install chromium
python measure.py index_v1.html      # vòng 1
python measure.py                    # vòng 2
python nlu_only.py ../prototype/index.html bo-cau-thu/bo40.json

# 3) Phân tích khảo sát
cd khao-sat
pip install -r requirements.txt
python phan_tich_phieu1.py du-lieu-that/phieu1.csv ket-qua-that   # dữ liệu thật
python phan_tich.py du-lieu-mo-phong ket-qua --mo-phong            # quy trình đầy đủ trên dữ liệu mô phỏng
```

## Kết quả chính

| Thực nghiệm | Vòng 1 | Vòng 2 | Mục tiêu |
|---|---|---|---|
| Chữ đạt tương phản AA (≥ 4,5:1), 218 đoạn chữ | 100% | 100% | 100% |
| Cỡ chữ nội dung nhỏ nhất | 14px | 16px | ≥ 16px |
| Vùng chạm nhỏ nhất (96 phần tử) | 40px | 48px | ≥ 48px |
| Số chạm để xác nhận đã uống thuốc | 1 | 1 | ≤ 1 |
| Chatbot – 95 câu thử tự viết (bộ A+B+C) | 84,2% | 100% | ≥ 90% |
| Chatbot – 40 câu mới, chưa dùng khi sửa luật | – | **80%** | ≥ 90% |

Kết quả 100% trên bộ câu tự viết là **lạc quan** (lỗi của các bộ này đã được xem khi sửa luật); 80% trên 40 câu mới phản ánh sát hơn.

## Nguồn dữ liệu – thật hay mô phỏng

| Dữ liệu | Nguồn | Trạng thái |
|---|---|---|
| Tương phản, cỡ chữ, vùng chạm, số thao tác | Đo tự động trên bản mẫu bằng `measure.py` | **Đo thật** |
| Bộ câu thử chatbot (135 câu) | Sinh viên tự viết và gán nhãn trước khi chạy | Câu tự viết; kết quả nhận diện **chạy thật** |
| Khảo sát nhu cầu – Phiếu 1 (`khao-sat/du-lieu-that/`) | 3 người cao tuổi trả lời Google Biểu mẫu | **Thật** (n = 3, chỉ phân tích mô tả) |
| Phiếu 2 (người chăm sóc) | – | Chưa có câu trả lời |
| Kiểm thử bản mẫu – Phiếu 3 (`khao-sat/du-lieu-mo-phong/phieu3.csv`) | Sinh bởi `sim.py` | **MÔ PHỎNG** – dựng sẵn quy trình phân tích, không phải người thật |

Khi có câu trả lời thật: Google Trang tính câu trả lời → mỗi tab *Tệp → Tải xuống → CSV*, đặt tên `phieu1.csv`, `phieu2.csv`, `phieu3.csv` vào một thư mục rồi chạy `python phan_tich.py <thư-mục> ket-qua` (không có `--mo-phong`).

## Khảo sát thật (n = 3) – phát hiện chính
- 3/3 người quên thuốc ít nhất một lần trong tháng; “nhắc nhở đúng giờ” là mong muốn được nêu.
- 2/3 thấy chữ trên điện thoại khó đọc.
- 3 người, 3 cách nhập chữ: nói vào máy, gõ không dấu, gõ có dấu.
- Điều chưa lường trước: 1 người dùng điện thoại bàn phím; 1 người không muốn trò chuyện với trợ lý và muốn xưng “tôi – anh/chị”; câu hỏi lưới 12 tính năng bị trả lời một mức cho mọi dòng.

## Ghi chú
- Dữ liệu bệnh nhân “bác Hùng” là dữ liệu giả lập; ứng dụng không đưa ra chỉ định y khoa.
- Ngưỡng chỉ số chỉ để tham khảo (huyết áp ≥ 140/90 mmHg; đường huyết lúc đói 4,4–7,2 mmol/L).
