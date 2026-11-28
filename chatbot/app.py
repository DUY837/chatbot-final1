"""Trợ lý An – chatbot nhắc thuốc & theo dõi sức khỏe cho người cao tuổi (Streamlit)
Chạy:  pip install -r requirements.txt   rồi   streamlit run app.py
"""
import html
import json
import os

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from loi import (DANH_BA, GOI_Y, GIO_HIEN_TAI, LOI_DAN_AI, NGAY, TrangThai, cls_bp, cls_glu, ghi_da_uong,
                 hoan_tac, ngu_canh_ai, qty_txt, tra_loi, vn)

st.set_page_config(page_title='Trợ lý An', page_icon='💊', layout='wide')

# ---------------- trạng thái phiên ----------------
ss = st.session_state
if 'tt' not in ss:
    ss.tt = TrangThai()
    ss.msgs = [dict(role='assistant', text='Cháu chào bác Hùng! Cháu là **An**. Bác cần xem lịch thuốc, ghi chỉ số hay gọi người thân thì cứ nói với cháu ạ. Gõ không dấu cũng được nhé.')]
    ss.cho_xu_ly = None
tt: TrangThai = ss.tt

# ---------------- thanh bên ----------------
o_du_lieu = st.sidebar.container()  # lịch thuốc + chỉ số, điền SAU khi xử lý câu hỏi để luôn mới nhất
with st.sidebar:
    st.markdown('### ⚙️ Hiển thị')
    co_chu = st.radio('Cỡ chữ', ['Vừa', 'Lớn', 'Rất lớn'], index=1, horizontal=True)
    doc_to = st.toggle('Hiện nút “Đọc to”', value=True)

    with st.expander('🤖 Trí tuệ nhân tạo (tuỳ chọn)'):
        st.caption('Chỉ dùng cho câu hỏi nằm ngoài bộ luật. Không điền thì trợ lý vẫn chạy đầy đủ bằng luật.')
        nha_cc = st.selectbox('Nhà cung cấp', ['Không dùng', 'Tương thích OpenAI (OpenAI, Gemini, …)', 'Anthropic Claude'],
                              index={'openai': 1, 'anthropic': 2}.get(os.getenv('AN_AI_PROVIDER', ''), 0))
        khoa = st.text_input('API key', value=os.getenv('AN_AI_KEY', ''), type='password')
        mo_hinh = st.text_input('Tên mô hình', value=os.getenv('AN_AI_MODEL', 'gpt-4o-mini' if 'OpenAI' in nha_cc else 'claude-haiku-5-5'))
        base_url = st.text_input('Base URL (Gemini: https://generativelanguage.googleapis.com/v1beta/openai/)', value=os.getenv('AN_AI_BASE_URL', '')) if 'OpenAI' in nha_cc else ''

    if st.button('🗑️ Xoá hội thoại, làm lại từ đầu', use_container_width=True):
        for k in list(ss.keys()): del ss[k]
        st.rerun()

# ---------------- giao diện thân thiện người cao tuổi ----------------
px = {'Vừa': 18, 'Lớn': 21, 'Rất lớn': 25}[co_chu]
st.markdown(f"""<style>
[data-testid="stChatMessage"] p, [data-testid="stChatMessage"] li {{font-size:{px}px; line-height:1.5}}
[data-testid="stChatInput"] textarea {{font-size:{px}px}}
.stButton button {{min-height:48px; font-size:{max(16, px - 3)}px; border-radius:14px}}
.tag {{display:inline-block; padding:4px 10px; border-radius:10px; font-weight:600; font-size:15px}}
.tag.ok {{background:#e3f4e6; color:#1d6b2f}}
.so {{background:#fff; border:1px solid #d5dedb; border-radius:14px; padding:10px 14px; margin-bottom:8px}}
.so b {{font-size:26px}} .so span {{color:#4a5b59; font-size:14px}}
h1 {{color:#0b5c58}}
</style>""", unsafe_allow_html=True)


