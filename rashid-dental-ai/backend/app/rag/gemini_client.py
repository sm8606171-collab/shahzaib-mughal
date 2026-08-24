"""
Single shared google-genai Client instance. Using the current `google-genai`
SDK (not the older/deprecated `google-generativeai` package) so that both
the new "Auth key" (AQ....) and legacy "Standard key" (AIza...) formats work.
"""
from google import genai

from app.config import get_settings

_client = None


def get_client() -> genai.Client:
    global _client
    if _client is None:
        settings = get_settings()
        _client = genai.Client(api_key=settings.GEMINI_API_KEY)
    return _client
