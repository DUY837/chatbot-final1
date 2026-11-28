"""TẠO DỮ LIỆU MÔ PHỎNG (không phải khảo sát thật) theo đúng định dạng CSV xuất từ Google Biểu mẫu.
Chỉ dùng để chạy thử quy trình phân tích. Khi có dữ liệu thật: xuất CSV từ Google Trang tính và chạy phan_tich.py trên file thật."""
import csv, random, sys, os
from cot import *

rd = random.Random(2026)
OUT = sys.argv[1] if len(sys.argv) > 1 else 'du_lieu_mo_phong'
os.makedirs(OUT, exist_ok=True)

def pick(opts, w): return rd.choices(opts, weights=w)[0]
def multi(opts, probs): return ', '.join(o for o, p in zip(opts, probs) if rd.random() < p)
def lik(mean, scale):
    v = round(rd.gauss(mean, 0.7)); v = min(5, max(1, v)); return scale[v - 1]
def ts(i): return f'27/11/2026 {8 + i // 6}:{(i * 7) % 60:02d}:00'

# ---------- Phiếu 1 ----------
n1 = 32
FEAT_MEAN = [4.6, 4.1, 4.4, 4.3, 3.9, 3.8, 3.0, 4.0, 4.5, 3.8, 4.2, 4.5]
hdr = ['Dấu thời gian', 'Mã phiếu (người phỏng vấn ghi)', DONG_Y] + [P1[k] for k in ['tuoi', 'gioi', 'song', 'noi', 'benh', 'soloai', 'solan', 'cachnho', 'quen', 'khongchac', 'khokhan', 'do', 'ghi', 'dt', 'thao', 'dung', 'go', 'khodt']] \
    + [f"{P1['luoi']} [{t}]" for t in P1_TINHNANG] + [P1['troly'], P1['xung'], P1['chiase'], P1['mongmuon']]
rows = []
for i in range(n1):
    age_i = rd.choices(range(5), weights=[22, 28, 25, 15, 10])[0]
    so = rd.choices(range(4), weights=[16, 41, 31, 12])[0]
    p_forget = [0.30, 0.50, 0.70, 0.85][so]
    quen = 0 if rd.random() > p_forget else rd.choices([1, 2, 3], weights=[55, 30, 15])[0]
    phone = 0 if age_i < 3 else rd.choices([0, 1, 2], weights=[70, 20, 10])[0]
    if age_i <= 2 and rd.random() < 0.06: phone = 1
    r = [ts(i), f'NCT{i+1:02d}', 'Tôi đồng ý tham gia', P1_OPT['tuoi'][age_i], pick(['Nam', 'Nữ'], [44, 56]),
         pick(['Một mình', 'Với vợ/chồng', 'Với con cháu'], [16, 44, 40]), pick(['Thành phố', 'Thị trấn / thị xã', 'Nông thôn'], [50, 22, 28]),
         multi(P1_OPT['benh'], [.72, .38, .44, .19, .31]) or 'Tăng huyết áp', P1_OPT['soloai'][so],
         ['1 lần', '2 lần', '3 lần', 'Từ 4 lần trở lên'][min(3, so + rd.choice([0, 0, 1]))],
         multi(P1_OPT['cachnho'], [.62, .28, .34, .19, .12]) or 'Tự nhớ', P1_OPT['quen'][quen],
         P1_OPT['khongchac'][min(2, (1 if quen else 0) + (1 if rd.random() < .25 else 0))],
         ', '.join(rd.sample(P1_OPT['khokhan'], k=rd.choice([1, 2, 3]))) if rd.random() < .9 else 'Quên giờ uống',
         multi(['Huyết áp', 'Đường huyết', 'Cân nặng'], [.69, .31, .25]) or 'Không đo',
         multi(['Không ghi lại', 'Sổ tay / giấy', 'Máy đo tự lưu', 'Điện thoại', 'Báo cho con/bác sĩ'], [.45, .30, .20, .08, .20]) or 'Không ghi lại',
         P1_OPT['dt'][phone]]
    if phone == 0:
        th = min(4, max(0, rd.choices(range(5), weights=[10, 28, 36, 18, 8])[0] - (1 if age_i >= 3 else 0)))
        r += [P1_OPT['thao'][th], multi(['Nghe gọi', 'Zalo / Messenger', 'Gọi video', 'Xem tin tức, YouTube', 'Chụp ảnh', 'Chuyển tiền / thanh toán', 'Báo thức / nhắc việc'], [.97, .81, .62, .55, .38, .19, .27]),
              pick(P1_OPT['go'], [22 + 6 * th, 42, 20, 16 - 3 * th]),
              multi(P1_OPT['khodt'], [.78, .59, .53, .41, .34, .28, .31])]
        r += [lik(m, L5_QT) for m in FEAT_MEAN]
        r += [pick(P1_OPT['troly'], [31, 41, 16, 12]), pick(P1_OPT['xung'], [38, 47, 15]), pick(P1_OPT['chiase'], [34, 53, 13])]
    else:
        r += [''] * (4 + len(FEAT_MEAN) + 3)
    r += [rd.choice(['Nhắc to, dễ bấm', 'Chữ to, không phải gõ nhiều', 'Con cái biết khi mình quên', 'Đơn giản, ít nút', ''])]
    rows.append(r)
