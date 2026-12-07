"""NormaCheck AI — веб-страница. Запуск: streamlit run app.py
ЖИ-ядро (core.py) не затрагивается: используется только core.check_plan(text, image_bytes, mime)."""
import pandas as pd
import streamlit as st
import core

st.set_page_config(page_title="NormaCheck AI", page_icon="🏛️", layout="centered")

# ───────────────────────── Дизайн: архитектурный «чертёж» ─────────────────────────
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;600;800&family=IBM+Plex+Mono:wght@400;600&display=swap');
:root{ --ink:#1B2A41; --blue:#274C77; --paper:#F4F1EA; --card:#FFFFFF; --accent:#C8553D; --line:#D9D3C5; --ok:#2E7D5B; }
html, body, [class*="css"], .stApp { font-family:'Manrope',sans-serif; color:var(--ink); }
.stApp{
  background-color:var(--paper);
  background-image:
    linear-gradient(rgba(39,76,119,.06) 1px, transparent 1px),
    linear-gradient(90deg, rgba(39,76,119,.06) 1px, transparent 1px);
  background-size:28px 28px;
}
#MainMenu, footer, header[data-testid="stHeader"]{ visibility:hidden; height:0; }
.block-container{ max-width:880px; padding-top:1.5rem; padding-bottom:3rem; }

/* Шапка */
.hero{ background:var(--ink); color:#fff; border-radius:6px; padding:26px 28px; position:relative; overflow:hidden; margin-bottom:22px; }
.hero h1{ margin:0; font-size:2.1rem; font-weight:800; letter-spacing:-.5px; color:#fff; }
.hero h1 span{ color:#F2A488; }
.hero p{ margin:8px 0 0; color:#C9D6E8; font-size:1rem; max-width:520px; }
.hero svg{ position:absolute; right:14px; top:10px; opacity:.9; }
.badges{ margin-top:14px; display:flex; gap:8px; flex-wrap:wrap; }
.badge{ font-family:'IBM Plex Mono',monospace; font-size:.74rem; border:1px solid rgba(255,255,255,.35); border-radius:3px; padding:3px 8px; color:#DCE6F3; }

/* Шаги */
.step{ display:flex; align-items:center; gap:12px; margin:26px 0 10px; }
.step .n{ font-family:'IBM Plex Mono',monospace; background:var(--accent); color:#fff; width:30px; height:30px; border-radius:3px; display:flex; align-items:center; justify-content:center; font-weight:600; flex:none; }
.step .t{ font-weight:800; font-size:1.2rem; }
.step .h{ color:#6B7686; font-size:.88rem; margin-left:2px; }

/* Поля */
.stNumberInput input, .stTextArea textarea{ border-radius:3px !important; border:1.5px solid var(--line) !important; background:#fff !important; }
.stNumberInput input:focus, .stTextArea textarea:focus{ border-color:var(--blue) !important; box-shadow:none !important; }
[data-testid="stFileUploader"] section{ border:2px dashed var(--blue); background:rgba(255,255,255,.7); border-radius:4px; }
[data-testid="stDataFrame"], [data-testid="stDataEditor"]{ border:1.5px solid var(--line); border-radius:3px; }

/* Кнопки */
.stButton > button, .stDownloadButton > button{ border-radius:3px; font-weight:700; border:1.5px solid var(--ink); background:#fff; color:var(--ink); }
.stButton > button:hover, .stDownloadButton > button:hover{ border-color:var(--accent); color:var(--accent); }
.stButton > button[kind="primary"]{ background:var(--accent); border-color:var(--accent); color:#fff; font-size:1.1rem; padding:.7rem 1rem; }
.stButton > button[kind="primary"]:hover{ background:#A8432E; border-color:#A8432E; color:#fff; }

/* Результат */
.result-head{ display:flex; align-items:center; gap:10px; font-weight:800; font-size:1.25rem; margin:8px 0 6px; }
.result-head .dot{ width:12px; height:12px; background:var(--ok); border-radius:50%; }
[data-testid="stVerticalBlockBorderWrapper"]{ background:var(--card); border-radius:4px; }
.note{ font-size:.82rem; color:#6B7686; border-left:3px solid var(--accent); padding:6px 12px; margin-top:22px; background:rgba(255,255,255,.6); }
@media (max-width:640px){ .hero svg{ display:none; } .hero h1{ font-size:1.7rem; } }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

PLAN_SVG = """<svg width="150" height="96" viewBox="0 0 150 96" fill="none" stroke="#9FB6D3" stroke-width="1.6">
<rect x="6" y="14" width="138" height="72"/><line x1="62" y1="14" x2="62" y2="58"/><line x1="62" y1="58" x2="144" y2="58"/>
<path d="M62 40 a14 14 0 0 1 14 -14" stroke="#F2A488"/><line x1="62" y1="40" x2="62" y2="26" stroke="#F2A488"/>
<line x1="6" y1="6" x2="144" y2="6" stroke="#F2A488"/><line x1="6" y1="2" x2="6" y2="10" stroke="#F2A488"/><line x1="144" y1="2" x2="144" y2="10" stroke="#F2A488"/>
<line x1="30" y1="86" x2="46" y2="86" stroke-width="5" stroke="#9FB6D3"/></svg>"""

st.markdown(f"""
<div class="hero">{PLAN_SVG}
  <h1>Norma<span>Check</span> AI</h1>
  <p>Жоспарлауыңызды ҚР құрылыс нормаларына сәйкестігін тапсырар алдында тексеріңіз.</p>
  <div class="badges"><span class="badge">ҚР СНиП / СП</span><span class="badge">норма тармағына сілтеме</span><span class="badge">секундтар ішінде</span></div>
</div>""", unsafe_allow_html=True)

def step(n, title, hint=""):
    h = f'<span class="h">{hint}</span>' if hint else ""
    st.markdown(f'<div class="step"><div class="n">{n}</div><div class="t">{title}</div>{h}</div>', unsafe_allow_html=True)

# ───────────────────────── Состояние и пример ─────────────────────────
ROOM_TYPES = ["Тұрғын бөлме", "Жатын бөлме", "Ас үй", "Жуынатын бөлме", "Дәліз", "Басқа"]
EMPTY_ROOMS = pd.DataFrame({"Бөлме": ["Тұрғын бөлме", "Ас үй"], "Ауданы, м²": [0.0, 0.0]})
ss = st.session_state
ss.setdefault("ed_ver", 0)
ss.setdefault("rooms_init", EMPTY_ROOMS)
ss.setdefault("floors", 1)
ss.setdefault("corridor", 0.0)
ss.setdefault("door", 0.0)
ss.setdefault("extra", "")
ss.setdefault("result", None)

def fill_example():
    ss["rooms_init"] = pd.DataFrame({"Бөлме": ["Тұрғын бөлме", "Ас үй"], "Ауданы, м²": [8.0, 6.0]})
    ss["floors"], ss["corridor"], ss["door"] = 2, 0.8, 0.7
    ss["extra"] = ""
    ss["ed_ver"] += 1
    ss["result"] = None

def clear_all():
    ss["rooms_init"] = EMPTY_ROOMS
    ss["floors"], ss["corridor"], ss["door"], ss["extra"] = 1, 0.0, 0.0, ""
    ss["ed_ver"] += 1
    ss["result"] = None

# ───────────────────────── 1. Параметры ─────────────────────────
step(1, "Жоспар параметрлері", "білмесеңіз, бос қалдырыңыз")
c1, c2 = st.columns([1, 1])
c1.button("✨ Мысалмен толтыру", on_click=fill_example, use_container_width=True)
c2.button("🗑️ Тазалау", on_click=clear_all, use_container_width=True)

rooms = st.data_editor(
    ss["rooms_init"], key=f"rooms_{ss['ed_ver']}", num_rows="dynamic", use_container_width=True, hide_index=True,
    column_config={
        "Бөлме": st.column_config.SelectboxColumn("Бөлме", options=ROOM_TYPES, required=True),
        "Ауданы, м²": st.column_config.NumberColumn("Ауданы, м²", min_value=0.0, step=0.5, format="%.1f"),
    },
)
st.caption("Жол қосу үшін кестенің төменгі жағындағы «+» басыңыз.")

n1, n2, n3 = st.columns(3)
n1.number_input("Қабат саны", min_value=1, max_value=50, step=1, key="floors")
n2.number_input("Дәліз ені, м", min_value=0.0, max_value=10.0, step=0.1, format="%.2f", key="corridor")
n3.number_input("Есік ені, м", min_value=0.0, max_value=5.0, step=0.1, format="%.2f", key="door")

# ───────────────────────── 2. Дополнительно ─────────────────────────
step(2, "Қосымша сипаттама және эскиз", "міндетті емес")
st.text_area("Қосымша ақпарат", key="extra", height=100, label_visibility="collapsed",
             placeholder="Мысалы: терезе оңтүстікке қараған, ғимарат — тұрғын үй, 2-қабатта пандус жоқ…")
img = st.file_uploader("Эскиз фотосы (JPG, PNG)", type=["jpg", "jpeg", "png"])
if img:
    st.image(img, caption="Жүктелген эскиз", width=360)

def num(x):
    return f"{x:g}".replace(".", ",")

def valid_rooms():
    return [(row["Бөлме"], row["Ауданы, м²"]) for _, row in rooms.iterrows()
            if pd.notna(row["Бөлме"]) and pd.notna(row["Ауданы, м²"]) and row["Ауданы, м²"] > 0]

def build_text():
    parts = []
    r = [f"{name} — {num(area)} м²" for name, area in valid_rooms()]
    if r: parts.append("Бөлмелер: " + "; ".join(r) + ".")
    parts.append(f"Қабат саны: {ss['floors']}.")
    if ss["corridor"] > 0: parts.append(f"Дәліз ені: {num(ss['corridor'])} м.")
    if ss["door"] > 0: parts.append(f"Есік ені: {num(ss['door'])} м.")
    if ss["extra"].strip(): parts.append(ss["extra"].strip())
    return " ".join(parts)

# ───────────────────────── 3. Проверка ─────────────────────────
step(3, "Тексеру")
text = build_text()
has_data = bool(img) or bool(valid_rooms()) or ss["corridor"] > 0 or ss["door"] > 0 or bool(ss["extra"].strip())
with st.expander("ЖИ-ге жіберілетін мәтінді көру"):
    st.code(text, language=None)

if st.button("🔍 Нормалар бойынша тексеру", type="primary", use_container_width=True):
    if not has_data:
        st.warning("Бөлме аудандарын, өлшемдерді толтырыңыз немесе эскиз жүктеңіз.")
    else:
        ss["result"] = None
        with st.spinner("Нормаларды іздеп, жоспарды тексеріп жатырмын… (10–30 секунд)"):
            try:
                data = img.getvalue() if img else None
                mime = img.type if img else "image/jpeg"
                ss["result"] = core.check_plan(text, data, mime)
            except Exception as e:
                error_text = str(e)
                if any(code in error_text.upper() for code in ("503", "UNAVAILABLE", "RESOURCE_EXHAUSTED")):
                    st.warning(
                        "Gemini сервері қазір жүктелген. Код автоматты түрде негізгі және "
                        "резервтік модельдерді қайталап көрді. Біраздан кейін қайта басыңыз."
                    )
                else:
                    st.error(f"Қате: {error_text}")

if ss["result"]:
    st.markdown('<div class="result-head"><span class="dot"></span>Тексеру нәтижесі</div>', unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown(ss["result"])
    d1, d2 = st.columns(2)
    d1.download_button("⬇️ Нәтижені сақтау (.txt)", ss["result"], file_name="normacheck_result.txt", use_container_width=True)
    d2.caption("Түзетіп, жоғарыдағы параметрлерді өзгертіп, қайта тексеріңіз.")

st.markdown('<div class="note">NormaCheck AI нәтижесі кеңес беру сипатында және мамандандырылған сараптаманы алмастырмайды.</div>',
            unsafe_allow_html=True)
