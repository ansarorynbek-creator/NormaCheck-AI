"""NormaCheck AI — веб-страница. Запуск: streamlit run app.py
ЖИ-ядро (core.py) не затрагивается: используется только core.check_plan(text, image_bytes, mime)."""
import pandas as pd
import streamlit as st
import core

st.set_page_config(page_title="NormaCheck AI", page_icon="🏛️", layout="centered")

# ───────────────────────── Дизайн: современный архитектурный чертёж ─────────────────────────
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=IBM+Plex+Mono:wght@400;500;600&display=swap');

:root {
  color-scheme: light;
  --ink: #121E31;
  --ink-muted: #4A5A70;
  --blueprint: #1E4068;
  --blueprint-light: #3A6EA5;
  --paper: #F6F4EF;
  --card: #FFFFFF;
  --accent: #C8553D;
  --accent-hover: #A9422C;
  --line: #D4CEC2;
  --line-strong: #B5AD9E;
  --ok: #237A57;
}

/* Жёсткая фиксация светлой темы и контрастного цвета текста (защита от Dark Mode браузера/Streamlit) */
html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
  background-color: var(--paper) !important;
  color: var(--ink) !important;
  font-family: 'Manrope', sans-serif !important;
}

.stApp {
  background-color: var(--paper) !important;
  background-image:
    linear-gradient(rgba(30, 64, 104, 0.07) 1px, transparent 1px),
    linear-gradient(90deg, rgba(30, 64, 104, 0.07) 1px, transparent 1px),
    linear-gradient(rgba(30, 64, 104, 0.03) 1px, transparent 1px),
    linear-gradient(90deg, rgba(30, 64, 104, 0.03) 1px, transparent 1px) !important;
  background-size: 80px 80px, 80px 80px, 16px 16px, 16px 16px !important;
  background-position: -1px -1px !important;
}

/* Принудительный тёмный текст для всех стандартных элементов Streamlit */
p, span, label, li, div, h1, h2, h3, h4,
.stMarkdown, .stMarkdown p, .stMarkdown li, .stMarkdown span,
[data-testid="stWidgetLabel"] p,
[data-testid="stCaptionContainer"] p {
  color: var(--ink) !important;
}

[data-testid="stCaptionContainer"] p {
  color: var(--ink-muted) !important;
  font-size: 0.84rem !important;
}

#MainMenu, footer, header[data-testid="stHeader"] { visibility: hidden; height: 0; }
.block-container { max-width: 880px; padding-top: 1.75rem; padding-bottom: 3.5rem; }

