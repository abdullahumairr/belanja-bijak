import os
import time
from typing import List, Optional
import streamlit as st
from PIL import Image
from google import genai
from google.genai import types

from src.schemas import AuditGreenwashing
from src.prompts import SYSTEM_INSTRUCTION, USER_AUDIT_PROMPT


def get_api_key() -> str:
    """Mengambil API Key dari Streamlit Secrets, Environment Variable, atau Sidebar."""
    try:
        if "GEMINI_API_KEY" in st.secrets and st.secrets["GEMINI_API_KEY"]:
            return st.secrets["GEMINI_API_KEY"]
    except Exception:
        pass

    env_key = os.environ.get("GEMINI_API_KEY", "")
    if env_key:
        return env_key

    return st.session_state.get("user_api_key", "")


def get_candidate_models() -> List[str]:
    """Daftar model Gemini Flash multimodal yang cepat dan stabil."""
    return [
        # "gemini-2.5-flash",
        # "gemini-2.5-flash-lite",
        # "gemini-3-flash-preview",
        # kalau token habis
        "gemini-3.5-flash-lite",  
        "gemini-3.6-flash",       
        "gemini-3.1-flash-lite",  
        "gemini-3.8-flash",
    ]


def _call_gemini(
    client: genai.Client,
    model_name: str,
    image: Image.Image,
    disable_thinking: bool = True,
) -> AuditGreenwashing:
    config_kwargs = {
        "system_instruction": SYSTEM_INSTRUCTION,
        "response_mime_type": "application/json",
        "response_schema": AuditGreenwashing,
        "temperature": 0.0,
        "max_output_tokens": 1400,
    }
    if disable_thinking:
        config_kwargs["thinking_config"] = types.ThinkingConfig(thinking_budget=0)

    response = client.models.generate_content(
        model=model_name,
        contents=[image, USER_AUDIT_PROMPT],
        config=types.GenerateContentConfig(**config_kwargs),
    )
    if response.parsed is not None:
        return response.parsed
    return AuditGreenwashing.model_validate_json(response.text)


def analyze_product_label(api_key: str, image: Image.Image) -> AuditGreenwashing:
    """Mengirim foto kemasan ke Gemini Vision dengan mode cepat & auto-fallback."""
    client = genai.Client(api_key=api_key)
    candidates = get_candidate_models()
    last_error: Optional[Exception] = None

    transient_keywords = (
        "503",
        "UNAVAILABLE",
        "429",
        "RESOURCE_EXHAUSTED",
        "high demand",
        "overloaded",
    )

    for model_name in candidates:
        for attempt in range(2):
            try:
                return _call_gemini(client, model_name, image, disable_thinking=True)
            except Exception as e:
                last_error = e
                err_msg = str(e)

                # Jika model tertentu tidak mendukung thinking_budget=0, ulangi tanpa parameter tersebut
                if "thinking" in err_msg.lower() or "INVALID_ARGUMENT" in err_msg:
                    try:
                        return _call_gemini(client, model_name, image, disable_thinking=False)
                    except Exception as inner_e:
                        last_error = inner_e
                        err_msg = str(inner_e)

                if "404" in err_msg or "NOT_FOUND" in err_msg:
                    break
                if any(k in err_msg for k in transient_keywords):
                    if attempt == 0:
                        time.sleep(1.0)
                        continue
                    break
                raise e

    raise RuntimeError(
        f"Server sedang sibuk. Silakan klik tombol pemeriksaan kembali beberapa saat lagi. ({last_error})"
    )