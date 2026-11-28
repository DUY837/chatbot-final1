"""PHÂN TÍCH DỮ LIỆU THẬT – Phiếu 1 (người cao tuổi), cỡ mẫu nhỏ.
Dùng:  python phan_tich_phieu1.py du_lieu_that/phieu1.csv ket_qua_that
Với vài người trả lời, script chỉ thống kê mô tả (đếm n/N), không kiểm định thống kê;
mỗi người được trình bày như một trường hợp (R1, R2, …)."""
import sys, os, json
import pandas as pd, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from cot import P1, P1_TINHNANG, P1_OPT, L5_QT, DONG_Y

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
LO_NGAI = 'Ông/bà có lo ngại gì khi dùng ứng dụng như vậy không?'
d = pd.read_csv(SRC)
d = d[d[DONG_Y] == 'Tôi đồng ý tham gia'].reset_index(drop=True)
N = len(d); ids = [f'R{i+1}' for i in range(N)]
has = lambda c, o: isinstance(c, str) and o in c
cnt = lambda col, o: int(d[col].map(lambda c: has(c, o)).sum())
R = {'n': N, 'ngay': sorted({str(t).split(' ')[0] for t in d['Dấu thời gian']})}

# hồ sơ từng người
ho_so = []
for i, r in d.iterrows():
    g = lambda k: r[P1[k]] if isinstance(r[P1[k]], str) else '—'
    ho_so.append(dict(id=ids[i], tuoi=g('tuoi'), gioi=g('gioi'), benh=g('benh'), soloai=g('soloai'), solan=g('solan'),
                      cachnho=g('cachnho'), quen=g('quen'), khongchac=g('khongchac'), khokhan=g('khokhan'),
                      dt=g('dt'), thao=g('thao'), go=g('go'), khodt=g('khodt'), troly=g('troly'), xung=g('xung'),
                      chiase=g('chiase'), mongmuon=g('mongmuon'), longai=r.get(LO_NGAI) if isinstance(r.get(LO_NGAI), str) else '—'))
R['ho_so'] = ho_so

# đếm các ý chính (n/N)
R['quen_it_nhat_1'] = int((d[P1['quen']] != 'Không lần nào').sum())
R['khong_chac'] = int((d[P1['khongchac']] != 'Chưa bao giờ').sum())
R['khokhan'] = {o: cnt(P1['khokhan'], o) for o in P1_OPT['khokhan'] if cnt(P1['khokhan'], o)}
R['khodt'] = {o: cnt(P1['khodt'], o) for o in P1_OPT['khodt'] if cnt(P1['khodt'], o)}
R['go'] = {o: int((d[P1['go']] == o).sum()) for o in P1_OPT['go'] if (d[P1['go']] == o).sum()}
R['camung'] = int((d[P1['dt']] == 'Điện thoại cảm ứng').sum())

# lưới tầm quan trọng: theo từng người (người không dùng cảm ứng được biểu mẫu chuyển qua phần này)
M = pd.DataFrame({ids[i]: [L5_QT.index(v) + 1 if isinstance(v, str) else np.nan for v in d.loc[i, [f"{P1['luoi']} [{t}]" for t in P1_TINHNANG]]] for i in range(N)}, index=P1_TINHNANG)
R['luoi'] = {k: [None if pd.isna(x) else int(x) for x in v] for k, v in M.items()}
R['luoi_bo_qua'] = [k for k in ids if M[k].isna().all()]
R['luoi_mot_muc'] = [k for k in ids if M[k].notna().any() and M[k].nunique() == 1]  # chọn cùng một mức cho mọi dòng

fig, ax = plt.subplots(figsize=(7.5, 5.2))
Mv = M.values.astype(float)
cmap = plt.get_cmap('BuGn').copy(); cmap.set_bad('#eeeeee')
ax.imshow(np.ma.masked_invalid(Mv), cmap=cmap, vmin=1, vmax=5, aspect='auto')
for (yy, xx), v in np.ndenumerate(Mv):
    ax.text(xx, yy, '—' if np.isnan(v) else L5_QT[int(v) - 1], ha='center', va='center', fontsize=8.5, color='white' if (not np.isnan(v) and v >= 4) else '#10201f')
ax.set_xticks(range(N), [f'{k}\n({h["tuoi"]}, {h["gioi"]})' for k, h in zip(ids, ho_so)], fontsize=9)
ax.set_yticks(range(len(P1_TINHNANG)), P1_TINHNANG, fontsize=9)
ax.set_title(f'Mức độ quan trọng của tính năng theo từng người (dữ liệu thật, n = {N})', fontsize=11, loc='left')
for s in ax.spines.values(): s.set_visible(False)
fig.tight_layout(); fig.savefig(f'{OUT}/k_that_tinh_nang.png', dpi=200); plt.close(fig)

json.dump(R, open(f'{OUT}/ket_qua_phieu1.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in R.items() if k != 'ho_so'}, ensure_ascii=False, indent=1))
