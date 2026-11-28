"""PHÂN TÍCH KẾT QUẢ KHẢO SÁT – ứng dụng An Tâm
Dùng:  python phan_tich.py <thư mục có phieu1.csv, phieu2.csv, phieu3.csv> <thư mục xuất> [--mo-phong]
  - CSV lấy từ Google Trang tính câu trả lời: Tệp → Tải xuống → CSV cho từng tab, đổi tên thành phieu1/2/3.csv
  - --mo-phong: đóng dấu "DỮ LIỆU MÔ PHỎNG" lên mọi biểu đồ (dùng khi chạy với dữ liệu từ sim.py)
Kết quả: ket_qua.json (mọi con số) + các biểu đồ PNG."""
import sys, os, json, math
import pandas as pd, numpy as np
from scipy import stats
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from cot import *

SRC, OUT = sys.argv[1], sys.argv[2]
MO_PHONG = '--mo-phong' in sys.argv
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11, 'axes.spines.top': False, 'axes.spines.right': False})
TEAL, CORAL, SAND, GREY = '#0b5c58', '#c0391b', '#e9a594', '#9fb6b3'
R = {'mo_phong': MO_PHONG}

def save(fig, name):
    if MO_PHONG:
        fig.text(0.99, 0.01, 'DỮ LIỆU MÔ PHỎNG', ha='right', va='bottom', fontsize=9, color=CORAL, alpha=0.8, fontweight='bold')
    fig.tight_layout(); fig.savefig(f'{OUT}/{name}.png', dpi=200); plt.close(fig)
def has(cell, opt): return isinstance(cell, str) and opt in cell
def pct(x): return round(100 * x, 1)
def lik_num(s, scale): return s.map({v: i + 1 for i, v in enumerate(scale)})

# ================= PHIẾU 1 =================
d1 = pd.read_csv(f'{SRC}/phieu1.csv')
d1 = d1[d1[DONG_Y] == 'Tôi đồng ý tham gia']
n1 = len(d1); R['p1_n'] = n1
R['p1_tuoi'] = {o: int((d1[P1['tuoi']] == o).sum()) for o in P1_OPT['tuoi']}
R['p1_tuoi70'] = pct((d1[P1['tuoi']].isin(P1_OPT['tuoi'][2:])).mean())
R['p1_nu'] = pct((d1[P1['gioi']] == 'Nữ').mean())
R['p1_benh'] = {o: pct(d1[P1['benh']].map(lambda c: has(c, o)).mean()) for o in P1_OPT['benh']}
R['p1_soloai'] = {o: int((d1[P1['soloai']] == o).sum()) for o in P1_OPT['soloai']}
nhieu = d1[P1['soloai']].isin(P1_OPT['soloai'][2:])
R['p1_da_thuoc'] = pct(nhieu.mean())
quen = d1[P1['quen']] != 'Không lần nào'
R['p1_quen'] = pct(quen.mean())
R['p1_quen_dist'] = {o: int((d1[P1['quen']] == o).sum()) for o in P1_OPT['quen']}
R['p1_quen_it'] = pct(quen[~nhieu].mean()); R['p1_quen_nhieu'] = pct(quen[nhieu].mean())
tab = [[int((quen & nhieu).sum()), int((~quen & nhieu).sum())], [int((quen & ~nhieu).sum()), int((~quen & ~nhieu).sum())]]
R['p1_fisher_p'] = round(stats.fisher_exact(tab)[1], 3)
R['p1_khongchac'] = pct((d1[P1['khongchac']] != 'Chưa bao giờ').mean())
R['p1_khokhan'] = dict(sorted({o: pct(d1[P1['khokhan']].map(lambda c: has(c, o)).mean()) for o in P1_OPT['khokhan']}.items(), key=lambda x: -x[1]))
R['p1_khongghi'] = pct(d1[P1['ghi']].map(lambda c: has(c, 'Không ghi lại')).mean())
R['p1_dt'] = {o: int((d1[P1['dt']] == o).sum()) for o in P1_OPT['dt']}
cu = d1[d1[P1['dt']] == 'Điện thoại cảm ứng']; nc = len(cu); R['p1_n_camung'] = nc
R['p1_thao'] = {o: int((cu[P1['thao']] == o).sum()) for o in P1_OPT['thao']}
R['p1_thao_tb'] = round(cu[P1['thao']].str[0].astype(int).mean(), 2)
R['p1_go'] = {o: pct((cu[P1['go']] == o).mean()) for o in P1_OPT['go']}
R['p1_khodt'] = dict(sorted({o: pct(cu[P1['khodt']].map(lambda c: has(c, o)).mean()) for o in P1_OPT['khodt']}.items(), key=lambda x: -x[1]))
feat = []
for t in P1_TINHNANG:
    v = lik_num(cu[f"{P1['luoi']} [{t}]"], L5_QT).dropna()
    feat.append({'f': t, 'mean': round(v.mean(), 2), 'sd': round(v.std(), 2), 'top2': pct((v >= 4).mean())})
