# PromptDesk delivery checklist

## Before demo day

- [ ] Confirm Python 3.10+ is installed.
- [ ] Create and activate `.venv`.
- [ ] Install dependencies with `pip install -r requirements.txt`.
- [ ] Add a valid Groq key locally; never commit it.
- [ ] Run `pytest -q`.
- [ ] Run `streamlit run app.py`.
- [ ] Test each assistant mode and at least two models available to the account.
- [ ] Test a new conversation and both export buttons.
- [ ] Test missing/invalid API key behavior.
- [ ] Confirm `.env` and `.streamlit/secrets.toml` are not staged in Git.
- [ ] Explain the request flow: UI → `ChatbotService` → Groq API → UI state.

## Suggested demo sequence (3–5 minutes)

1. Introduce PromptDesk and its four assistant modes.
2. Ask the Study Tutor to explain a difficult concept.
3. Switch to Coding Mentor and ask for a small code example.
4. Adjust the temperature and show the model setting.
5. Export the transcript and create a new conversation.
6. Explain the role-correct message history and one automated test.
