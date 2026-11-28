"""Kiểm thử bộ nhận diện ý định của Trợ lý An: python kiem_thu.py"""
import json, pathlib, time
from loi import nlu, tra_loi, TrangThai
HERE = pathlib.Path(__file__).parent
tong_dung = tong = 0
for ten in ['boA', 'boB', 'boC', 'bo40']:
    bo = json.load(open(HERE.parent / 'thuc-nghiem' / 'bo-cau-thu' / f'{ten}.json', encoding='utf-8'))
    t0 = time.perf_counter()
    sai = [(u, e, nlu(u)['intent']) for u, e in bo if nlu(u)['intent'] != e]
    ms = (time.perf_counter() - t0) * 1000 / len(bo)
    print(f'{ten}: {len(bo)-len(sai)}/{len(bo)} đúng ({100*(len(bo)-len(sai))/len(bo):.1f}%), {ms:.2f} ms/câu')
    for u, e, g in sai: print(f'   ✗ "{u}"  cần: {e}  ra: {g}')
    tong_dung += len(bo) - len(sai); tong += len(bo)
print(f'TỔNG: {tong_dung}/{tong}')
# chạy thử câu trả lời
st = TrangThai()
for q in ['Hôm nay uống thuốc gì?', 'tôi uống thuốc rồi', 'huyet ap 145 tren 92', 'thuốc còn bao nhiêu', 'tôi bị đau ngực']:
    r = tra_loi(st, q); print('\n>', q, '\n', r.text, r.actions)

# ---- kiểm thử buổi (slot) – lỗi "tôi"/"tối" ----
print('\nKiểm thử buổi:')
from loi import buoi, norm
ca = [('Tôi uống thuốc rồi', None), ('toi uong thuoc roi', None), ('Tôi đã uống thuốc sáng chưa', 'Sáng'),
      ('Bác uống thuốc tối xong rồi', 'Tối'), ('uong thuoc toi roi', 'Tối'), ('tối nay uống thuốc gì', 'Tối'),
      ('toi nay uong thuoc gi', 'Tối'), ('Tôi quên uống thuốc tối qua', 'Tối'), ('thuốc trước khi ngủ', 'Tối'), ('Trưa nay uống gì', 'Trưa')]
ok = 0
for c, e in ca:
    g = buoi(norm(c), c); ok += g == e
    if g != e: print(f'   ✗ "{c}" cần {e} ra {g}')
print(f'buổi: {ok}/{len(ca)} đúng')
st = TrangThai(); r = tra_loi(st, 'Tôi uống thuốc rồi'); print('>', r.text)
assert 'Canxi' in r.text and 'Atorvastatin' not in r.text