feat.sort(key=lambda x: -x['mean']); R['p1_tinhnang'] = feat
R['p1_troly'] = {o: pct((cu[P1['troly']] == o).mean()) for o in P1_OPT['troly']}
R['p1_troly_ok'] = round(R['p1_troly']['Rất muốn'] + R['p1_troly']['Có thể thử'], 1)
R['p1_xung'] = {o: pct((cu[P1['xung']] == o).mean()) for o in P1_OPT['xung']}
R['p1_chiase'] = {o: pct((cu[P1['chiase']] == o).mean()) for o in P1_OPT['chiase']}

# biểu đồ 1: quên thuốc theo số loại thuốc
fig, ax = plt.subplots(figsize=(7.5, 3.6))
grp = [('1–4 loại', ~nhieu), ('Từ 5 loại trở lên', nhieu)]
cols = [GREY, SAND, '#d86f55', CORAL]
for gi, (lab, m) in enumerate(grp):
    left = 0; tot = m.sum()
    for k, o in enumerate(P1_OPT['quen']):
        v = 100 * ((d1[P1['quen']] == o) & m).sum() / tot if tot else 0
        ax.barh(gi, v, left=left, color=cols[k], label=o if gi == 0 else None)
        if v >= 8: ax.text(left + v / 2, gi, f'{v:.0f}%', ha='center', va='center', color='white' if k else '#10201f', fontsize=10)
        left += v
    ax.text(101, gi, f'n={tot}', va='center', fontsize=10)
ax.set_yticks([0, 1], [g[0] for g in grp]); ax.set_xlim(0, 110); ax.set_xlabel('% người trả lời')
ax.set_title('Số lần quên thuốc trong 1 tháng, theo số loại thuốc đang dùng', fontsize=12, loc='left')
ax.legend(ncol=4, fontsize=9, loc='upper center', bbox_to_anchor=(0.5, -0.25), frameon=False)
save(fig, 'k1_quen_thuoc')

# biểu đồ 2: khó khăn khi dùng điện thoại
fig, ax = plt.subplots(figsize=(7.5, 3.8))
items = list(R['p1_khodt'].items())[::-1]
ax.barh([k for k, _ in items], [v for _, v in items], color=[CORAL if v >= 50 else TEAL for _, v in items])
for i, (_, v) in enumerate(items): ax.text(v + 1, i, f'{v:.0f}%', va='center', fontsize=10)
ax.set_xlim(0, 100); ax.set_xlabel(f'% người dùng điện thoại cảm ứng (n={nc})')
ax.set_title('Điều gây khó khăn khi dùng điện thoại', fontsize=12, loc='left')
save(fig, 'k2_kho_khan_dt')

# biểu đồ 3: xếp hạng tính năng
fig, ax = plt.subplots(figsize=(7.5, 5))
ff = feat[::-1]
ax.barh([f['f'] for f in ff], [f['mean'] for f in ff], xerr=[f['sd'] for f in ff], color=[TEAL if f['mean'] >= 4.2 else GREY for f in ff], ecolor='#888', capsize=2)
for i, f in enumerate(ff): ax.text(5.05, i, f"{f['mean']:.2f}".replace('.', ','), va='center', fontsize=10)
ax.set_xlim(1, 5.4); ax.set_xlabel('Điểm TB (1–5); thanh lỗi = độ lệch chuẩn')
fig.suptitle(f'Mức độ quan trọng của tính năng theo người cao tuổi (n={nc})', fontsize=12, x=0.02, ha='left')
save(fig, 'k3_tinh_nang')

