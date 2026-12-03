"""PromptDesk: a lightweight, session-based AI chat workspace."""

from __future__ import annotations

import json
from datetime import datetime
from typing import Any

import streamlit as st

from chatbot.config import (
    ASSISTANT_MODES,
    DEFAULT_MODEL_ID,
    MAX_HISTORY_MESSAGES,
    MODEL_OPTIONS,
    get_api_key,
)
from chatbot.service import ChatbotError, ChatbotService


st.set_page_config(
    page_title="PromptDesk | Study Hall",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)


CUSTOM_CSS = """
<style>
  :root {
    --radius: 0.75rem;
    --ink: oklch(0.22 0.03 265);
    --paper: oklch(0.972 0.018 85);
    --background: var(--paper);
    --foreground: var(--ink);
    --card: oklch(0.99 0.008 85);
    --card-foreground: var(--ink);
    --popover: oklch(0.99 0.008 85);
    --popover-foreground: var(--ink);
    --primary: oklch(0.64 0.2 36);
    --primary-foreground: oklch(0.99 0.008 85);
    --secondary: oklch(0.93 0.03 85);
    --secondary-foreground: var(--ink);
    --muted: oklch(0.93 0.025 85);
    --muted-foreground: oklch(0.45 0.03 265);
    --accent: oklch(0.9 0.13 95);
    --accent-foreground: var(--ink);
    --highlight: oklch(0.88 0.15 95);
    --success: oklch(0.6 0.13 155);
    --success-foreground: oklch(0.99 0.008 85);
    --destructive: oklch(0.58 0.22 27);
    --destructive-foreground: oklch(0.99 0.008 85);
    --border: var(--ink);
    --input: var(--ink);
    --ring: oklch(0.64 0.2 36);
    --chart-1: oklch(0.64 0.2 36);
    --chart-2: oklch(0.6 0.13 155);
    --chart-3: oklch(0.88 0.15 95);
    --chart-4: oklch(0.45 0.1 265);
    --chart-5: oklch(0.7 0.12 200);
    --shadow-brutal: 4px 4px 0 0 var(--ink);
    --shadow-brutal-lg: 8px 8px 0 0 var(--ink);
    --shadow-brutal-sm: 2px 2px 0 0 var(--ink);
    --paper-rgb: 247, 241, 224;
  }

  .stApp {
    background:
      radial-gradient(circle at top left, rgba(255, 255, 255, 0.65), transparent 28%),
      linear-gradient(180deg, rgba(255,255,255,0.2), rgba(255,255,255,0.05)),
      var(--paper);
    color: var(--foreground);
  }

  .block-container {
    max-width: 1180px !important;
    padding-top: 2rem !important;
    padding-bottom: 3rem !important;
    background: transparent;
  }

  [data-testid="stSidebar"] {
    background: rgba(255,255,255,0.26);
    border-right: 2px solid var(--ink);
    box-shadow: 4px 0 0 0 rgba(34, 32, 25, 0.04);
    backdrop-filter: blur(6px);
  }

  [data-testid="stSidebar"] > div {
    padding-top: 1.25rem;
  }

  .brand-kicker {
    display: inline-block;
    margin: 0 0 0.6rem;
    font-size: 0.72rem;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    font-weight: 800;
    color: var(--primary);
  }

  .study-shell {
    background: rgba(255,255,255,0.38);
    border: 2px solid var(--ink);
    border-radius: 1.35rem;
    box-shadow: var(--shadow-brutal);
    padding: 1.2rem 1.3rem 1.1rem;
    margin-bottom: 1.25rem;
    position: relative;
    overflow: hidden;
  }

  .study-shell::after {
    content: "";
    position: absolute;
    inset: 10px 12px auto auto;
    width: 90px;
    height: 90px;
    border-radius: 50%;
    background: rgba(255, 172, 77, 0.18);
    filter: blur(14px);
  }

  .hero-title {
    font-size: clamp(2.35rem, 4vw, 4rem);
    line-height: 0.96;
    font-weight: 700;
    letter-spacing: -0.06em;
    margin: 0;
    font-family: var(--font-display), Georgia, serif;
  }

  .hero-subtitle {
    margin-top: 0.85rem;
    max-width: 720px;
    font-size: 1.06rem;
    line-height: 1.6;
    color: rgba(34, 32, 25, 0.76);
  }

  .meta-row {
    display: flex;
    flex-wrap: wrap;
    gap: 0.65rem;
    margin-top: 1rem;
  }

  .meta-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    border: 2px solid var(--ink);
    border-radius: 999px;
    background: var(--accent);
    color: var(--ink);
    padding: 0.42rem 0.72rem;
    font-size: 0.8rem;
    font-weight: 700;
    box-shadow: var(--shadow-brutal-sm);
  }

  .tiny-note {
    display: block;
    margin-top: 0.7rem;
    font-size: 0.8rem;
    color: rgba(34, 32, 25, 0.7);
  }

  div[data-testid="stChatMessage"] {
    border: 2px solid var(--ink) !important;
    border-radius: 1.15rem !important;
    background: rgba(255,255,255,0.62) !important;
    box-shadow: var(--shadow-brutal-sm);
    padding: 0.9rem 1rem !important;
    margin-bottom: 0.9rem !important;
  }

  div[data-testid="stChatMessage"] p,
  div[data-testid="stChatMessage"] li,
  div[data-testid="stChatMessage"] code {
    color: var(--ink) !important;
  }

  div[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] {
    color: var(--ink);
  }

  [data-testid="stChatMessage"]:has([data-testid="chat-avatar-user"]) {
    background: rgba(255, 224, 161, 0.24) !important;
  }

  div[data-testid="stButton"] button,
  div[data-testid="stDownloadButton"] button,
  button[kind="primary"],
  button[kind="secondary"],
  [data-testid="baseButton-secondary"],
  [data-testid="baseButton-primary"] {
    border: 2px solid var(--ink) !important;
    border-radius: 0.9rem !important;
    box-shadow: var(--shadow-brutal-sm) !important;
    transition: transform 130ms ease, box-shadow 130ms ease !important;
    font-weight: 700 !important;
    background: var(--card) !important;
    color: var(--ink) !important;
  }

  div[data-testid="stButton"] button:hover,
  div[data-testid="stDownloadButton"] button:hover,
  button[kind="primary"]:hover,
  button[kind="secondary"]:hover {
    transform: translate(-2px, -2px);
    box-shadow: 6px 6px 0 0 var(--ink) !important;
  }

  div[data-testid="stButton"] button:active,
  div[data-testid="stDownloadButton"] button:active,
  button[kind="primary"]:active,
  button[kind="secondary"]:active {
    transform: translate(2px, 2px);
    box-shadow: 0 0 0 0 var(--ink) !important;
  }

  button[kind="primary"] {
    background: var(--primary) !important;
    color: var(--primary-foreground) !important;
  }

  .stAlert {
    border: 2px solid var(--ink) !important;
    border-radius: 1rem !important;
    background: rgba(255,255,255,0.6) !important;
    box-shadow: var(--shadow-brutal-sm);
    color: var(--ink) !important;
  }

  .stAlert > div {
    color: var(--ink) !important;
  }

  .stInfo {
    background: rgba(252, 255, 216, 0.7) !important;
  }

  .stSuccess {
    background: rgba(196, 239, 212, 0.72) !important;
  }

  .stWarning {
    background: rgba(255, 212, 154, 0.72) !important;
  }

  .stError {
    background: rgba(255, 207, 193, 0.72) !important;
  }

  .stSelectbox > div,
  .stTextInput > div,
  .stTextArea > div,
  .stNumberInput > div,
  .stSlider > div,
  .stCheckbox > div,
  .stRadio > div,
  .stFileUploader > div {
    border: 2px solid var(--ink) !important;
    border-radius: 0.9rem !important;
    background: rgba(255,255,255,0.7) !important;
    box-shadow: var(--shadow-brutal-sm);
  }

  .stTextInput input,
  .stTextArea textarea,
  .stNumberInput input,
  .stSelectbox select,
  .stSlider input {
    background: rgba(255,255,255,0.2) !important;
    color: var(--ink) !important;
  }

  .stChatInput {
    border: 2px solid var(--ink) !important;
    border-radius: 1.1rem !important;
    background: rgba(255,255,255,0.8) !important;
    box-shadow: var(--shadow-brutal);
    padding: 0.25rem 0.5rem !important;
  }

  .prompt-card {
    border: 2px solid var(--ink);
    border-radius: 1.1rem;
    background: rgba(255,255,255,0.6);
    box-shadow: var(--shadow-brutal-sm);
    padding: 0.85rem 0.95rem;
    min-height: 96px;
  }

  .prompt-card:hover {
    transform: translate(-2px, -2px);
    box-shadow: 6px 6px 0 0 var(--ink);
  }

  .prompt-card .card-label {
    display: block;
    font-size: 0.72rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--primary);
    margin-bottom: 0.45rem;
    font-weight: 800;
  }

  .prompt-card .card-copy {
    color: var(--ink);
    line-height: 1.5;
    font-size: 0.96rem;
  }

  .sidebar-shell {
    display: flex;
    flex-direction: column;
    gap: 0.7rem;
    padding: 0.2rem 0.1rem 0.6rem;
  }

  .sidebar-block {
    border: 2px solid var(--ink);
    border-radius: 1.1rem;
    background: rgba(255,255,255,0.55);
    box-shadow: var(--shadow-brutal-sm);
    padding: 0.8rem 0.8rem 0.6rem;
  }

  .sidebar-title {
    margin: 0 0 0.5rem;
    font-size: 0.95rem;
    font-weight: 800;
    letter-spacing: 0.06em;
    text-transform: uppercase;
  }

  .tiny-divider {
    border-top: 2px solid var(--ink);
    margin: 0.8rem 0 0.6rem;
  }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def initialise_state() -> None:
    """Create the per-browser-session state used by the chat UI."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "assistant_mode" not in st.session_state:
        st.session_state.assistant_mode = "General Assistant"
    if "use_custom_prompt" not in st.session_state:
        st.session_state.use_custom_prompt = False


