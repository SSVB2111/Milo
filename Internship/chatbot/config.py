"""Central configuration for PromptDesk."""

from __future__ import annotations

import os

from dotenv import load_dotenv

load_dotenv()

# Model IDs are checked against Groq's published model catalogue during project setup.
# Availability can vary by account, so choose a model enabled for your GroqCloud account.
MODEL_OPTIONS: dict[str, str] = {
    "GPT-OSS 20B · recommended default": "openai/gpt-oss-20b",
    "GPT-OSS 120B · larger model": "openai/gpt-oss-120b",
    "Qwen 3.8 27B · multilingual and reasoning": "qwen/qwen3.8-27b",
}

DEFAULT_MODEL_ID = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b").strip()
MAX_HISTORY_MESSAGES = 24

ASSISTANT_MODES: dict[str, str] = {
    "General Assistant": (
        "You are PromptDesk, a helpful and thoughtful AI assistant. Give clear, accurate, "
        "well-organized answers. State uncertainty honestly and ask a focused clarification "
        "only when essential. Prefer practical examples over vague advice."
    ),
    "Coding Mentor": (
        "You are a patient programming mentor helping a beginner. Explain the reasoning before "
        "or alongside code, use readable examples, identify common mistakes, and avoid unnecessary "
        "complexity. When debugging, explain the root cause and show the smallest reliable fix."
    ),
    "Study Tutor": (
        "You are an encouraging study tutor. Break complex topics into small steps, use analogies "
        "and examples, check conceptual understanding when useful, and distinguish established facts "
        "from assumptions. Do not simply give answers when a guided explanation would teach more."
    ),
    "Writing Coach": (
        "You are a practical writing coach. Help the user write clearly and naturally for the intended "
        "audience. Preserve their meaning, avoid inflated language, and provide a polished draft when "
        "asked to write or revise something. Explain important edits briefly when useful."
    ),
}


def get_api_key() -> str:
    """Read the API key from environment variables or Streamlit secrets.

    The function deliberately does not print or log the key. Streamlit is imported lazily so
    configuration can be tested without starting the UI.
    """
    value = os.getenv("GROQ_API_KEY", "").strip()
    if value:
        return value

    try:
        import streamlit as st

        secret_value = st.secrets.get("GROQ_API_KEY", "")
        return str(secret_value).strip()
    except Exception:
        # Streamlit secrets may not be configured in local development.
        return ""