# ================= PHIẾU 2 =================
d2 = pd.read_csv(f'{SRC}/phieu2.csv'); d2 = d2[d2[DONG_Y] == 'Tôi đồng ý tham gia']
n2 = len(d2); R['p2_n'] = n2
R['p2_xa'] = pct(d2[P2['song']].isin(['Khác tỉnh/thành', 'Ở nước ngoài']).mean())
R['p2_tg15'] = pct(d2[P2['tg']].isin(['15 – 30 phút', 'Trên 30 phút']).mean())
R['p2_lo'] = dict(sorted({o: pct(d2[P2['lo']].map(lambda c: has(c, o)).mean()) for o in P2_OPT['lo']}.items(), key=lambda x: -x[1]))
R['p2_kenh'] = dict(sorted({o: pct(d2[P2['kenh']].map(lambda c: has(c, o)).mean()) for o in P2_OPT['kenh']}.items(), key=lambda x: -x[1]))
f2 = []
for t in P2_TINHNANG:
    v = lik_num(d2[f"{P2['luoi']} [{t}]"], L5_QT).dropna()
    f2.append({'f': t, 'mean': round(v.mean(), 2), 'sd': round(v.std(), 2), 'top2': pct((v >= 4).mean())})
f2.sort(key=lambda x: -x['mean']); R['p2_tinhnang'] = f2

# so sánh NCT – người chăm sóc
cmp = []
for a, b, lab in CAP:
    va = lik_num(cu[f"{P1['luoi']} [{a}]"], L5_QT).dropna(); vb = lik_num(d2[f"{P2['luoi']} [{b}]"], L5_QT).dropna()
    p = stats.mannwhitneyu(va, vb, alternative='two-sided').pvalue
    cmp.append({'lab': lab, 'nct': round(va.mean(), 2), 'ncs': round(vb.mean(), 2), 'p': round(p, 3)})
R['so_sanh'] = cmp
fig, ax = plt.subplots(figsize=(7.5, 3.6))
x = np.arange(len(cmp)); w = 0.36
ax.bar(x - w / 2, [c['nct'] for c in cmp], w, color=TEAL, label=f'Người cao tuổi (n={nc})')
ax.bar(x + w / 2, [c['ncs'] for c in cmp], w, color=SAND, label=f'Người chăm sóc (n={n2})')
for i, c in enumerate(cmp):
    ax.text(i - w / 2, c['nct'] + .05, f"{c['nct']:.1f}".replace('.', ','), ha='center', fontsize=9)
    ax.text(i + w / 2, c['ncs'] + .05, f"{c['ncs']:.1f}".replace('.', ','), ha='center', fontsize=9)
    ax.text(i, 5.35, ('p < 0,001' if c['p'] < 0.001 else f"p = {c['p']:.3f}".replace('.', ',')), ha='center', fontsize=9, color='#4a5b59')
ax.set_xticks(x, [c['lab'] for c in cmp], fontsize=10); ax.set_ylim(1, 5.6); ax.set_ylabel('Điểm quan trọng TB (1–5)')
ax.set_title('So sánh mức độ quan trọng: người cao tuổi và người chăm sóc', fontsize=12, loc='left')
ax.legend(fontsize=9, frameon=False, ncol=2, loc='upper center', bbox_to_anchor=(0.5, -0.12))
save(fig, 'k4_so_sanh')

