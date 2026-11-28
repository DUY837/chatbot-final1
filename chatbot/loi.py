"""Lõi của Trợ lý An: dữ liệu mẫu, chuẩn hoá tiếng Việt, nhận diện ý định (NLU) và sinh câu trả lời.
Không phụ thuộc Streamlit, nên kiểm thử được riêng (xem kiem_thu.py).
Bộ luật giống hệt bản mẫu web (index.html)."""
import re
import unicodedata
from copy import deepcopy
from dataclasses import dataclass, field

GIO_HIEN_TAI = '11:50'  # đồng hồ cố định để trình diễn, giống bản mẫu web

THUOC_MAU = [
    dict(id='aml', name='Amlodipin', dose='5mg', qty=1, purpose='Hạ huyết áp', times=['07:00'], stock=18, note='Uống buổi sáng, trước hoặc sau ăn đều được'),
    dict(id='met', name='Metformin', dose='500mg', qty=1, purpose='Kiểm soát đường huyết', times=['07:00', '19:00'], stock=5, note='Uống ngay sau bữa ăn'),
    dict(id='cal', name='Canxi + D3', dose='', qty=1, purpose='Bổ sung canxi cho xương', times=['12:00'], stock=40, note='Uống sau bữa trưa'),
    dict(id='ato', name='Atorvastatin', dose='10mg', qty=1, purpose='Giảm mỡ máu', times=['21:00'], stock=26, note='Uống trước khi ngủ'),
]
DANH_BA = [dict(n='Lan', r='Con gái', p='0912 345 678'), dict(n='Minh', r='Con trai', p='0987 654 321'),
           dict(n='BS Hòa', r='Bác sĩ gia đình', p='0243 888 999'), dict(n='115', r='Cấp cứu', p='115')]
NGAY = ['T7', 'CN', 'T2', 'T3', 'T4', 'T5', 'Hôm nay']


@dataclass
class TrangThai:
    meds: list = field(default_factory=lambda: deepcopy(THUOC_MAU))
    doses: list = field(default_factory=list)
    bp: list = field(default_factory=lambda: [[138, 86], [142, 88], [135, 84], [131, 82], [139, 87], [128, 80], [132, 84]])
    glu: list = field(default_factory=lambda: [7.1, 6.9, 7.4, 6.6, 6.8, 7.0, 6.8])
    hr: list = field(default_factory=lambda: [74, 78, 72, 76, 75, 73, 76])
    w: list = field(default_factory=lambda: [62.4, 62.3, 62.5, 62.2, 62.1, 62.2, 62.0])
    hoan_tac: list = field(default_factory=list)  # các liều vừa ghi, để Hoàn tác

    def __post_init__(self):
        if not self.doses:
            for m in self.meds:
                for t in m['times']:
                    taken = t < '10:00'
                    self.doses.append(dict(id=m['id'] + t, med=m['id'], time=t, st='taken' if taken else 'wait', at='07:12' if taken else ''))
            self.doses.sort(key=lambda d: d['time'])

    def med(self, mid):
        return next(m for m in self.meds if m['id'] == mid)


