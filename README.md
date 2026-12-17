# Campus Learning AI (Gen AI CIA 3)

A Streamlit app with four Generative AI modules built on one shared upload + text-extraction step.

| Module | What it does | How |
|---|---|---|
| 1. Summary & Quiz | Summary, key points, terms; interactive MCQ quiz with scoring | Gemini prompts, quiz as JSON |
| 2. Question Paper Predictor | Predicts a likely end-sem paper with reasons | Past-paper topic frequency (pandas) + Gemini |
| 3. Infographic | Themed infographic from the file | Gemini -> JSON -> HTML template |
| 4. Trailer Video | Narrated MP4 trailer | Gemini script -> Pillow slides -> gTTS voice -> MoviePy |

## Setup

```bash
python -m venv venv
venv\Scripts\activate          # Windows   (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
streamlit run app.py
```

Get a free Gemini API key at https://aistudio.google.com and paste it in the sidebar
(or set the `GEMINI_API_KEY` environment variable).

## Files

- `app.py` - Streamlit UI and tabs
- `llm.py` - the only file that calls the LLM (change `MODEL` or swap provider here)
- `extract.py` - PDF/DOCX/PPTX/TXT text extraction
- `m1_summary_quiz.py`, `m2_predictor.py`, `m3_infographic.py`, `m4_trailer.py` - one file per module

## Notes

- Module 4 needs internet (gTTS) and takes about a minute to render.
- Predictions in Module 2 are pattern-based estimates, not guarantees.
- Long documents are truncated to a safe prompt size (`MAX_CHARS` in `llm.py`).
"# smart_camput_ai" 