# ---------------- AI dự phòng ----------------
def goi_ai(cau: str) -> str | None:
    if nha_cc == 'Không dùng' or not khoa:
        return None
    lich_su = [{'role': 'user' if m['role'] == 'user' else 'assistant', 'content': m['text']} for m in ss.msgs[-6:] if m.get('text')]
    he_thong = LOI_DAN_AI + '\n' + ngu_canh_ai(tt)
    try:
        if 'OpenAI' in nha_cc:
            from openai import OpenAI
            client = OpenAI(api_key=khoa, base_url=base_url or None)
            r = client.chat.completions.create(model=mo_hinh, max_tokens=300,
                                               messages=[{'role': 'system', 'content': he_thong}] + lich_su + [{'role': 'user', 'content': cau}])
            return r.choices[0].message.content
        import anthropic
        client = anthropic.Anthropic(api_key=khoa)
        r = client.messages.create(model=mo_hinh, max_tokens=300, system=he_thong, messages=lich_su + [{'role': 'user', 'content': cau}])
        return r.content[0].text
    except Exception as e:  # mất mạng, sai key, sai tên mô hình…
        st.toast(f'Không gọi được AI: {type(e).__name__}', icon='⚠️')
        return None


def xu_ly(cau: str):
    """Thêm câu của người dùng và câu trả lời vào lịch sử – đúng MỘT lần cho mỗi câu."""
    ss.msgs.append(dict(role='user', text=cau))
    r = tra_loi(tt, cau)
    if r.intent == 'fallback':
        with st.spinner('Trợ lý An đang suy nghĩ…'):
            text = goi_ai(cau) or GOI_Y
        ss.msgs.append(dict(role='assistant', text=text, ai=text != GOI_Y))
        return
    msg = dict(role='assistant', text=r.text, actions=r.actions, intent=r.intent)
    if r.chart == 'bp':
        msg['chart'] = dict(kind='bp', data=[list(x) for x in tt.bp])
    elif r.chart == 'glu':
        msg['chart'] = dict(kind='glu', data=list(tt.glu))
    ss.msgs.append(msg)


def chay_lenh(cmd: str):
    if cmd.startswith('call:'):
        c = DANH_BA[int(cmd[5:])]
        st.toast(f"📞 Đang gọi {c['n']} ({c['r']} · {c['p']}) – mô phỏng", icon='📞')
    elif cmd == 'undo':
        n = hoan_tac(tt)
        ss.msgs.append(dict(role='assistant', text='Cháu đã hoàn tác lần ghi vừa rồi ạ.' if n else 'Không còn gì để hoàn tác ạ.'))


def nut_doc_to(text: str, k: int):
    plain = html.escape(text.replace('**', '').replace('*', '').replace('- ', ''))
    page = f"""
<button id="b" style="font:600 15px system-ui;border:1.5px solid #9fb6b3;background:#fff;border-radius:12px;padding:8px 14px;cursor:pointer;color:#0b5c58">🔊 Đọc to</button>
<script>
const t = {json.dumps(plain)};
document.getElementById('b').onclick = () => {{
  try {{ const u = new SpeechSynthesisUtterance(t); u.lang = 'vi-VN'; u.rate = 0.9; speechSynthesis.cancel(); speechSynthesis.speak(u); }} catch (e) {{}}
}};
</script>"""
    # text đã được html.escape rồi json.dumps nên không thể chèn mã
    if hasattr(st, 'iframe'):
        st.iframe(page, height=48)
    else:  # Streamlit bản cũ
        components.html(page, height=48)


def ve_bieu_do(c: dict):
    import altair as alt
    n = len(c['data']); idx = NGAY[-n:]
    if c['kind'] == 'bp':
        df = pd.DataFrame([dict(ngay=idx[i], loai=l, v=v[k]) for i, v in enumerate(c['data']) for k, l in enumerate(['Tâm thu', 'Tâm trương'])])
        nguong, dom, ten = 140, [50, 190], 'mmHg'
    else:
        df = pd.DataFrame([dict(ngay=idx[i], loai='Đường huyết', v=v) for i, v in enumerate(c['data'])])
        nguong, dom, ten = 7.2, [3, 12], 'mmol/L'
    x = alt.X('ngay:N', sort=idx, title=None, axis=alt.Axis(labelAngle=0, labelFontSize=13))
    y = alt.Y('v:Q', scale=alt.Scale(domain=dom), title=ten)
    line = alt.Chart(df).mark_line(point=alt.OverlayMarkDef(size=70), strokeWidth=3).encode(
        x=x, y=y, color=alt.Color('loai:N', title=None, scale=alt.Scale(range=['#0b5c58', '#e9a594']), legend=alt.Legend(orient='bottom', labelFontSize=13)))
    rule = alt.Chart(pd.DataFrame({'v': [nguong]})).mark_rule(strokeDash=[6, 4], color='#c0391b').encode(y='v:Q')
    st.altair_chart((line + rule).properties(height=230), use_container_width=True)
    st.caption(f'Đường đỏ đứt: ngưỡng tham khảo {vn(nguong)} {ten}')