# ---------- chuẩn hoá ----------
def norm(s: str) -> str:
    s = unicodedata.normalize('NFD', s.lower())
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn').replace('đ', 'd')
    s = re.sub(r'[^a-z0-9_\s/.,?]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


def buoi(t, raw=''):
    """Buổi trong câu. Bỏ dấu thì "tôi" (đại từ) và "tối" (buổi) giống nhau, nên:
    câu có dấu -> xét chữ "tối"; câu không dấu -> chỉ coi "toi" là buổi tối khi đi kèm từ chỉ thời gian."""
    if re.search(r'\bsang\b', t): return 'Sáng'
    if re.search(r'\btrua\b|\bchieu\b', t): return 'Trưa'
    co_dau = raw != norm_nhe(raw)
    if co_dau:
        if re.search(r'tối|đêm|trước (khi )?ngủ', raw.lower()): return 'Tối'
    elif re.search(r'buoi toi|toi nay|toi qua|toi mai|ban toi|thuoc toi|lieu toi|cu toi|uong toi|\bdem\b|truoc (khi )?ngu', t):
        return 'Tối'
    return None


def norm_nhe(s):
    """Chỉ bỏ dấu, giữ nguyên chữ hoa/thường – để biết câu gốc có dấu hay không."""
    s = unicodedata.normalize('NFD', s)
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn').replace('đ', 'd').replace('Đ', 'D')


def slot_of(time):
    return 'Sáng' if time < '11:00' else 'Trưa' if time < '16:00' else 'Tối'


S = re.search  # viết gọn


# ---------- nhận diện ý định ----------
def nlu(raw: str, meds=THUOC_MAU) -> dict:
    t = norm(raw)
    num = re.findall(r'\d+(?:[.,]\d+)?', t)
    if S(r'dau (o )?nguc|tuc nguc|kho tho|ngat|bat tinh|meo mieng|liet|te (nua|mot ben)|cap cuu|\b115\b|nguy kich|dot quy', t):
        return {'intent': 'emergency'}
    if S(r'(goi|lien lac|nhan tin|bao)( cho| cuoc)? .*(con|chau|lan|minh|bac si|nguoi nha|vo|chong)', t):
        who = 0 if S(r'lan|con gai', t) else 1 if S(r'minh|con trai', t) else 2 if S(r'bac si', t) else 0
        return {'intent': 'call', 'who': who}
    bpm = S(r'(\d{2,3})\s*(?:/|tren|-|\s)\s*(\d{2,3})', t)
    if S(r'huyet ap|\bha\b', t) and bpm:
        return {'intent': 'record_bp', 's': int(bpm.group(1)), 'd': int(bpm.group(2))}
    if S(r'(ghi|do|nhap|luu) (lai )?huyet ap|huyet ap$', t) and not S(r'thuoc|tuan|the nao|ra sao', t):
        return {'intent': 'ask_measure'}
    if S(r'duong huyet|duong mau|\bduong\b|tieu duong', t) and num:
        return {'intent': 'record_glu', 'v': float(num[0].replace(',', '.'))}
    if S(r'nhip tim|\bmach\b|tim dap', t) and num:
        return {'intent': 'record_hr', 'v': int(float(num[0].replace(',', '.')))}
    if S(r'can nang|\bkg\b|\bky\b|\bcan\b', t) and num:
        return {'intent': 'record_w', 'v': float(num[0].replace(',', '.'))}
    if S(r'chong mat|dau dau|hoa mat|buon non|non |run tay|met moi|\bmet\b|kho chiu|kho ngu|ngu khong (ngon|duoc)|va mo hoi|\bsot\b|dau bung|mat ngu|ngua|phat ban', t):
        return {'intent': 'symptom'}
    if S(r'quen|bo lo|lo (mat )?(lieu|cu|uong)|chua kip uong', t):
        return {'intent': 'missed', 'b': buoi(t, raw)}
    if S(r'nhac (lai|sau|toi|minh)|de (lat|sau)|hoan|(\d+) phut nua', t):
        return {'intent': 'snooze'}
    if S(r'(toi|den|da den) gio uong|bao lau nua|(lieu|lan|cu|thuoc) (tiep|ke tiep|ke)|uong.*(tiep|ke tiep)|may gio|khi nao|bao gio|sap (toi|phai) uong|sap toi', t) and S(r'uong|thuoc|lieu|cu', t):
        return {'intent': 'next'}
    if S(r'uong.*chua( nhi| ha| a)?\s*\??$|uong chua|co uong.*khong\s*\??$', t):
        return {'intent': 'check', 'b': buoi(t, raw)}
    if S(r'(da|vua|moi) uong|uong (roi|xong|het)|uong thuoc (roi|xong)|uong .*(xong|roi)( nhe| a| nha| chau)*\s*$|xong thuoc', t):
        return {'intent': 'mark_taken', 'b': buoi(t, raw)}
    if S(r'con bao nhieu|con may|het thuoc|sap het|mua (them )?thuoc|con du', t):
        return {'intent': 'stock'}
    mm = next((m for m in meds if norm(m['name']).split(' ')[0] in t), None)
    if mm and S(r'(de )?lam gi|tri|chua|cong dung|tac dung|la thuoc gi|cua benh gi', t):
        return {'intent': 'med_info', 'med': mm['id']}
    if S(r'uong (thuoc )?gi|uong nhung|lich (uong|thuoc)|thuoc gi|thuoc nao|danh sach thuoc|hom nay.*thuoc|ngay mai.*thuoc|(xem|cho xem).*thuoc|thuoc (buoi )?(sang|trua|chieu|toi)$', t):
        return {'intent': 'schedule', 'b': buoi(t, raw)}
    if S(r'suc khoe|chi so|tinh hinh|tuan (nay|qua)|dao nay|ket qua|on khong|the nao|ra sao', t) and not S(r'thoi tiet', t):
        return {'intent': 'summary'}
    if S(r'lam duoc gi|giup (gi|duoc)|huong dan|biet lam gi|cach dung|su dung|khong biet dung|dung the nao', t):
        return {'intent': 'help'}
    if S(r'^(chao|xin chao|alo|hello|hi)\b|^(chau|an) oi', t):
        return {'intent': 'greet'}
    if S(r'cam on|tot qua|hay qua|ok\b|duoc roi', t):
        return {'intent': 'thanks'}
    return {'intent': 'fallback'}


# ---------- phân loại chỉ số (ngưỡng tham khảo) ----------
def cls_bp(s, d):
    if s >= 180 or d >= 120: return 'Rất cao – gọi bác sĩ', 'red'
    if s >= 140 or d >= 90: return 'Cao hơn mục tiêu', 'warn'
    if s < 90 or d < 60: return 'Thấp', 'warn'
    if s >= 120 or d >= 80: return 'Hơi cao', 'warn'
    return 'Bình thường', 'ok'

def cls_glu(v):
    if v < 3.9: return 'Thấp – ăn nhẹ ngay', 'red'
    if v > 13.9: return 'Rất cao – gọi bác sĩ', 'red'
    if v > 7.2: return 'Cao hơn mục tiêu', 'warn'
    return 'Trong mục tiêu', 'ok'

def cls_hr(v):
    if v < 50 or v > 120: return 'Bất thường', 'red'
    if v > 100: return 'Hơi nhanh', 'warn'
    return 'Bình thường', 'ok'

def vn(x):
    return str(x).replace('.', ',')


# ---------- thao tác trên dữ liệu ----------
def qty_txt(m):
    return f"{m['qty']} viên" + (f" · {m['dose']}" if m['dose'] else '')

def ghi_da_uong(st: TrangThai, dose_ids):
    st.hoan_tac = []
    for did in dose_ids:
        d = next(x for x in st.doses if x['id'] == did)
        st.hoan_tac.append((did, d['st'], d['at']))
        d['st'], d['at'] = 'taken', GIO_HIEN_TAI
        m = st.med(d['med']); m['stock'] = max(0, m['stock'] - m['qty'])

def hoan_tac(st: TrangThai):
    for did, s0, a0 in st.hoan_tac:
        d = next(x for x in st.doses if x['id'] == did)
        d['st'], d['at'] = s0, a0
        m = st.med(d['med']); m['stock'] += m['qty']
    n = len(st.hoan_tac); st.hoan_tac = []
    return n

def lieu_tiep(st):
    return next((d for d in st.doses if d['st'] not in ('taken', 'skip')), None)

def ds_lieu(st, ds):
    lab = {'taken': 'đã uống', 'skip': 'đã bỏ qua'}
    return '\n'.join(f"- **{d['time']}** – {st.med(d['med'])['name']} {qty_txt(st.med(d['med']))} ({lab.get(d['st'], 'chưa uống')})" for d in ds)

def them_chi_so(st, key, vals):
    arr = getattr(st, key)
    arr.append(vals if key == 'bp' else vals[0])
    if len(arr) > 7: arr.pop(0)


# ---------- sinh câu trả lời ----------
@dataclass
class TraLoi:
    text: str
    actions: list = field(default_factory=list)  # [(nhãn, lệnh)] lệnh: call:i | undo | chart:bp | chart:glu
    chart: str = None                            # 'bp' | 'glu' để vẽ biểu đồ ngay trong tin nhắn
    intent: str = ''


def tra_loi(st: TrangThai, raw: str) -> TraLoi:
    r = nlu(raw, st.meds); it = r['intent']; n = lieu_tiep(st)
    if it == 'emergency':
        return TraLoi('Bác ơi, đây có thể là dấu hiệu **khẩn cấp**. Bác hãy gọi cấp cứu **115** ngay, ngồi nghỉ, không tự đi lại một mình. Cháu báo cho chị Lan luôn nhé.',
                      [('📞 Gọi 115', 'call:3'), ('📞 Gọi chị Lan', 'call:0')], intent=it)
    if it == 'call':
        c = DANH_BA[r['who']]
        return TraLoi(f"Cháu gọi cho **{c['n']}** ({c['r']}) giúp bác nhé.", [(f"📞 Gọi {c['n']}", f"call:{r['who']}")], intent=it)
    if it == 'record_bp':
        them_chi_so(st, 'bp', [r['s'], r['d']]); s, c = cls_bp(r['s'], r['d'])
        extra = ' Bác nghỉ ngơi và gọi bác sĩ ngay nhé.' if c == 'red' else ' Bác ngồi nghỉ 5 phút rồi đo lại cho chắc ạ.' if c == 'warn' else ' Tốt lắm ạ!'
        return TraLoi(f"Cháu đã ghi huyết áp **{r['s']}/{r['d']} mmHg** – {s.lower()}.{extra}",
                      [('📞 Gọi BS Hòa', 'call:2')] if c == 'red' else [], chart='bp', intent=it)
    if it == 'record_glu':
        them_chi_so(st, 'glu', [r['v']]); s, _ = cls_glu(r['v'])
        return TraLoi(f"Cháu đã ghi đường huyết **{vn(r['v'])} mmol/L** – {s.lower()}.", chart='glu', intent=it)
    if it == 'record_hr':
        them_chi_so(st, 'hr', [r['v']]); s, _ = cls_hr(r['v'])
        return TraLoi(f"Cháu đã ghi nhịp tim **{r['v']} lần/phút** – {s.lower()}.", intent=it)
    if it == 'record_w':
        them_chi_so(st, 'w', [r['v']])
        return TraLoi(f"Cháu đã ghi cân nặng **{vn(r['v'])} kg**.", intent=it)
    if it == 'ask_measure':
        return TraLoi('Bác đọc giúp cháu 2 số trên máy đo nhé, ví dụ: *“huyết áp 130 trên 80”*.', intent=it)
    if it == 'symptom':
        return TraLoi('Cháu rất tiếc bác thấy không khỏe. Bác ngồi nghỉ, uống chút nước. Nếu bác **đau ngực, khó thở hay yếu tay chân** thì gọi 115 ngay. Bác có muốn đo huyết áp hoặc gọi bác sĩ không ạ?',
                      [('📞 Gọi BS Hòa', 'call:2')], intent=it)
    if it == 'missed':
        return TraLoi('Không sao đâu bác. Bác **đừng uống gấp đôi** để bù nhé. Nếu đã gần tới lần uống sau thì bỏ qua lần đã quên; nếu chưa chắc, bác hỏi dược sĩ hoặc BS Hòa ạ.',
                      [('📞 Gọi BS Hòa', 'call:2')], intent=it)
    if it == 'snooze':
        return TraLoi('Vâng, **10 phút nữa** cháu nhắc lại bác nhé.', intent=it)
    if it == 'check':
        ds = [d for d in st.doses if not r['b'] or slot_of(d['time']) == r['b']]
        left = [d for d in ds if d['st'] != 'taken']
        b = f" buổi {r['b'].lower()}" if r['b'] else ' hôm nay'
        return TraLoi(f"Bác còn **{len(left)} lần** chưa uống{b}:\n{ds_lieu(st, left)}" if left else f"Bác đã uống đủ thuốc{b} rồi ạ. 👍", intent=it)
    if it == 'mark_taken':
        if r['b']:
            ds = [d for d in st.doses if slot_of(d['time']) == r['b'] and d['st'] != 'taken']
        else:
            ds = [d for d in st.doses if d['st'] not in ('taken', 'skip') and d['time'] <= '12:59']
        if not ds:
            nxt = f"{n['time']} – {st.med(n['med'])['name']}" if n else 'ngày mai'
            return TraLoi(f"Thuốc buổi {r['b'].lower()} bác đã ghi rồi ạ." if r['b'] else f'Hiện chưa có lần uống nào cần ghi ạ. Lần tiếp theo là {nxt}.', intent=it)
        ghi_da_uong(st, [d['id'] for d in ds])
        return TraLoi(f"Cháu đã ghi bác uống: **{', '.join(st.med(d['med'])['name'] for d in ds)}** lúc {GIO_HIEN_TAI}. Giỏi quá ạ!", [('↩️ Hoàn tác', 'undo')], intent=it)
    if it == 'stock':
        low = [m for m in st.meds if m['stock'] <= 7]
        txt = '\n'.join(f"- {m['name']}: còn **{m['stock']} viên**" for m in st.meds)
        if low: txt += f"\n\n⚠️ **{', '.join(m['name'] for m in low)}** sắp hết, bác nhờ con mua thêm nhé."
        return TraLoi(txt, [('📞 Nhắn chị Lan', 'call:0')] if low else [], intent=it)
    if it == 'next':
        if not n: return TraLoi('Hôm nay bác đã uống đủ thuốc rồi ạ.', intent=it)
        m = st.med(n['med'])
        return TraLoi(f"Lần tiếp theo là **{n['time']}**: {m['name']} {qty_txt(m)}. {m['note']}.", intent=it)
    if it == 'med_info':
        m = st.med(r['med'])
        return TraLoi(f"**{m['name']} {m['dose']}**: theo đơn ghi là *“{m['purpose'].lower()}”*. Bác uống {qty_txt(m)} lúc {', '.join(m['times'])}. {m['note']}. Muốn biết thêm, bác hỏi BS Hòa nhé.", intent=it)
    if it == 'schedule':
        ds = [d for d in st.doses if not r['b'] or slot_of(d['time']) == r['b']]
        return TraLoi(f"Lịch thuốc {'buổi ' + r['b'].lower() if r['b'] else 'hôm nay'} của bác:\n{ds_lieu(st, ds)}", intent=it)
    if it == 'summary':
        hi = sum(1 for v in st.bp if v[0] >= 140); tk = sum(1 for d in st.doses if d['st'] == 'taken')
        return TraLoi(f"Tuần này huyết áp của bác có **{hi}/{len(st.bp)} ngày** cao hơn 140. Lần đo gần nhất **{st.bp[-1][0]}/{st.bp[-1][1]}**. Đường huyết gần nhất **{vn(st.glu[-1])} mmol/L**. Hôm nay bác đã uống **{tk}/{len(st.doses)}** lần thuốc.", chart='bp', intent=it)
    if it == 'help':
        return TraLoi('Cháu giúp được bác:\n- xem **lịch thuốc**, ghi **“đã uống”**\n- ghi **huyết áp, đường huyết**, nhịp tim, cân nặng\n- báo khi **thuốc sắp hết**\n- **gọi người thân**, gọi cấp cứu\n\nBác cứ nói tự nhiên như nói với cháu là được ạ, gõ không dấu cũng được.', intent=it)
    if it == 'greet':
        return TraLoi('Cháu chào bác Hùng ạ! Hôm nay bác thấy trong người thế nào?', intent=it)
    if it == 'thanks':
        return TraLoi('Dạ không có gì ạ. Bác cần gì cứ gọi cháu nhé!', intent=it)
    return TraLoi('', intent='fallback')


GOI_Y = 'Cháu chưa hiểu ý bác lắm. Bác thử nói: *“hôm nay uống thuốc gì”*, *“tôi uống thuốc rồi”* hoặc *“huyết áp 130 trên 80”* nhé.'


def ngu_canh_ai(st: TrangThai) -> str:
    """Dữ liệu đưa cho mô hình ngôn ngữ khi câu hỏi nằm ngoài bộ luật."""
    meds = '; '.join(f"{m['name']} {m['dose']} ({m['purpose']}) lúc {','.join(m['times'])}" for m in st.meds)
    hom_nay = '; '.join(f"{d['time']} {st.med(d['med'])['name']} – {'đã uống' if d['st'] == 'taken' else 'chưa uống'}" for d in st.doses)
    return (f"Hồ sơ: bác Hùng, 72 tuổi, tăng huyết áp, tiểu đường type 2. Thuốc: {meds}. Hôm nay: {hom_nay}. "
            f"Huyết áp 7 ngày: {', '.join(f'{a}/{b}' for a, b in st.bp)}.")

LOI_DAN_AI = ('Bạn là "An", trợ lý trong ứng dụng nhắc thuốc cho người cao tuổi Việt Nam. Xưng "cháu", gọi người dùng là "bác". '
              'Trả lời tiếng Việt, tối đa 3 câu ngắn, từ ngữ đơn giản. Tuyệt đối không khuyên đổi liều, ngừng hay thêm thuốc; '
              'với triệu chứng nặng (đau ngực, khó thở, yếu liệt) bảo gọi 115; câu hỏi chuyên môn thì khuyên hỏi bác sĩ/dược sĩ. '
              'Chỉ dùng dữ liệu được cung cấp, không bịa.')