# ================= PHIẾU 3 =================
d3 = pd.read_csv(f'{SRC}/phieu3.csv'); n3 = len(d3); R['p3_n'] = n3
S = pd.DataFrame({k + 1: lik_num(d3[f'{SUS} [{s}]'], L5_DY) for k, s in enumerate(SUS_ITEMS)})
sus = ((S[[1, 3, 5, 7, 9]] - 1).sum(axis=1) + (5 - S[[2, 4, 6, 8, 10]]).sum(axis=1)) * 2.5
ids = d3[P3_MA].tolist()
R['sus'] = dict(zip(ids, [float(x) for x in sus]))
m, sd = sus.mean(), sus.std(ddof=1); se = sd / math.sqrt(n3); tcrit = stats.t.ppf(0.975, n3 - 1)
R['sus_mean'] = round(m, 1); R['sus_sd'] = round(sd, 1); R['sus_ci'] = [round(m - tcrit * se, 1), round(m + tcrit * se, 1)]
R['sus_min'] = float(sus.min()); R['sus_max'] = float(sus.max())
tt = stats.ttest_1samp(sus, 68); R['sus_t'] = round(float(tt.statistic), 2); R['sus_p'] = round(float(tt.pvalue), 3)
R['sus_tren68'] = int((sus >= 68).sum())
grade = lambda s: 'Tốt' if s >= 80.3 else 'Trên trung bình' if s >= 68 else 'Dưới trung bình' if s >= 51 else 'Kém'
R['sus_grade'] = grade(m)
fig, ax = plt.subplots(figsize=(7.5, 3.4))
ax.bar(ids, sus, color=[TEAL if s >= 68 else CORAL for s in sus])
for i, s in enumerate(sus): ax.text(i, s + 1.5, f'{s:g}'.replace('.', ','), ha='center', fontsize=9)
ax.axhline(68, color='#555', ls='--', lw=1, label='Mức trung bình chuẩn = 68')
ax.axhline(m, color=TEAL, lw=1.5, label=f'Trung bình mẫu = {m:.1f}'.replace('.', ','))
ax.legend(fontsize=9, frameon=False, ncol=2, loc='upper center', bbox_to_anchor=(0.5, -0.1)); ax.set_ylim(0, 105); ax.set_ylabel('Điểm SUS (0–100)')
ax.set_title(f'Điểm SUS của từng người tham gia (n={n3})', fontsize=12, loc='left')
save(fig, 'k5_sus')

task = []
for t in TACVU:
    k = d3[f'{KQ} [{t}]']; tg = pd.to_numeric(d3[TG + t], errors='coerce'); er = pd.to_numeric(d3[LOI + t], errors='coerce')
    task.append({'t': t, 'ok': int((k != KQ_OPT[2]).sum()), 'help': int((k == KQ_OPT[1]).sum()), 'fail': int((k == KQ_OPT[2]).sum()),
                 'tg_mean': round(tg.mean(), 1), 'tg_med': round(tg.median(), 1), 'loi': round(er.mean(), 2)})
R['task'] = task
okall = sum(x['ok'] for x in task); R['task_rate'] = pct(okall / (n3 * len(TACVU)))
R['task_rate_nohelp'] = pct(sum(x['ok'] - x['help'] for x in task) / (n3 * len(TACVU)))
fig, ax = plt.subplots(figsize=(7.5, 3.8))
lab = [x['t'].split('. ')[0] for x in task]
a = np.array([x['ok'] - x['help'] for x in task]); b = np.array([x['help'] for x in task]); c = np.array([x['fail'] for x in task])
ax.bar(lab, a, color=TEAL, label='Hoàn thành, không cần giúp'); ax.bar(lab, b, bottom=a, color=SAND, label='Hoàn thành, cần gợi ý')
ax.bar(lab, c, bottom=a + b, color=CORAL, label='Không hoàn thành')
ax.set_ylim(0, n3 + 0.5); ax.set_ylabel('Số người'); ax.legend(fontsize=9, frameon=False, ncol=3, loc='upper center', bbox_to_anchor=(0.5, -0.12))
ax.set_title(f'Kết quả thực hiện 7 tác vụ (n={n3})', fontsize=12, loc='left')
save(fig, 'k6_tac_vu')