def make_markdown_export(messages: list[dict[str, str]]) -> str:
    """Convert a conversation to a plain Markdown transcript."""
    lines = ["# PromptDesk conversation", "", f"Exported: {datetime.now().astimezone().isoformat(timespec='minutes')}", ""]
    for message in messages:
        role = "You" if message["role"] == "user" else "PromptDesk"
        lines.extend([f"## {role}", "", message["content"], ""])
    return "\n".join(lines).rstrip() + "\n"


def make_json_export(messages: list[dict[str, str]]) -> str:
    """Convert a conversation to a portable JSON file."""
    payload: dict[str, Any] = {
        "product": "PromptDesk",
        "exported_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "messages": messages,
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


initialise_state()

# -- Sidebar: configuration and session tools ---------------------------------
with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-shell">
          <div class="sidebar-block">
            <div class="brand-kicker">Study hall</div>
            <div class="sidebar-title">PromptDesk</div>
            <div class="tiny-note">A focused chat space for thinking, learning, and building.</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### Assistant")
    mode_names = list(ASSISTANT_MODES.keys())
    selected_mode = st.selectbox(
        "Choose a mode",
        options=mode_names,
        key="assistant_mode",
        help="Each mode provides a different set of starting instructions to the model.",
    )
    custom_enabled = st.checkbox("Customize system instructions", key="use_custom_prompt")
    if custom_enabled:
        custom_prompt = st.text_area(
            "System instructions",
            value=st.session_state.get("custom_system_prompt", ASSISTANT_MODES[selected_mode]),
            key="custom_system_prompt",
            height=150,
            help="These instructions guide the assistant. Do not put secrets here.",
        )
        active_system_prompt = custom_prompt.strip() or ASSISTANT_MODES[selected_mode]
    else:
        active_system_prompt = ASSISTANT_MODES[selected_mode]

    st.markdown("### Model settings")
    model_ids = list(MODEL_OPTIONS.values())
    env_model = DEFAULT_MODEL_ID if DEFAULT_MODEL_ID in model_ids else model_ids[0]
    default_model_label = next(label for label, model_id in MODEL_OPTIONS.items() if model_id == env_model)
    chosen_model_label = st.selectbox(
        "Groq model",
        options=list(MODEL_OPTIONS.keys()),
        index=list(MODEL_OPTIONS.keys()).index(default_model_label),
        help="The selected model must be enabled for your Groq account.",
    )
    chosen_model = MODEL_OPTIONS[chosen_model_label]
    temperature = st.slider(
        "Creativity (temperature)",
        min_value=0.0,
        max_value=1.0,
        value=0.4,
        step=0.1,
        help="Lower values are usually more predictable; higher values allow more variation.",
    )
    max_tokens = st.slider(
        "Maximum response length",
        min_value=256,
        max_value=4096,
        value=1024,
        step=256,
        help="This is the upper limit for generated output tokens, not a word count.",
    )

    st.divider()
    st.markdown("### API key")
    environment_key = get_api_key()
    session_key = st.session_state.get("session_api_key", "")
    active_api_key = environment_key or session_key

    if active_api_key:
        source = "environment / Streamlit secrets" if environment_key else "this browser session"
        st.success(f"API key configured via {source}.")
        if session_key and not environment_key:
            if st.button("Forget session key", use_container_width=True):
                st.session_state.pop("session_api_key", None)
                st.rerun()
    else:
        st.caption("Use a key from GroqCloud. A key entered here is kept in session memory only.")
        with st.form("api_key_form", clear_on_submit=True):
            entered_key = st.text_input("Groq API key", type="password", placeholder="gsk_…")
            save_key = st.form_submit_button("Use key for this session", use_container_width=True)
        if save_key:
            if entered_key.strip():
                st.session_state.session_api_key = entered_key.strip()
                st.rerun()
            else:
                st.warning("Paste your API key, or configure GROQ_API_KEY in your .env file.")

    st.divider()
    st.markdown("### Conversation")
    st.caption(f"{len(st.session_state.messages)} messages in this session")
    if st.button("＋ New conversation", use_container_width=True):
        st.session_state.messages = []
        st.session_state.pop("suggested_prompt", None)
        st.rerun()

    if st.session_state.messages:
        st.download_button(
            "Export as Markdown",
            data=make_markdown_export(st.session_state.messages),
            file_name="promptdesk_conversation.md",
            mime="text/markdown",
            use_container_width=True,
        )
        st.download_button(
            "Export as JSON",
            data=make_json_export(st.session_state.messages),
            file_name="promptdesk_conversation.json",
            mime="application/json",
            use_container_width=True,
        )

    st.markdown("<div class='tiny-note'>Prototype scope: one browser session, no accounts, and no database.</div>", unsafe_allow_html=True)

# -- Main workspace ------------------------------------------------------------
st.markdown(
    """
    <div class="study-shell">
      <div class='brand-kicker'>Study hall</div>
      <h1 class='hero-title'>Make space for better answers.</h1>
      <div class='hero-subtitle'>Ask questions, explore ideas, learn concepts, or get help with code. PromptDesk keeps the current conversation in context and lets you tune how the assistant responds.</div>
      <div class='meta-row'>
        <span class='meta-badge'>Live context</span>
        <span class='meta-badge'>Smart prompts</span>
        <span class='meta-badge'>Export-ready notes</span>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

if not (get_api_key() or st.session_state.get("session_api_key", "")):
    st.info("To start chatting, add a Groq API key in the sidebar or configure `GROQ_API_KEY` in a local `.env` file.")

# Render all successful messages from the current Streamlit session.
for item in st.session_state.messages:
    with st.chat_message(item["role"]):
        st.markdown(item["content"])

# A few carefully chosen first-run examples help a new user understand the product.
if not st.session_state.messages:
    starter_prompts = [
        ("Learn something", "Explain recursion using a simple analogy and a small code example."),
        ("Build something", "Help me plan a beginner-friendly Python project I can complete in one week."),
        ("Improve a draft", "Give me a practical checklist for writing a clear and professional email."),
    ]
    st.markdown("<div class='brand-kicker'>Try a starting prompt</div>", unsafe_allow_html=True)
    prompt_columns = st.columns(3)
    for col, (label, sample) in zip(prompt_columns, starter_prompts):
        with col:
            st.markdown(
                f"""
                <div class='prompt-card'>
                  <span class='card-label'>{label}</span>
                  <div class='card-copy'>{sample}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button(
                "Use prompt",
                use_container_width=True,
                help=sample,
                disabled=not bool(get_api_key() or st.session_state.get("session_api_key", "")),
            ):
                st.session_state.suggested_prompt = sample
                st.rerun()

prompt = st.chat_input(
    "Message PromptDesk…",
    disabled=not bool(get_api_key() or st.session_state.get("session_api_key", "")),
)
if st.session_state.get("suggested_prompt"):
    prompt = st.session_state.pop("suggested_prompt")

if prompt and prompt.strip():
    user_text = prompt.strip()
    try:
        service = ChatbotService(api_key=get_api_key() or st.session_state.get("session_api_key", ""))
        with st.spinner("PromptDesk is thinking…"):
            answer = service.reply(
                history=st.session_state.messages,
                user_message=user_text,
                model=chosen_model,
                system_prompt=active_system_prompt,
                temperature=temperature,
                max_tokens=max_tokens,
                max_history_messages=MAX_HISTORY_MESSAGES,
            )
        # Store messages only when the API call succeeds, so history stays consistent.
        st.session_state.messages.extend(
            [
                {"role": "user", "content": user_text},
                {"role": "assistant", "content": answer},
            ]
        )
        st.rerun()
    except ChatbotError as exc:
        st.error(str(exc))
    except Exception:
        # Avoid displaying raw traceback details in the user-facing interface.
        st.error("Something unexpected went wrong. Check your setup and terminal output, then try again.")

with st.expander("How PromptDesk handles your conversation"):
    st.write(
        "Conversation messages live in Streamlit session state while this session is active. "
        "They are sent to the selected Groq model when you ask a question. The system instructions, "
        "model selection, and temperature are not added to the visible conversation transcript. "
        "This learning project does not include login, a database, or long-term conversation storage."
    )
