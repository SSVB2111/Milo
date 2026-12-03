# PromptDesk — AI Chat Workspace

A small, polished chatbot web app built from the Groq-powered `Chatbot` prototype in `ChatBot_1.ipynb`. PromptDesk is intentionally scoped as a project a fresh intern can build, test, demonstrate, and explain in a one-month internship.

## What it does

- **Conversational chat:** sends messages to a Groq-hosted language model and retains recent user/assistant messages in the current Streamlit session.
- **Four assistant modes:** General Assistant, Coding Mentor, Study Tutor, and Writing Coach.
- **Configurable generation:** select a model, tune temperature, and set the maximum output length.
- **Custom instructions:** replace a built-in mode prompt for a more tailored assistant.
- **Conversation export:** download the current conversation as Markdown or JSON.
- **Starter prompts:** examples help a first-time user try the product.
- **Safer API-key handling:** use a local `.env`, Streamlit secrets, or enter a key for the current session. Keys are not written to the project files.
- **Clear error messages:** authentication, rate-limit, connection, and invalid-request errors are converted into user-friendly guidance.
- **Unit tests:** test message roles, history trimming, and service behavior without making a real API request.

## Technology

- Python 3.10 or newer
- Streamlit for the web interface
- Groq Python SDK for model API calls
- `python-dotenv` for local environment configuration
- `pytest` for unit tests

## Project layout

```text
promptdesk/
├── app.py                    # Streamlit interface and session state
├── requirements.txt          # All Python dependencies
├── .env.example              # Safe configuration template (no real key)
├── .gitignore                # Prevents secrets and generated files being committed
├── README.md                 # Setup, usage, and internship plan
├── chatbot/
│   ├── __init__.py
│   ├── config.py             # Models, assistant modes, environment settings
│   └── service.py            # Message preparation and Groq API integration
├── tests/
│   └── test_service.py       # Offline unit tests
└── .streamlit/
    └── config.toml           # Basic application theme
```

## Run it locally (Windows PowerShell)

### 1. Install Python

Use Python 3.10 or newer. Check it in PowerShell:

```powershell
py --version
```

### 2. Create and activate a virtual environment

Open PowerShell in the `promptdesk` project directory:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation due to its execution policy, use Command Prompt and run:

```bat
.venv\Scripts\activate.bat
```

### 3. Install the dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure your Groq API key

1. Create an API key in your [GroqCloud Console](https://console.groq.com/keys).
2. Copy `.env.example` to a new file named `.env` in the project root.
3. Open `.env` and replace the placeholder value:

```dotenv
GROQ_API_KEY=your_actual_key_here
GROQ_MODEL=openai/gpt-oss-20b
```

Do not put quotes around the key unless the value genuinely requires them. Do not paste a real key into `app.py`, `config.py`, a notebook comment, or GitHub. The `.gitignore` file excludes `.env`.

**Alternative:** Start the app without a `.env` key and enter a key in the sidebar. This keeps it in the current Streamlit session only; it is not saved to a file. For deployment, Streamlit secrets can be configured in `.streamlit/secrets.toml` (never commit that file):

```toml
GROQ_API_KEY = "your_actual_key_here"
```

### 5. Start the app

```powershell
streamlit run app.py
```

Streamlit will print a local URL, usually `http://localhost:8501`. Open that URL in your browser.

### 6. Run the tests

Stop the app if needed, then run:

```powershell
pytest -q
```

These tests do not call Groq and do not require an API key.

## Model configuration

The app includes these model IDs as starting choices:

- `openai/gpt-oss-20b` — default option
- `openai/gpt-oss-120b`
- `qwen/qwen3.8-27b`

Model availability and limits can change and may vary by account. Confirm the IDs currently available to your account in the [official Groq supported models catalogue](https://console.groq.com/docs/models). If a model is unavailable, select another in the sidebar or update `MODEL_OPTIONS` in `chatbot/config.py`. The optional `GROQ_MODEL` variable sets the default only when its ID is included in the app's model list.

## How the app works

1. The user types a message in Streamlit.
2. `app.py` gathers the selected mode, system instructions, model, temperature, and output limit.
3. `ChatbotService` assembles a message array with a separate `system` message, followed by the recent conversation and the new `user` message.
4. The service calls Groq's Chat Completions API.
5. On success, the UI stores both the user message and the assistant response in Streamlit session state and rerenders the conversation.
6. The user can export the current transcript or clear it to start a new conversation.

## What was improved from the notebook

The notebook is a useful proof of concept, but PromptDesk separates the interface and API logic. It also fixes important conversation issues:

- System instructions are sent with role `system`, not as a user message.
- Assistant replies are retained with role `assistant`, not role `user`.
- Chat clearing resets the Streamlit conversation state instead of calling the missing `Chatbot.reset()` method.
- An unsuccessful API call does not add a partial exchange to the conversation history.
- The app handles missing keys and common API errors, validates input, and limits how much recent history is sent.
- API credentials are not hardcoded in source code.

## One-month internship plan

### Week 1 — Understand and stabilize the prototype

- Read the notebook and understand roles, message history, model selection, temperature, and API keys.
- Set up Python, a virtual environment, Git, and the dependency file.
- Implement and test `ChatbotService` independently of the UI.
- Demonstrate a reliable one-turn API call.

**Deliverable:** clean Python service with role-correct messages and safe configuration.

### Week 2 — Build the user interface

- Build the Streamlit layout and chat-message rendering.
- Add assistant modes, model settings, a loading state, and input validation.
- Add clear conversation and useful API error messages.

**Deliverable:** working multi-turn chatbot with a coherent interface.

### Week 3 — Product polish and quality

- Add custom instructions, starter prompts, and Markdown/JSON export.
- Add unit tests for message construction, history limits, and service behavior.
- Test missing/invalid keys, unsupported models, rate limits, empty inputs, and long conversations.

**Deliverable:** testable MVP with documented setup and troubleshooting.

### Week 4 — Demo, documentation, and handover

- Ask a few people to try the app and record usability issues.
- Fix bugs, verify the README on a clean environment, and prepare a short demo.
- Document limitations, known issues, and next steps; make sure no secret is committed.

**Deliverable:** a reproducible local app, a test suite, setup guide, and demo checklist.

## Intentional MVP limitations

This is a learning project, not a production multi-user service. It has no login, database, long-term conversation storage, retrieval-augmented generation (RAG), document upload, web search integration, or admin panel. Conversation state can disappear when the Streamlit session ends. Responses may be incorrect; verify important information independently. Add features only after the core chat works reliably.

## Possible next steps after the internship

1. Add persistent chats with SQLite or PostgreSQL.
2. Add a small conversation list and rename/delete actions.
3. Add streaming responses after the basic request flow is stable.
4. Add file-based RAG only if there is a clear use case, with citations to retrieved passages.
5. Deploy with server-side secrets and appropriate usage limits.

Do not add authentication, a database, RAG, or multiple services just to make the project look larger. The goal is a small, reliable product that its author can explain line by line.