ta = pd.to_numeric(d3[TG + TACVU[1]], errors='coerce'); tb = pd.to_numeric(d3[TG + TACVU[2]], errors='coerce')
both = ta.notna() & tb.notna()
R['t2_n'] = int(both.sum()); R['t2a_med'] = float(ta[both].median()); R['t2b_med'] = float(tb[both].median())
R['t2_giam'] = pct(1 - tb[both].median() / ta[both].median())
w = stats.wilcoxon(ta[both], tb[both]); R['t2_p'] = round(float(w.pvalue), 3); R['t2_nhanh_hon'] = int((tb[both] < ta[both]).sum())
fig, ax = plt.subplots(figsize=(6.5, 3.6))
for i in np.where(both)[0]:
    ax.plot([0, 1], [ta.iloc[i], tb.iloc[i]], color=GREY, marker='o', ms=5)
    ax.text(1.04, tb.iloc[i], ids[i], fontsize=8, va='center')
ax.plot([0, 1], [ta[both].median(), tb[both].median()], color=CORAL, lw=3, marker='D', ms=8, label='Trung vị')
ax.set_xticks([0, 1], ['T2a – Biểu mẫu', 'T2b – Trợ lý An']); ax.set_xlim(-0.3, 1.3); ax.set_ylabel('Thời gian (giây)')
ax.set_title('Ghi huyết áp: biểu mẫu so với trợ lý (từng người)', fontsize=12, loc='left'); ax.legend(frameon=False, fontsize=9)
save(fig, 'k7_t2')

phan = []
for s in PHAN_ITEMS:
    v = lik_num(d3[f'{PHAN} [{s}]'], L5_DY); phan.append({'f': s, 'mean': round(v.mean(), 2), 'agree': pct((v >= 4).mean())})
R['phan'] = phan
fig, ax = plt.subplots(figsize=(7.5, 4.2))
pp = sorted(phan, key=lambda x: x['mean'])
ax.barh([p['f'] for p in pp], [p['mean'] for p in pp], color=[CORAL if p['mean'] < 3.8 else TEAL for p in pp])
for i, p in enumerate(pp): ax.text(p['mean'] + .04, i, f"{p['mean']:.2f}".replace('.', ',') + f"  ({p['agree']:.0f}% đồng ý)", va='center', fontsize=9)
ax.set_xlim(1, 6.6); ax.set_xlabel('Điểm đồng ý TB (1–5)')
ax.set_title('Đánh giá từng thành phần giao diện', fontsize=12, loc='left')
save(fig, 'k8_thanh_phan')
R['muon'] = {o: int((d3[MUON] == o).sum()) for o in ['Có', 'Có thể', 'Không']}

lines = [l for c in d3[CAU].dropna() for l in str(c).splitlines() if l.strip()]
sai = [l for l in lines if '[SAI]' in l]
R['cau_n'] = len(lines); R['cau_sai'] = len(sai); R['cau_acc'] = pct(1 - len(sai) / len(lines)) if lines else None
R['cau_sai_vd'] = [l.replace('[SAI]', '').strip() for l in sai]
fig, ax = plt.subplots(figsize=(7.5, 3.2))
labs = ['Bộ câu tự viết\n(v1, 95 câu)', 'Bộ câu tự viết\n(v2, 95 câu)', (f'Câu mới, chưa dùng khi\nsửa luật (v2, {len(lines)} câu)' if MO_PHONG else f'Câu nói thật của NCT\n(v2, {len(lines)} câu)')]
vals = [84.2, 100.0, R['cau_acc']]
ax.bar(labs, vals, color=[SAND, TEAL, CORAL])
for i, v in enumerate(vals): ax.text(i, v + 1.5, f'{v:.1f}%'.replace('.', ','), ha='center', fontsize=10)
ax.axhline(90, color='#555', ls='--', lw=1); ax.text(2.45, 91, 'Mục tiêu 90%', ha='right', fontsize=9, color='#555')
ax.set_ylim(0, 110); ax.set_ylabel('% câu hiểu đúng')
ax.set_title('Độ chính xác của Trợ lý An trên các bộ câu khác nhau', fontsize=12, loc='left')
save(fig, 'k9_chatbot')

json.dump(R, open(f'{OUT}/ket_qua.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(R, ensure_ascii=False, indent=1)[:6000])
