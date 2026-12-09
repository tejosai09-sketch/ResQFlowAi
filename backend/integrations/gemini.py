"""Gemini API client wrapper with structured output and fallback handling."""

import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types
from core.config import get_settings

# Load .env from project root if present without overriding existing env vars
_ROOT_ENV = Path(__file__).resolve().parent.parent.parent / ".env"
if _ROOT_ENV.exists():
    load_dotenv(_ROOT_ENV, override=False)

DEFAULT_MODEL = "gemini-3.5-flash-lite"


class GeminiClient:
    """Wrapper around Google GenAI SDK with safe fallback handling."""

    def __init__(self) -> None:
        raw_key = os.getenv("GEMINI_API_KEY", "").strip()
        self._api_key = raw_key if raw_key and raw_key != "GEMINI_API_KEY" else ""
        settings = get_settings()
        configured_model = os.getenv("GEMINI_MODEL", DEFAULT_MODEL).strip()
        # Fallback if legacy model name is configured
        self._model = (
            DEFAULT_MODEL
            if configured_model in {"", "gemini-2.5-flash"}
            else configured_model
        )
        self._client = (
            genai.Client(
                api_key=self._api_key,
                http_options=types.HttpOptions(
                    timeout=max(1000, int(settings.external_http_timeout_seconds * 1000))
                ),
            )
            if self._api_key
            else None
        )

    @property
    def is_configured(self) -> bool:
        return self._client is not None

    def generate_brief(self, prompt: str, fallback: str) -> tuple[str, bool]:
        """Generate a concise operational brief. Returns (text, used_live_gemini)."""
        if not self._client:
            return fallback, False
        try:
            response = self._client.models.generate_content(
                model=self._model,
                contents=prompt,
            )
            text = (response.text or "").strip()
            return (text if text else fallback), bool(text)
        except Exception:
            return fallback, False
