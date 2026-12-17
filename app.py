"""Campus Learning AI - Gen AI CIA 3.  Run with:  streamlit run app.py"""
import streamlit as st

import m1_summary_quiz
import m2_predictor
import m3_infographic
import m4_trailer
from extract import extract_text

st.set_page_config(page_title="Campus Learning AI", page_icon="🎓", layout="wide")
st.title("🎓 Campus Learning AI")
st.caption("Upload study material and get a summary, quiz, predicted paper, infographic and trailer.")

with st.sidebar:
    st.header("Setup")
    st.session_state["api_key"] = st.text_input("Gemini API key", type="password",
                                                help="Free key from aistudio.google.com")
    st.divider()
    st.header("Study material")
    uploaded = st.file_uploader("Upload PDF / DOCX / PPTX / TXT", type=["pdf", "docx", "pptx", "txt", "md"])
    material = ""
    if uploaded:
        try:
            material = extract_text(uploaded)
            st.success(f"Read {len(material):,} characters")
        except Exception as exc:
            st.error(f"Could not read file: {exc}")

tab1, tab2, tab3, tab4 = st.tabs(
    ["1. Summary & Quiz", "2. Question Paper Predictor", "3. Infographic", "4. Trailer Video"]
)


def needs_file(render_fn):
    if not material.strip():
        st.info("Upload a file in the sidebar to begin.")
        return
    try:
        render_fn(material)
    except Exception as exc:
        st.error(f"Something went wrong: {exc}")


with tab1:
    needs_file(m1_summary_quiz.render)
with tab2:
    try:
        m2_predictor.render()  # has its own uploaders (syllabus + past papers)
    except Exception as exc:
        st.error(f"Something went wrong: {exc}")
with tab3:
    needs_file(m3_infographic.render)
with tab4:
    needs_file(m4_trailer.render)
