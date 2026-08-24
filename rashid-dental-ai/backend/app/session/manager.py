"""
Simple in-memory session store for conversation context.

LIMITATION (see LIMITATIONS.md): this is per-process memory. On Render's
free tier the process can restart or scale to zero, which clears sessions.
For a classroom/demo project this is acceptable; production use would need
Redis or a database-backed session store.
"""
import time
import uuid
from threading import Lock

from app.config import get_settings

settings = get_settings()

_sessions: dict[str, dict] = {}
_lock = Lock()

SESSION_TTL_SECONDS = 60 * 60 * 2  # 2 hours


def create_session() -> str:
    session_id = str(uuid.uuid4())
    with _lock:
        _sessions[session_id] = {"history": [], "last_seen": time.time()}
    return session_id


def get_or_create(session_id: str | None) -> str:
    with _lock:
        if session_id and session_id in _sessions:
            _sessions[session_id]["last_seen"] = time.time()
            return session_id
    return create_session()


def append_message(session_id: str, role: str, content: str):
    with _lock:
        if session_id not in _sessions:
            _sessions[session_id] = {"history": [], "last_seen": time.time()}
        history = _sessions[session_id]["history"]
        history.append({"role": role, "content": content})
        if len(history) > settings.SESSION_HISTORY_LIMIT:
            del history[: len(history) - settings.SESSION_HISTORY_LIMIT]
        _sessions[session_id]["last_seen"] = time.time()


def get_history(session_id: str) -> list[dict]:
    with _lock:
        return list(_sessions.get(session_id, {}).get("history", []))


def cleanup_expired():
    now = time.time()
    with _lock:
        expired = [sid for sid, s in _sessions.items() if now - s["last_seen"] > SESSION_TTL_SECONDS]
        for sid in expired:
            del _sessions[sid]
