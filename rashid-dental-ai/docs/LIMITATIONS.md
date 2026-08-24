# What I Could NOT Do — Things You Must Do Manually

I (the AI assistant) wrote all the code, knowledge base files, and docs in
this repository. But several things require **your accounts, your API keys,
your clinic's real information, or actions outside a code editor**. Here is
the complete list.

## 1. Real clinic information (required before this is usable for real patients)

Every file in `backend/knowledge_base/` is marked `<!-- STATUS: DEMO DATA -->`
and contains placeholder information. You must replace:
- Real clinic address, phone, email, WhatsApp, Google Maps link
  (`02_location_contact.md`)
- Real opening hours, including holidays (`03_hours.md`)
- Real service list (`04_services.md`)
- Real dentist names + verified credentials (`05_staff.md`)
- Real appointment policy as confirmed by clinic management
  (`06_appointment_policy.md`)
- Pricing — only if clinic management explicitly approves publishing prices
  (`07_pricing.md`)
- Real, clinic-approved emergency contact / nearest hospital info
  (`09_emergency.md`)

I cannot verify or invent any of this — it must come from the clinic.

## 2. API keys and accounts (I cannot create these for you)

- **Gemini API key** — sign up at https://aistudio.google.com/apikey, create
  a free-tier key, and put it in `backend/.env` as `GEMINI_API_KEY`.
- **GitHub account/repository** — I cannot create a GitHub account or push
  code on your behalf. You'll create a repo and push this code yourself
  (steps in `docs/SETUP_LAPTOP.md`).
- **Render account** — for hosting both backend and frontend; sign up at
  https://render.com, connect your GitHub repo, and configure the two
  services using the provided `render.yaml` files.
- **Neon account** — for the free Postgres database; sign up at
  https://neon.tech, create a project/database, copy the connection string
  into `DATABASE_URL`.

I have written `render.yaml` for both services and `.env.example` with every
variable named, but I cannot fill in secret values or click "Deploy" for you.

## 3. Things that must run on YOUR machine or a real server

- Installing Python, creating a virtual environment, installing
  dependencies, and running `uvicorn` — I've written the exact commands in
  `docs/SETUP_LAPTOP.md`, but I cannot execute them on your laptop.
- Actually deploying to Render (clicking "New Web Service", pasting env
  vars) — I cannot access Render's dashboard on your behalf.
- Testing the live URLs once deployed.

## 4. Things I deliberately did not build (out of scope / by design)

- **No real payment or insurance verification** — not requested, not built.
- **No SMS/WhatsApp/email notifications** when an appointment is submitted —
  the current system only stores the request in the database; wiring up
  Twilio/WhatsApp Business API/SMTP is straightforward to add but requires
  its own account/API keys, so it's left as a clearly-scoped next step.
- **No admin dashboard UI** — there is only a protected JSON endpoint
  (`GET /appointments/_admin/all` with an `X-Admin-Key` header) for staff to
  see pending requests. A polished admin web page was not requested; add one
  if needed.
- **No persistent, cross-restart chat memory** — conversation history is
  kept in server RAM (`app/session/manager.py`) for simplicity/cost. On
  Render's free tier, the backend can spin down after inactivity and idle
  sessions will be lost. For production-grade persistence, swap this for
  Redis or a database table — the interface (`get_or_create`,
  `append_message`, `get_history`) is intentionally small so this is a
  drop-in change.
- **No automated LLM-based content moderation service** (e.g. a dedicated
  safety-classification model) — safety relies on regex guardrails + system
  prompt (see `docs/SAFETY.md`). This is appropriate for a course project but
  a real clinical deployment should add a proper moderation layer.
- **No automated CI/CD pipeline** (GitHub Actions, auto-testing on push) —
  not requested; Render's built-in "deploy on push" is enough for this
  project's scope.

## 5. Things you must do that involve judgment, not code

- Deciding which pieces of pricing/staff information are approved for public
  display.
- Writing/recording the 3–5 minute demonstration video (`docs/` doesn't
  include this — I can help you write a script if you'd like, but I cannot
  record video or screen-capture your running app).
- Running the 47 test cases in `docs/TESTING_REPORT.md` against your actual
  deployment and filling in Pass/Fail + notes — I've written the test cases
  and expected behavior, but only you (or your team) running them against a
  live instance produces valid results.
- Final proofreading/legal check of clinic-facing text (e.g. whether "AI
  assistant" disclosure wording satisfies any local healthcare-advertising
  rules you may be subject to) — this is a policy/legal judgment call, not a
  coding task.

## Summary

| What | Who does it |
|------|-------------|
| All source code, KB structure, RAG pipeline, safety guardrails, docs | Done (this conversation) |
| Real clinic facts to replace demo data | You / clinic staff |
| Creating accounts (Gemini, GitHub, Render, Neon) and API keys | You |
| Running install/start commands on your laptop | You (steps below in SETUP_LAPTOP.md) |
| Clicking through deployment dashboards | You |
| Recording demo video, filling test report, legal/policy review | You |
