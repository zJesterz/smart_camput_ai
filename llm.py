"""Single place that talks to the LLM. Swap this file to use OpenAI/Claude instead."""
import json
import os
import re

import streamlit as st
from google import genai
from google.genai import types

MODEL = "gemini-3.5-flash-lite"
MAX_CHARS = 60000  # keep prompts within a safe size for long documents


def clip(text: str, limit: int = MAX_CHARS) -> str:
    return text if len(text) <= limit else text[:limit]


def _client():
    key = st.session_state.get("api_key") or os.getenv("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("Add your Gemini API key in the sidebar (or set GEMINI_API_KEY).")
    return genai.Client(api_key=key)


def ask(prompt: str, json_mode: bool = False) -> str:
    config = types.GenerateContentConfig(response_mime_type="application/json") if json_mode else None
    client = _client()
    response = client.models.generate_content(model=MODEL, contents=prompt, config=config)
    return response.text

def ask_json(prompt: str):
    raw = ask(prompt, json_mode=True).strip()
    raw = re.sub(r"^```(?:json)?|```$", "", raw, flags=re.M).strip()
    return json.loads(raw)
