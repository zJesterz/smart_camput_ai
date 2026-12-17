"""Module 3: Infographic generator.

The LLM returns structured JSON (title, stats, key points, steps, takeaway) and we render it
through our own HTML template. This avoids the garbled-text problem of image models and
always gives a clean, themed layout.
"""
import html

import streamlit as st
import streamlit.components.v1 as components

from llm import ask_json, clip

THEMES = {
    "Ocean": {"bg": "#0b2545", "card": "#13315c", "accent": "#8da9c4", "hi": "#eef4ed", "text": "#eef4ed"},
    "Sunset": {"bg": "#2b1b17", "card": "#4a2c2a", "accent": "#ff9f1c", "hi": "#ffbf69", "text": "#fff3e6"},
    "Forest": {"bg": "#0f2a1d", "card": "#1b4332", "accent": "#74c69d", "hi": "#d8f3dc", "text": "#f1faee"},
    "Light Campus": {"bg": "#f4f6fb", "card": "#ffffff", "accent": "#3a5ccc", "hi": "#1d2b64", "text": "#1d2b64"},
}


def extract_infographic_data(text: str) -> dict:
    prompt = f"""Turn the material below into infographic content.
Return ONLY JSON with this shape:
{{
  "title": str,
  "tagline": str,
  "stats": [{{"value": str, "label": str}}],        // 3 items, short numbers/facts
  "key_points": [{{"heading": str, "text": str}}],  // 4-6 items, text under 25 words
  "steps": [str],                                   // 3-5 short steps or a timeline, may be empty
  "takeaway": str
}}
Use only facts from the material.

MATERIAL:
{clip(text, 30000)}"""
    return ask_json(prompt)


def build_html(d: dict, theme_name: str) -> str:
    t = THEMES[theme_name]
    e = html.escape

    stats = "".join(
        f'<div class="stat"><div class="num">{e(s["value"])}</div><div class="lbl">{e(s["label"])}</div></div>'
        for s in d.get("stats", [])
    )
    points = "".join(
        f'<div class="card"><div class="badge">{i + 1}</div><h3>{e(p["heading"])}</h3><p>{e(p["text"])}</p></div>'
        for i, p in enumerate(d.get("key_points", []))
    )
    steps = "".join(f'<div class="step"><span>{i + 1}</span>{e(s)}</div>' for i, s in enumerate(d.get("steps", [])))
    steps_block = f'<h2>Process</h2><div class="steps">{steps}</div>' if steps else ""

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:'Segoe UI',Arial,sans-serif;background:{t['bg']};color:{t['text']};padding:32px;width:900px;margin:auto}}
header{{text-align:center;margin-bottom:28px}}
h1{{font-size:38px;color:{t['hi']};margin-bottom:8px}}
.tag{{font-size:17px;color:{t['accent']}}}
.stats{{display:flex;gap:16px;margin-bottom:28px}}
.stat{{flex:1;background:{t['card']};border-radius:14px;padding:20px;text-align:center;border-top:4px solid {t['accent']}}}
.num{{font-size:34px;font-weight:700;color:{t['accent']}}}
.lbl{{font-size:14px;margin-top:4px}}
h2{{color:{t['hi']};margin:24px 0 12px;font-size:22px}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:16px}}
.card{{background:{t['card']};border-radius:14px;padding:18px;position:relative}}
.card h3{{color:{t['hi']};font-size:17px;margin:4px 0 6px 38px}}
.card p{{font-size:14px;line-height:1.5}}
.badge{{position:absolute;top:16px;left:16px;width:26px;height:26px;border-radius:50%;background:{t['accent']};
color:{t['bg']};font-weight:700;display:flex;align-items:center;justify-content:center;font-size:14px}}
.steps{{display:flex;gap:10px;flex-wrap:wrap}}
.step{{flex:1;min-width:150px;background:{t['card']};border-radius:12px;padding:14px;font-size:14px}}
.step span{{display:block;color:{t['accent']};font-weight:700;font-size:20px;margin-bottom:4px}}
.take{{margin-top:26px;background:{t['accent']};color:{t['bg']};border-radius:14px;padding:18px;text-align:center;font-weight:600;font-size:16px}}
</style></head><body>
<header><h1>{e(d.get('title', ''))}</h1><div class="tag">{e(d.get('tagline', ''))}</div></header>
<div class="stats">{stats}</div>
<h2>Key Points</h2><div class="grid">{points}</div>
{steps_block}
<div class="take">{e(d.get('takeaway', ''))}</div>
</body></html>"""


def render(text: str):
    theme = st.selectbox("Infographic theme", list(THEMES))
    if st.button("Generate infographic"):
        with st.spinner("Designing infographic..."):
            data = extract_infographic_data(text)
            st.session_state["infographic_html"] = build_html(data, theme)

    page = st.session_state.get("infographic_html")
    if page:
        components.html(page, height=1100, scrolling=True)
        st.download_button("Download as HTML", page, "infographic.html", mime="text/html")
        st.caption("To get a PNG: open the HTML file in a browser and take a screenshot (or print to PDF).")