/* ─── Шапка (Архитектурный штамп / Blueprint Header) ─── */
.hero {
  background: linear-gradient(135deg, #121E31 0%, #1B2E4B 100%);
  border: 1px solid #2A4365;
  border-radius: 6px;
  padding: 28px 32px;
  position: relative;
  overflow: hidden;
  margin-bottom: 26px;
  box-shadow: 0 10px 25px -5px rgba(18, 30, 49, 0.18), 0 0 0 4px rgba(255, 255, 255, 0.65);
}
.hero::before {
  content: "SCALE 1:100  //  KZ BUILDING CODES";
  position: absolute;
  top: 10px;
  right: 16px;
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.65rem;
  letter-spacing: 0.08em;
  color: rgba(201, 214, 232, 0.55);
}
.hero h1 {
  margin: 0;
  font-size: 2.15rem;
  font-weight: 800;
  letter-spacing: -0.6px;
  color: #FFFFFF !important;
  line-height: 1.15;
}
.hero h1 span {
  color: #F2A488 !important;
}
.hero p {
  margin: 10px 0 0;
  color: #D8E3F0 !important;
  font-size: 1rem;
  line-height: 1.5;
  max-width: 530px;
}
.hero svg {
  position: absolute;
  right: 18px;
  bottom: 12px;
  opacity: 0.92;
}
.badges {
  margin-top: 16px;
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}
.badge {
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.74rem;
  font-weight: 500;
  background: rgba(255, 255, 255, 0.08);
  border: 1px solid rgba(255, 255, 255, 0.28);
  border-radius: 3px;
  padding: 4px 10px;
  color: #F0F5FA !important;
}

/* ─── Заголовки шагов (Стиль архитектурного экспликационного листа) ─── */
.step {
  display: flex;
  align-items: center;
  gap: 12px;
  margin: 28px 0 12px;
  padding-bottom: 8px;
  border-bottom: 1.5px solid var(--line);
  position: relative;
}
.step::after {
  content: "";
  position: absolute;
  bottom: -1.5px;
  left: 0;
  width: 64px;
  height: 1.5px;
  background: var(--accent);
}
.step .n {
  font-family: 'IBM Plex Mono', monospace;
  background: var(--ink);
  color: #FFFFFF !important;
  width: 30px;
  height: 30px;
  border-radius: 3px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
  font-size: 0.9rem;
  flex: none;
  box-shadow: 2px 2px 0 var(--accent);
}
.step .t {
  font-weight: 800;
  font-size: 1.18rem;
  color: var(--ink) !important;
  letter-spacing: -0.2px;
}
.step .h {
  font-family: 'IBM Plex Mono', monospace;
  color: var(--ink-muted) !important;
  font-size: 0.78rem;
  margin-left: auto;
  background: rgba(255, 255, 255, 0.75);
  border: 1px solid var(--line);
  padding: 2px 8px;
  border-radius: 3px;
}

/* ─── Поля ввода и таблицы ─── */
.stNumberInput input, .stTextArea textarea, [data-baseweb="input"] input, [data-baseweb="textarea"] textarea {
  border-radius: 4px !important;
  border: 1.5px solid var(--line-strong) !important;
  background-color: #FFFFFF !important;
  color: var(--ink) !important;
  -webkit-text-fill-color: var(--ink) !important;
  font-family: 'Manrope', sans-serif !important;
  font-weight: 500 !important;
  transition: border-color 0.15s ease, box-shadow 0.15s ease;
}
.stNumberInput input:focus, .stTextArea textarea:focus {
  border-color: var(--blueprint) !important;
  box-shadow: 0 0 0 3px rgba(30, 64, 104, 0.12) !important;
}
.stTextArea textarea::placeholder {
  color: #7D8B9E !important;
  -webkit-text-fill-color: #7D8B9E !important;
}

/* Кнопки +/- внутри NumberInput */
.stNumberInput button {
  background-color: #F0EDE6 !important;
  color: var(--ink) !important;
  border-color: var(--line-strong) !important;
}
.stNumberInput button:hover {
  background-color: #E4DFD3 !important;
  color: var(--accent) !important;
}

/* Таблица комнат (DataEditor) */
[data-testid="stDataFrame"], [data-testid="stDataEditor"] {
  background-color: #FFFFFF !important;
  border: 1.5px solid var(--line-strong) !important;
  border-radius: 4px !important;
  box-shadow: 0 2px 8px rgba(18, 30, 49, 0.04);
  overflow: hidden;
}

/* Загрузчик эскиза (Планшет чертежа) */
[data-testid="stFileUploader"] section {
  border: 2px dashed var(--blueprint-light) !important;
  background-color: rgba(255, 255, 255, 0.88) !important;
  border-radius: 6px !important;
  padding: 18px !important;
  transition: all 0.2s ease;
}
[data-testid="stFileUploader"] section:hover {
  border-color: var(--accent) !important;
  background-color: #FFFFFF !important;
}
[data-testid="stFileUploader"] section small,
[data-testid="stFileUploader"] section span,
[data-testid="stFileUploader"] section div {
  color: var(--ink) !important;
}
[data-testid="stFileUploader"] button {
  background-color: #FFFFFF !important;
  color: var(--blueprint) !important;
  border: 1.5px solid var(--blueprint) !important;
  font-weight: 600 !important;
}

/* Экспандер (Предпросмотр промпта) */
[data-testid="stExpander"] {
  background-color: rgba(255, 255, 255, 0.85) !important;
  border: 1.5px solid var(--line) !important;
  border-radius: 4px !important;
}
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary p {
  color: var(--blueprint) !important;
  font-weight: 600 !important;
}
[data-testid="stCode"] pre, code {
  background-color: #F0EDE6 !important;
  color: var(--ink) !important;
  border: 1px solid var(--line) !important;
  font-family: 'IBM Plex Mono', monospace !important;
}

/* ─── Кнопки ─── */
.stButton > button, .stDownloadButton > button {
  border-radius: 4px !important;
  font-weight: 700 !important;
  border: 1.5px solid var(--ink) !important;
  background-color: #FFFFFF !important;
  color: var(--ink) !important;
  padding: 0.52rem 1rem !important;
  transition: all 0.15s ease !important;
  box-shadow: 0 1px 2px rgba(18, 30, 49, 0.06);
}
.stButton > button p, .stDownloadButton > button p {
  color: inherit !important;
}
.stButton > button:hover, .stDownloadButton > button:hover {
  border-color: var(--accent) !important;
  color: var(--accent) !important;
  background-color: #FFFDFB !important;
  transform: translateY(-1px);
}

/* Главная кнопка действия */
.stButton > button[kind="primary"] {
  background: linear-gradient(180deg, #D15B43 0%, #C24D35 100%) !important;
  border: 1.5px solid #A33B26 !important;
  color: #FFFFFF !important;
  font-size: 1.08rem !important;
  letter-spacing: 0.01em;
  padding: 0.78rem 1.2rem !important;
  box-shadow: 0 4px 12px rgba(200, 85, 61, 0.28) !important;
}
.stButton > button[kind="primary"] p {
  color: #FFFFFF !important;
}
.stButton > button[kind="primary"]:hover {
  background: linear-gradient(180deg, #BD4B34 0%, #A9422C 100%) !important;
  border-color: #8C311E !important;
  color: #FFFFFF !important;
}

/* ─── Блок результата ─── */
.result-head {
  display: flex;
  align-items: center;
  gap: 10px;
  font-weight: 800;
  font-size: 1.25rem;
  color: var(--ink) !important;
  margin: 18px 0 10px;
}
.result-head .dot {
  width: 11px;
  height: 11px;
  background: var(--ok);
  border-radius: 50%;
  box-shadow: 0 0 0 4px rgba(35, 122, 87, 0.18);
}

[data-testid="stVerticalBlockBorderWrapper"] {
  background-color: var(--card) !important;
  border: 1.5px solid var(--line-strong) !important;
  border-top: 4px solid var(--blueprint) !important;
  border-radius: 5px !important;
  padding: 6px 8px !important;
  box-shadow: 0 8px 24px rgba(18, 30, 49, 0.07) !important;
}

/* Примечание внизу (штамп дисклеймера) */
.note {
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.78rem;
  line-height: 1.5;
  color: var(--ink-muted) !important;
  border: 1px solid var(--line);
  border-left: 4px solid var(--accent);
  border-radius: 4px;
  padding: 10px 14px;
  margin-top: 28px;
  background-color: rgba(255, 255, 255, 0.85);
}

/* Алерты Streamlit */
[data-testid="stAlert"] {
  background-color: #FFFFFF !important;
  border: 1.5px solid var(--line-strong) !important;
  color: var(--ink) !important;
}

@media (max-width: 640px) {
  .hero svg, .hero::before { display: none; }
  .hero h1 { font-size: 1.7rem; }
  .step .h { display: none; }
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

PLAN_SVG = """<svg width="164" height="104" viewBox="0 0 164 104" fill="none" xmlns="http://www.w3.org/2000/svg">
  <!-- Вспомогательная сетка -->
  <path d="M10 18H154M10 90H154M10 18V90M154 18V90" stroke="#7FA1C9" stroke-width="1.5"/>
  <!-- Внутренние перегородки -->
  <path d="M68 18V62H154" stroke="#7FA1C9" stroke-width="1.5"/>
  <path d="M10 54H42" stroke="#7FA1C9" stroke-width="1.5"/>
  <!-- Распашная дверь с дугой открывания -->
  <path d="M68 44 A16 16 0 0 1 84 28" stroke="#F2A488" stroke-width="1.3" stroke-dasharray="2 2"/>
  <line x1="68" y1="44" x2="68" y2="28" stroke="#F2A488" stroke-width="1.6"/>
  <!-- Окно -->
  <line x1="34" y1="90" x2="56" y2="90" stroke="#FFFFFF" stroke-width="4"/>
  <line x1="34" y1="90" x2="56" y2="90" stroke="#121E31" stroke-width="1"/>
  <!-- Размерная линия сверху -->
  <line x1="10" y1="8" x2="154" y2="8" stroke="#F2A488" stroke-width="1.2"/>
  <line x1="10" y1="4" x2="10" y2="12" stroke="#F2A488" stroke-width="1.2"/>
  <line x1="154" y1="4" x2="154" y2="12" stroke="#F2A488" stroke-width="1.2"/>
  <circle cx="68" cy="8" r="2" fill="#F2A488"/>
</svg>"""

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