with open(f'{OUT}/phieu1.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(hdr); w.writerows(rows)

# ---------- Phiếu 2 ----------
n2 = 16
M2 = [4.6, 3.8, 3.9, 4.7, 4.2, 4.8, 4.1]
hdr2 = ['Dấu thời gian', DONG_Y, P2['qh'], P2['song'], P2['cach'], P2['tg'], P2['lo']] + [f"{P2['luoi']} [{t}]" for t in P2_TINHNANG] + [P2['kenh']]
rows = []
for i in range(n2):
    rows.append([ts(i), 'Tôi đồng ý tham gia', pick(['Con', 'Cháu', 'Vợ/chồng'], [75, 19, 6]), pick(P2_OPT['song'], [31, 25, 38, 6]),
                 multi(['Gọi điện nhắc', 'Nhắn Zalo', 'Chia thuốc sẵn vào hộp', 'Nhờ người ở cùng nhắc', 'Không theo dõi được'], [.69, .44, .31, .25, .12]) or 'Gọi điện nhắc',
                 pick(P2_OPT['tg'], [25, 44, 19, 12]), ', '.join(rd.sample(P2_OPT['lo'], k=rd.choice([2, 3])))]
                + [lik(m, L5_QT) for m in M2] + [multi(P2_OPT['kenh'], [.31, .81, .19, .25]) or 'Zalo'])
with open(f'{OUT}/phieu2.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(hdr2); w.writerows(rows)

# ---------- Phiếu 3 ----------
hdr3 = ['Dấu thời gian', P3_MA] + [f'{SUS} [{s}]' for s in SUS_ITEMS] + [f'{PHAN} [{s}]' for s in PHAN_ITEMS] + [MUON] \
    + [f'{KQ} [{t}]' for t in TACVU] + [TG + t for t in TACVU] + [LOI + t for t in TACVU] + [CAU]
ease = [0.9, 0.4, 1.2, -0.3, 0.6, 0.1, 1.0, -0.8]  # năng lực/thoải mái của từng người (mô phỏng)
# 40 câu mẫu; đánh dấu [SAI] theo kết quả CHẠY THẬT bộ nhận diện ý định v2 trên từng câu (32/40 đúng)
utter = ["hôm nay uống thuốc gì", "tôi uống rồi", "huyết áp 140 trên 90", "gọi con gái", "thuốc còn bao nhiêu", "mấy giờ uống tiếp", "tôi bị chóng mặt", "cháu ơi tôi uống thuốc trưa rồi nhé", "cái thuốc vàng vàng là thuốc gì [SAI]", "ghi giùm cái áp 13 8 [SAI]", "nhắc tôi lát nữa", "đường huyết 7", "hôm qua tôi quên uống", "có thuốc nào sắp hết không", "gọi thằng Minh", "tức ngực quá", "bật to chữ lên [SAI]", "tối nay uống mấy viên [SAI]", "cảm ơn cháu", "hướng dẫn tôi", "đo huyết áp thấy 150 95", "mai đi khám mang theo gì", "tôi uống thuốc sáng chưa", "thuốc huyết áp còn mấy viên", "kêu bác sĩ Hòa [SAI]", "hôm nay sức khỏe sao", "ừ uống xong rồi", "ơi An [SAI]", "sao tôi hay quên thế [SAI]", "nhịp tim 80", "buổi tối có thuốc gì", "uống rồi mà nó cứ nhắc", "gọi cho con", "tôi thấy mệt", "xem lịch thuốc", "đường máu 6 phẩy 8", "chào cháu", "thuốc mỡ máu uống lúc nào [SAI]", "tôi uống canxi rồi", "ghi cân nặng 60 ký"]
rd.shuffle(utter)
rows = []
for i, e in enumerate(ease):
    sus = []
    for k in range(10):
        pos = k % 2 == 0
        base = 3.9 + 0.6 * e if pos else 2.1 - 0.6 * e
        v = min(5, max(1, round(rd.gauss(base, 0.55))))
        sus.append(L5_DY[v - 1])
    phan_m = [4.5, 4.3, 4.4, 4.0, 3.9, 3.4, 4.1, 3.8, 3.9]
    phan = [lik(m + 0.3 * e, L5_DY) for m in phan_m]
    muon = 'Có' if e > 0.5 else ('Có thể' if e > -0.5 else 'Không')
    kq, tg, loi = [], [], []
    base_t = [7, 55, 26, 120, 12, 9, 14]
    for j, t in enumerate(TACVU):
        fail = (j == 3 and e < 0) or (j == 2 and e < -0.5) or (j == 5 and i == 3)
        help_ = not fail and ((j in (1, 3) and e < 0.5) or (j == 0 and i == 7) or (j == 2 and e < 0.2))
        kq.append(KQ_OPT[2] if fail else KQ_OPT[1] if help_ else KQ_OPT[0])
        tg.append('' if fail else str(max(3, round(base_t[j] * (1 - 0.25 * e) * rd.uniform(0.8, 1.25)))))
        loi.append(str(max(0, round(rd.gauss((2.2 if j == 3 else 1.2 if j == 1 else 0.4) - 0.6 * e, 0.6)))))
    rows.append([ts(i), f'P{i+1}'] + sus + phan + [muon] + kq + tg + loi + ['\n'.join(utter[i * 5:(i + 1) * 5])])
with open(f'{OUT}/phieu3.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(hdr3); w.writerows(rows)
print('Đã tạo dữ liệu MÔ PHỎNG trong', OUT)
