"""Groq API wrapper and conversation-message preparation."""

from __future__ import annotations

from typing import Any, Sequence

from groq import Groq


DEFAULT_SYSTEM_PROMPT = "You are a expert personalised tutor. Who provides best learning pathways."
ALLOWED_HISTORY_ROLES = {"user", "assistant"}


class ChatbotError(RuntimeError):
    """A user-friendly error raised when a chatbot response cannot be generated."""


def build_messages(
    system_prompt: str,
    history: Sequence[dict[str, str]],
    user_message: str,
    max_history_messages: int = 24,
) -> list[dict[str, str]]:
    """Build role-correct messages for the Groq Chat Completions API.

    The system prompt is separate from conversation history. Only user/assistant messages are
    retained in history, and only the most recent configured number of messages are sent.
    """
    prompt = system_prompt.strip() or DEFAULT_SYSTEM_PROMPT
    recent_history: list[dict[str, str]] = []

    for item in history:
        role = item.get("role")
        content = item.get("content")
        if role in ALLOWED_HISTORY_ROLES and isinstance(content, str) and content.strip():
            recent_history.append({"role": role, "content": content})

    if max_history_messages <= 0:
        recent_history = []
    else:
        recent_history = recent_history[-max_history_messages:]

    return [
        {"role": "system", "content": prompt},
        *recent_history,
        {"role": "user", "content": user_message.strip()},
    ]


class ChatbotService:
    """Small service layer that turns a conversation into a Groq model response."""

    def __init__(self, api_key: str | None = None, client: Any | None = None) -> None:
        if client is not None:
            # Dependency injection keeps the service easy to test without API calls.
            self.client = client
        else:
            key = (api_key or "").strip()
            if not key:
                raise ChatbotError(
                    "No Groq API key is configured. Add GROQ_API_KEY to your .env file, "
                    "Streamlit secrets, or enter a key in the sidebar."
                )
            self.client = Groq(api_key=key)

    def reply(
        self,
        history: Sequence[dict[str, str]],
        user_message: str,
        model: str,
        system_prompt: str,
        temperature: float = 0.4,
        max_tokens: int = 1024,
        max_history_messages: int = 24,
    ) -> str:
        """Generate one assistant answer, without mutating the caller's history."""
        if not user_message or not user_message.strip():
            raise ChatbotError("Enter a message before sending.")
        if not model or not model.strip():
            raise ChatbotError("Choose a valid Groq model in the sidebar.")
        if not 0.0 <= temperature <= 2.0:
            raise ChatbotError("Temperature must be between 0 and 2.")
        if max_tokens < 1:
            raise ChatbotError("Maximum response length must be at least 1 token.")

        messages = build_messages(
            system_prompt=system_prompt,
            history=history,
            user_message=user_message,
            max_history_messages=max_history_messages,
        )

        try:
            completion = self.client.chat.completions.create(
                model=model.strip(),
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
        except Exception as exc:
            raise self._friendly_error(exc) from exc

        try:
            answer = completion.choices[0].message.content
        except (AttributeError, IndexError, TypeError) as exc:
            raise ChatbotError(
                "Groq returned an unexpected response. Please try again or select another model."
            ) from exc

        if not isinstance(answer, str) or not answer.strip():
            raise ChatbotError(
                "The model returned an empty response. Please try again or use another model."
            )
        return answer.strip()

    @staticmethod
    def _friendly_error(exc: Exception) -> ChatbotError:
        """Translate common API problems without exposing credentials or tracebacks."""
        error_type = type(exc).__name__
        status_code = getattr(exc, "status_code", None)

        if error_type == "AuthenticationError" or status_code == 401:
            return ChatbotError(
                "Groq rejected the API key. Check that it is correct and still active, then try again."
            )
        if error_type == "RateLimitError" or status_code == 429:
            return ChatbotError(
                "Groq rate limit or quota reached. Wait briefly, check your GroqCloud usage, and retry."
            )
        if error_type == "APIConnectionError" or "Timeout" in error_type or "Connection" in error_type:
            return ChatbotError(
                "Could not connect to Groq. Check your internet connection and try again."
            )
        if status_code == 400:
            return ChatbotError(
                "Groq rejected this request. Check that the selected model is available and supports "
                "the requested settings."
            )
        try:
            numeric_status = int(status_code) if status_code is not None else None
        except (TypeError, ValueError):
            numeric_status = None
        if numeric_status is not None and numeric_status >= 500:
            return ChatbotError(
                "Groq is temporarily experiencing a server problem. Try again in a little while."
            )
        return ChatbotError(
            "The chatbot request failed. Verify the model and API settings, then try again. "
            f"Error type: {error_type}."
        )
