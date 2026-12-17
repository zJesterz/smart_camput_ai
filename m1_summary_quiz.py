"""Module 1: Summarizer + interactive quiz generator."""
import streamlit as st

from llm import ask, ask_json, clip


def summarize(text: str, style: str) -> str:
    prompt = f"""You are a study assistant. Summarize the material below for a college student.
Style: {style}.
Format in Markdown: a short overview paragraph, then "Key Points" as bullets,
then "Important Terms" with one-line definitions.

MATERIAL:
{clip(text)}"""
    return ask(prompt)


def generate_quiz(text: str, n: int, difficulty: str) -> list:
    prompt = f"""Create {n} multiple-choice questions ({difficulty} difficulty) from the material below.
Return ONLY a JSON array. Each item must be:
{{"question": str, "options": [4 strings], "answer_index": 0-3, "explanation": str}}

MATERIAL:
{clip(text)}"""
    return ask_json(prompt)


def render(text: str):
    st.subheader("Summary")
    style = st.selectbox("Summary style", ["Concise", "Detailed", "Explain like I'm a beginner"])
    if st.button("Generate summary"):
        with st.spinner("Summarizing..."):
            st.session_state["summary"] = summarize(text, style)
    if "summary" in st.session_state:
        st.markdown(st.session_state["summary"])
        st.download_button("Download summary", st.session_state["summary"], "summary.md")

    st.divider()
    st.subheader("Quiz")
    c1, c2 = st.columns(2)
    n = c1.slider("Number of questions", 3, 15, 5)
    difficulty = c2.selectbox("Difficulty", ["Easy", "Medium", "Hard"], index=1)
    if st.button("Generate quiz"):
        with st.spinner("Writing questions..."):
            st.session_state["quiz"] = generate_quiz(text, n, difficulty)
            st.session_state.pop("quiz_submitted", None)

    quiz = st.session_state.get("quiz")
    if not quiz:
        return

    with st.form("quiz_form"):
        for i, q in enumerate(quiz):
            st.markdown(f"**Q{i + 1}. {q['question']}**")
            st.radio("Choose one", q["options"], index=None, key=f"q{i}", label_visibility="collapsed")
        submitted = st.form_submit_button("Submit quiz")
    if submitted:
        st.session_state["quiz_submitted"] = True

    if st.session_state.get("quiz_submitted"):
        score = 0
        for i, q in enumerate(quiz):
            chosen = st.session_state.get(f"q{i}")
            correct = q["options"][q["answer_index"]]
            if chosen == correct:
                score += 1
                st.success(f"Q{i + 1}: Correct. {q['explanation']}")
            else:
                st.error(f"Q{i + 1}: Your answer: {chosen}. Correct: {correct}. {q['explanation']}")
        st.metric("Score", f"{score} / {len(quiz)}")
