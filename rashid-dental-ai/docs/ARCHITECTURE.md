# Application Architecture

## High-Level Diagram

```
                        ┌────────────────────────────┐
                        │     Clinic Website          │
                        │  (frontend/index.html)      │
                        │                              │
                        │   widget.js + widget.css     │
                        └───────────────┬──────────────┘
                                        │ fetch() POST /chat
                                        │ fetch() POST /appointments
                                        ▼
                        ┌────────────────────────────┐
                        │        FastAPI Backend       │
                        │        (backend/app)         │
                        │                              │
                        │  ┌────────────────────────┐  │
                        │  │ routers/chat.py         │  │
                        │  │  - guardrails (regex)   │  │──┐
                        │  │  - session lookup       │  │  │
                        │  │  - calls RAG pipeline   │  │  │
                        │  └────────────────────────┘  │  │
                        │                              │  │
                        │  ┌────────────────────────┐  │  │
                        │  │ routers/appointments.py │  │  │
                        │  │  - validation           │  │  │
                        │  │  - writes to DB          │  │  │
                        │  └───────────┬────────────┘  │  │
                        └──────────────┼───────────────┘  │
                                       │                   │
                    ┌──────────────────┘                   │
                    ▼                                      ▼
        ┌───────────────────────┐             ┌───────────────────────────┐
        │  Postgres (Neon) /     │             │   RAG Pipeline             │
        │  SQLite (local)        │             │   (app/rag/*)              │
        │  appointment_requests  │             │                            │
        └───────────────────────┘             │  loader -> chunker          │
                                               │  -> embeddings (Gemini)     │
                                               │  -> FAISS vector store      │
                                               │  -> retrieve top-k chunks   │
                                               │  -> Gemini chat generation  │
                                               └──────────────┬─────────────┘
                                                              │
                                                              ▼
                                               ┌───────────────────────────┐
                                               │ knowledge_base/*.md        │
                                               │ (source of truth, verified │
                                               │ by clinic staff)           │
                                               └───────────────────────────┘
```

## Request Flow: `POST /chat`

1. Frontend widget sends `{session_id, message}`.
2. Backend runs deterministic guardrails first (emergency keywords,
   diagnosis-request keywords, prompt-injection patterns) — these can
   short-circuit the response before any LLM call.
3. If none trigger, the message is embedded (Gemini embeddings) and searched
   against the FAISS index built from the Markdown knowledge base.
4. Matching chunks (above a similarity threshold) + short conversation
   history are sent to Gemini with a strict system prompt.
5. The reply, its sources, and follow-up suggested questions are returned
   and rendered in the widget.

## Request Flow: `POST /appointments`

1. Widget shows a small form (name, phone, service, preferred date/time).
2. Backend validates input (regex on name/phone, length limits).
3. A row is inserted into `appointment_requests` with a generated reference
   code; only the reference code + session_id can later be used to check
   status, so one patient cannot query another's request.

## Why FAISS instead of a hosted vector DB?

For a small, static knowledge base (10 files) an in-process FAISS index is
simpler, free, and fast enough — it's rebuilt from Markdown at startup (or
via `build_index.py`), so there's no separate vector database service to
operate or pay for.
