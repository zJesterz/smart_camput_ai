"""Module 4: Trailer video generator.

Pipeline: LLM writes trailer script (JSON scenes) -> Pillow draws one slide per scene ->
gTTS creates narration -> MoviePy stitches slides + audio into an MP4.
Runs on a laptop with no paid video API. Needs internet (Gemini + gTTS).
"""
import os
import tempfile
import textwrap

import streamlit as st
from gtts import gTTS
from moviepy import AudioFileClip, ImageClip, concatenate_videoclips
from PIL import Image, ImageDraw, ImageFont

from llm import ask_json, clip

W, H = 1280, 720
PALETTES = [("#0b2545", "#8da9c4"), ("#2b1b17", "#ff9f1c"), ("#0f2a1d", "#74c69d"),
            ("#1d1135", "#c77dff"), ("#14213d", "#fca311")]


def write_script(text: str, n_scenes: int, tone: str) -> dict:
    prompt = f"""Write a {tone} movie-trailer script that promotes the study material below.
Return ONLY JSON:
{{"title": str,
  "scenes": [{{"heading": str (max 6 words), "caption": str (max 18 words, shown on screen),
              "narration": str (1-2 punchy sentences, spoken aloud)}}]}}
Exactly {n_scenes} scenes. First scene hooks the viewer, last scene is a call to action.
Stay faithful to the material.

MATERIAL:
{clip(text, 25000)}"""
    return ask_json(prompt)


def _font(size: int, bold: bool = False):
    names = ["DejaVuSans-Bold.ttf", "arialbd.ttf", "Arial Bold.ttf"] if bold else \
            ["DejaVuSans.ttf", "arial.ttf", "Arial.ttf"]
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def _slide(heading: str, caption: str, idx: int, total: int, path: str):
    bg, accent = PALETTES[idx % len(PALETTES)]
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    # simple vertical gradient overlay
    for y in range(H):
        shade = int(40 * y / H)
        d.line([(0, y), (W, y)], fill=(shade, shade, shade), width=1)
    d.rectangle([0, 0, 18, H], fill=accent)

    y = 200
    for line in textwrap.wrap(heading.upper(), 24):
        d.text((90, y), line, font=_font(72, True), fill=accent)
        y += 90
    y += 20
    for line in textwrap.wrap(caption, 42):
        d.text((90, y), line, font=_font(38), fill="white")
        y += 52
    d.text((90, H - 70), f"{idx + 1} / {total}", font=_font(26), fill=accent)
    img.save(path)


def build_video(script: dict, out_path: str, progress=None) -> str:
    scenes = script["scenes"]
    total = len(scenes)
    tmp = tempfile.mkdtemp()
    clips = []
    for i, sc in enumerate(scenes):
        if progress:
            progress.progress((i + 1) / (total + 1), text=f"Scene {i + 1}/{total}")
        img_path = os.path.join(tmp, f"s{i}.png")
        mp3_path = os.path.join(tmp, f"s{i}.mp3")
        heading = script["title"] if i == 0 else sc["heading"]
        _slide(heading, sc["caption"], i, total, img_path)
        gTTS(sc["narration"], lang="en").save(mp3_path)
        audio = AudioFileClip(mp3_path)
        clip_i = ImageClip(img_path).with_duration(audio.duration + 0.6).with_audio(audio)
        clips.append(clip_i)

    if progress:
        progress.progress(total / (total + 1), text="Rendering video...")
    final = concatenate_videoclips(clips, method="compose")
    final.write_videofile(out_path, fps=24, codec="libx264", audio_codec="aac", logger=None)
    return out_path


def render(text: str):
    c1, c2 = st.columns(2)
    n_scenes = c1.slider("Number of scenes", 4, 8, 5)
    tone = c2.selectbox("Trailer tone", ["epic", "mysterious", "funny", "inspiring"])

    if st.button("Generate trailer"):
        with st.spinner("Writing script..."):
            script = write_script(text, n_scenes, tone)
        st.session_state["script"] = script
        progress = st.progress(0.0, text="Starting...")
        out = os.path.join(tempfile.gettempdir(), "trailer.mp4")
        build_video(script, out, progress)
        progress.empty()
        with open(out, "rb") as f:
            st.session_state["trailer_bytes"] = f.read()

    if "script" in st.session_state:
        with st.expander("Trailer script"):
            for i, sc in enumerate(st.session_state["script"]["scenes"], 1):
                st.markdown(f"**Scene {i}: {sc['heading']}**  \n{sc['narration']}")
    if "trailer_bytes" in st.session_state:
        st.video(st.session_state["trailer_bytes"])
        st.download_button("Download trailer (MP4)", st.session_state["trailer_bytes"], "trailer.mp4", mime="video/mp4")
