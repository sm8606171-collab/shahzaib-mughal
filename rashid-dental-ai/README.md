# Rashid Dental Clinic — AI Assistant

An AI chatbot for Rashid Dental Clinic that answers clinic questions from a
verified Markdown knowledge base (RAG), collects appointment requests, shows
its sources, and refuses to diagnose or recommend medication.

## Project Structure

```
rashid-dental-ai/
├── backend/
│   ├── app/
│   │   ├── main.py              FastAPI app entrypoint
│   │   ├── config.py            Settings (env vars)
│   │   ├── database.py          SQLAlchemy engine/session
│   │   ├── models.py            Appointment DB model
│   │   ├── schemas.py           Pydantic request/response models
│   │   ├── rag/
│   │   │   ├── loader.py        Markdown file loader
│   │   │   ├── chunker.py       Heading-based chunking
│   │   │   ├── embeddings.py    Gemini embeddings wrapper
│   │   │   ├── vectorstore.py   FAISS index wrapper
│   │   │   └── pipeline.py      Retrieval + generation pipeline
│   │   ├── safety/
│   │   │   └── guardrails.py    Emergency/diagnosis/injection detection
│   │   ├── session/
│   │   │   └── manager.py       In-memory conversation sessions
│   │   └── routers/
│   │       ├── chat.py          POST /chat
│   │       └── appointments.py  POST /appointments, status, admin list
│   ├── knowledge_base/          10 Markdown source-of-truth files
│   ├── requirements.txt
│   ├── .env.example
│   ├── build_index.py           Optional: pre-build the FAISS index
│   └── render.yaml
├── frontend/
│   ├── index.html               Demo website with widget embedded
│   ├── widget.js                Chatbot widget logic
│   ├── widget.css               Chatbot widget styling
│   └── render.yaml
└── docs/
    ├── ARCHITECTURE.md
    ├── TESTING_REPORT.md
    ├── SAFETY.md
    ├── LIMITATIONS.md
    └── SETUP_LAPTOP.md
```

## Quick Start (local)

See `docs/SETUP_LAPTOP.md` for a full, step-by-step guide (installing Python,
opening the project, running the server). Short version:

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # then edit .env and add your GEMINI_API_KEY
uvicorn app.main:app --reload
```

Then open `frontend/index.html` directly in your browser (or serve it with
any static server) — the chat bubble in the bottom-right corner talks to
`http://localhost:8000` by default.

## Deployment (free tier)

| Component               | Suggested platform          |
|-------------------------|------------------------------|
| Backend (FastAPI)       | Render — Free Web Service    |
| Frontend (widget/site)  | Render — Static Site         |
| Appointment database    | Neon — Free PostgreSQL       |
| Embeddings + generation | Gemini API — free tier       |

1. Push this repo to GitHub (see `docs/SETUP_LAPTOP.md` for git steps).
2. Create a Neon Postgres database, copy its connection string.
3. In Render, create a **Web Service** from the `backend/` folder using
   `backend/render.yaml`, and set the environment variables:
   `GEMINI_API_KEY`, `DATABASE_URL` (Neon string), `ADMIN_API_KEY`,
   `CORS_ORIGINS` (your frontend's Render URL).
4. In Render, create a **Static Site** from the `frontend/` folder.
5. In `frontend/index.html`, set `window.RDC_CHAT_CONFIG.backendUrl` to your
   deployed backend URL, commit, and redeploy the static site.

## Important

Every fact currently in `backend/knowledge_base/*.md` is **demo data** and
must be replaced with clinic-verified information before real patients use
this chatbot. See the `<!-- STATUS -->` comment at the top of each file.
