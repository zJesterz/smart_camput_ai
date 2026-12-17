"""Module 2: End-semester question paper predictor.

Pipeline:
 1. LLM extracts every question from past papers and tags it with topic + marks (JSON).
 2. We count topic frequency with pandas (the "prediction" signal).
 3. LLM drafts a likely paper using the syllabus + frequency table, with rationale.
"""
from collections import Counter

import pandas as pd
import streamlit as st

from extract import extract_text
from llm import ask, ask_json, clip


def analyse_past_papers(paper_texts: list, syllabus: str) -> list:
    combined = "\n\n=== NEXT PAPER ===\n\n".join(paper_texts)
    prompt = f"""Below are past exam papers and the course syllabus/notes.
Extract EVERY question from the papers. Use syllabus topic names where possible so the
same topic always gets the same label.
Return ONLY a JSON array of: {{"topic": str, "marks": int, "question": str}}

SYLLABUS / NOTES:
{clip(syllabus, 20000)}

PAST PAPERS:
{clip(combined, 40000)}"""
    data = ask_json(prompt)
    if isinstance(data, dict):  # model wrapped the list inside an object
        data = next((v for v in data.values() if isinstance(v, list)), [])
    cleaned = []
    for item in data:
        if not isinstance(item, dict):
            continue
        item = {str(k).lower(): v for k, v in item.items()}
        cleaned.append({
            "topic": str(item.get("topic") or item.get("unit") or "General"),
            "marks": item.get("marks", 0),
            "question": str(item.get("question", "")),
        })
    return cleaned


def predict_paper(syllabus: str, freq_table: str, pattern: str, total_marks: int) -> str:
    prompt = f"""You are a university exam setter. Draft the MOST LIKELY end-semester paper.

Total marks: {total_marks}
Required pattern: {pattern}

Topic frequency in past papers (higher = asked more often):
{freq_table}

SYLLABUS / NOTES:
{clip(syllabus, 40000)}

Output Markdown with:
1. The question paper, grouped by section, each question tagged with marks.
2. A table "Why this was predicted": question | topic | reason (past frequency / syllabus weightage).
3. A short list of "High-probability topics to revise first".
Prefer frequently asked topics but include a few unasked syllabus topics to stay realistic."""
    return ask(prompt)


def render():
    st.caption("Upload the syllabus or notes, plus 2-3 past papers for best results.")
    syllabus_file = st.file_uploader("Syllabus / notes", type=["pdf", "docx", "pptx", "txt"], key="syl")
    paper_files = st.file_uploader(
        "Past question papers", type=["pdf", "docx", "txt"], accept_multiple_files=True, key="papers"
    )
    c1, c2 = st.columns(2)
    total_marks = c1.number_input("Total marks", 20, 200, 100)
    pattern = c2.text_input("Pattern", "Part A: 10 x 2 marks; Part B: 5 x 8 marks; Part C: 2 x 16 marks")

    if st.button("Predict question paper"):
        if not syllabus_file:
            st.warning("Please upload the syllabus or notes.")
            return
        syllabus = extract_text(syllabus_file)
        paper_texts = [extract_text(f) for f in paper_files] if paper_files else []

        freq_table = "No past papers supplied; use syllabus weightage only."
        if paper_texts:
            with st.spinner("Analysing past papers..."):
                questions = analyse_past_papers(paper_texts, syllabus)
            df = pd.DataFrame(questions)
            counts = Counter(df["topic"])
            freq = pd.DataFrame(counts.most_common(), columns=["Topic", "Times asked"]).set_index("Topic")
            st.subheader("Topic frequency in past papers")
            st.bar_chart(freq)
            freq_table = freq.to_string()
            with st.expander("All extracted past questions"):
                st.dataframe(df)

        with st.spinner("Predicting paper..."):
            st.session_state["predicted"] = predict_paper(syllabus, freq_table, pattern, int(total_marks))

    if "predicted" in st.session_state:
        st.subheader("Predicted paper")
        st.markdown(st.session_state["predicted"])
        st.download_button("Download predicted paper", st.session_state["predicted"], "predicted_paper.md")
        st.caption("Predictions are estimates based on patterns, not guarantees.")
