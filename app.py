"""Веб-страница NormaCheck AI. Запуск: streamlit run app.py"""
import streamlit as st
import core

st.set_page_config(page_title="NormaCheck AI", page_icon="🏛️")
st.title("🏛️ NormaCheck AI")
st.caption("ҚР нормалары бойынша жоспарлауды тексеретін ЖИ-көмекші (кеңес беру сипатында)")

text = st.text_area("Жоспарлау параметрлері немесе сипаттамасы",
    placeholder="Тұрғын бөлме 8 м², дәліз ені 0,8 м, есік ені 0,7 м, 2 қабат", height=140)
img = st.file_uploader("Эскиз фотосы (міндетті емес)", type=["jpg", "jpeg", "png"])

if st.button("Тексеру", type="primary"):
    if not text.strip() and not img:
        st.warning("Параметрлерді жазыңыз немесе эскиз жүктеңіз.")
    else:
        with st.spinner("Тексеріп жатырмын..."):
            try:
                data = img.getvalue() if img else None
                mime = img.type if img else "image/jpeg"
                st.markdown(core.check_plan(text, data, mime))
            except Exception as e:
                error_text = str(e)
                if any(code in error_text.upper() for code in ("503", "UNAVAILABLE", "RESOURCE_EXHAUSTED")):
                    st.warning(
                        "Gemini сервері қазір жүктелген. Код автоматты түрде негізгі және "
                        "резервтік модельдерді қайталап көрді. Біраздан кейін қайта басыңыз."
                    )
                else:
                    st.error(f"Қате: {error_text}")
st.info("Параметрлерді өзгертіп, қайта «Тексеру» басыңыз.")
