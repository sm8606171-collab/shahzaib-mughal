"""
Thin wrapper around Gemini's embedding API, using the current `google-genai`
SDK (the old `google-generativeai` package is deprecated and does not
reliably support the newer "AQ." format API keys).
"""
import numpy as np
from google.genai import types

from app.config import get_settings
from app.rag.gemini_client import get_client

settings = get_settings()


def embed_texts(texts: list[str], task_type: str = "RETRIEVAL_DOCUMENT") -> np.ndarray:
    """Embeds a list of texts and returns a (n, dim) float32 numpy array."""
    client = get_client()
    vectors = []
    for t in texts:
        resp = client.models.embed_content(
            model=settings.GEMINI_EMBEDDING_MODEL,
            contents=t,
            config=types.EmbedContentConfig(task_type=task_type),
        )
        vectors.append(resp.embeddings[0].values)
    return np.array(vectors, dtype="float32")


def embed_query(text: str) -> np.ndarray:
    client = get_client()
    resp = client.models.embed_content(
        model=settings.GEMINI_EMBEDDING_MODEL,
        contents=text,
        config=types.EmbedContentConfig(task_type="RETRIEVAL_QUERY"),
    )
    return np.array([resp.embeddings[0].values], dtype="float32")
