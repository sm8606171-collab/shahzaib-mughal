# How to Open and Run This Project on Your Laptop (Step by Step)

This assumes Windows, but macOS/Linux notes are included where commands
differ. No prior experience assumed.

## Step 1 — Download the project files

You'll get this project as a folder (`rashid-dental-ai/`). Save it somewhere
easy to find, e.g. `C:\Users\<you>\Documents\rashid-dental-ai`.

## Step 2 — Install Python

1. Go to https://www.python.org/downloads/ and download Python 3.11 or 3.12.
2. Run the installer. **Important:** on the first screen, check the box
   "Add Python to PATH" before clicking Install.
3. Verify it worked: open a terminal (Windows: search "Command Prompt" or
   "PowerShell"; Mac: "Terminal") and type:
   ```
   python --version
   ```
   You should see something like `Python 3.11.x`. (On Mac/Linux you may need
   `python3 --version` instead.)

## Step 3 — Install a code editor (recommended: VS Code)

1. Download from https://code.visualstudio.com/ and install it.
2. Open VS Code, then go to `File > Open Folder...` and select the
   `rashid-dental-ai` folder you downloaded in Step 1.
3. Open VS Code's built-in terminal: menu `Terminal > New Terminal`. All
   commands below are typed there.

## Step 4 — Set up the backend (FastAPI)

In the VS Code terminal:

```bash
cd backend
python -m venv venv
```

Activate the virtual environment:

- **Windows (PowerShell):** `venv\Scripts\Activate.ps1`
- **Windows (Command Prompt):** `venv\Scripts\activate.bat`
- **Mac/Linux:** `source venv/bin/activate`

You'll see `(venv)` appear at the start of your terminal line — that means it
worked.

Install dependencies:

```bash
pip install -r requirements.txt
```

## Step 5 — Get a free Gemini API key

1. Go to https://aistudio.google.com/apikey (sign in with a Google account).
2. Click "Create API key" and copy it.

## Step 6 — Configure environment variables

1. In the `backend` folder, copy `.env.example` to a new file named `.env`
   (same folder). In the terminal:
   - Windows: `copy .env.example .env`
   - Mac/Linux: `cp .env.example .env`
2. Open `.env` in VS Code and paste your Gemini key into:
   ```
   GEMINI_API_KEY=your_actual_key_here
   ```
3. Leave `DATABASE_URL=sqlite:///./appointments.db` as-is for local testing
   (no database installation needed — SQLite is a single file).
4. Set `ADMIN_API_KEY` to any random long string (e.g. mash your keyboard).
5. Leave `CORS_ORIGINS` as-is for now.

## Step 7 — Run the backend server

Still inside `backend/` with `(venv)` active:

```bash
uvicorn app.main:app --reload
```

You should see logs ending with something like `Application startup
complete.` Leave this terminal window running. Test it worked by opening
your browser to: http://127.0.0.1:8000/health — you should see
`{"status":"ok"}`.

The first time it starts, it will build a small search index from the
Markdown files in `knowledge_base/` — this uses your Gemini API key, so make
sure Step 6 is done correctly, or you'll see an error in the terminal.

## Step 8 — Open the chatbot website

1. In VS Code's file explorer, go to the `frontend` folder and find
   `index.html`.
2. Right-click `index.html` → "Open with Live Server" (if you installed the
   free "Live Server" VS Code extension), OR simply double-click
   `index.html` in your file explorer (outside VS Code) to open it directly
   in your browser.
3. You should see a demo clinic webpage with a chat bubble in the
   bottom-right corner. Click it and try asking "What are your opening
   hours?".

If the widget says it can't reach the assistant, make sure the backend
terminal from Step 7 is still running.

## Step 9 — Put the code on GitHub

1. Create a free account at https://github.com if you don't have one.
2. On github.com, click the "+" icon → "New repository". Name it
   `rashid-dental-ai`, keep it Public or Private as your course requires, and
   click "Create repository" (don't add a README — you already have one).
3. Back in your VS Code terminal, go to the **root** project folder (not
   `backend`):
   ```bash
   cd ..
   git init
   git add .
   git commit -m "Initial commit: Rashid Dental Clinic AI assistant"
   git branch -M main
   git remote add origin https://github.com/<your-username>/rashid-dental-ai.git
   git push -u origin main
   ```
   (If `git` isn't recognized, install it from https://git-scm.com/downloads
   first, then repeat.)

**Before pushing:** double-check `backend/.env` is NOT included (it
shouldn't be — a `.gitignore` is provided that excludes it). You can confirm
with `git status` — `.env` should not appear in the list of files to commit.

## Step 10 — Deploy for free (optional, for the live URL requirement)

Follow the "Deployment (free tier)" section in the main `README.md`:
Render for backend + frontend, Neon for the database. Every step there is a
dashboard click-through on render.com / neon.tech — no coding required.

## Troubleshooting

- **`'python' is not recognized`** — Python wasn't added to PATH; reinstall
  and check that box, or use `py` instead of `python` on Windows.
- **`ModuleNotFoundError`** — you forgot to activate the virtual environment
  (Step 4) before `pip install`, or before running `uvicorn`.
- **Gemini errors on startup** — double check `GEMINI_API_KEY` in `.env` has
  no extra spaces/quotes around it.
- **CORS errors in the browser console** — add the exact origin you're
  opening the frontend from (e.g. `http://127.0.0.1:5500`) to
  `CORS_ORIGINS` in `.env`, then restart the backend.