def ve_thanh_ben():
  with o_du_lieu:
      st.markdown('### 💊 Thuốc hôm nay')
      st.caption(f'Giờ trình diễn: {GIO_HIEN_TAI} · dữ liệu mẫu')
      for d in tt.doses:
          m = tt.med(d['med'])
          c1, c2 = st.columns([3, 2])
          c1.markdown(f"**{d['time']}** {m['name']}<br><span style='color:#4a5b59'>{qty_txt(m)}</span>", unsafe_allow_html=True)
          if d['st'] == 'taken':
              c2.markdown(f"<span class='tag ok'>✓ Đã uống</span>", unsafe_allow_html=True)
          elif c2.button('Đã uống', key='tk' + d['id'], use_container_width=True):
              ghi_da_uong(tt, [d['id']])
              ss.msgs.append(dict(role='assistant', text=f"Cháu đã ghi bác uống **{m['name']}** lúc {GIO_HIEN_TAI}.", actions=[('↩️ Hoàn tác', 'undo')]))
              st.rerun()

      st.markdown('### ❤️ Chỉ số gần nhất')
      s_, d_ = tt.bp[-1]
      st.markdown(f"<div class='so'><b>{s_}/{d_}</b> mmHg<br><span>Huyết áp · {cls_bp(s_, d_)[0]}</span></div>"
                  f"<div class='so'><b>{vn(tt.glu[-1])}</b> mmol/L<br><span>Đường huyết · {cls_glu(tt.glu[-1])[0]}</span></div>", unsafe_allow_html=True)



# ---------------- khu vực chính ----------------
st.title('💊 Trợ lý An')
st.caption('Hỏi lịch thuốc, ghi “đã uống”, ghi huyết áp – đường huyết, gọi người thân. Không thay thế lời khuyên của bác sĩ.')

GOI_Y_NHANH = ['Hôm nay uống thuốc gì?', 'Tôi uống thuốc rồi', 'Huyết áp 135 trên 85', 'Thuốc còn bao nhiêu?', 'Sức khỏe tuần này thế nào?', 'Gọi con gái']
cols = st.columns(3)
for i, g in enumerate(GOI_Y_NHANH):
    if cols[i % 3].button(g, key=f'gy{i}', use_container_width=True):
        ss.cho_xu_ly = g

cau_moi = st.chat_input('Bác muốn hỏi gì ạ?  (mẹo: bấm micro trên bàn phím điện thoại để nói thay vì gõ)')
if cau_moi:
    ss.cho_xu_ly = cau_moi
if ss.cho_xu_ly:
    cau, ss.cho_xu_ly = ss.cho_xu_ly, None
    xu_ly(cau)

ve_thanh_ben()

# hiển thị lịch sử (sau khi đã xử lý, nên mỗi câu chỉ hiện đúng một lần)
cuoi = len(ss.msgs) - 1
for i, m in enumerate(ss.msgs):
    with st.chat_message('user' if m['role'] == 'user' else 'assistant', avatar='🧓' if m['role'] == 'user' else '💊'):
        st.markdown(m['text'])
        if m.get('ai'):
            st.caption('Câu trả lời do AI tạo – hãy hỏi lại bác sĩ nếu liên quan tới thuốc.')
        if m.get('chart'):
            ve_bieu_do(m['chart'])
        if m.get('actions') and i == cuoi:  # chỉ tin nhắn mới nhất có nút bấm
            bc = st.columns(len(m['actions']) + 2)
            for j, (nhan, cmd) in enumerate(m['actions']):
                if bc[j].button(nhan, key=f'a{i}_{j}', use_container_width=True):
                    chay_lenh(cmd); st.rerun()
        if m['role'] == 'assistant' and doc_to and i >= cuoi - 1:
            nut_doc_to(m['text'], i)
