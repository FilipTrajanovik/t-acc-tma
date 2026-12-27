# MY ACCOUNT — Telegram Mini App Investment Platform

A Telegram Mini App + bot for managing child investment accounts. Three roles —
owner, superadmin, admin — manage clients who view their balance, download
documents, and request withdrawals (blocked while their fee is unpaid).

## Architecture

- **backend/** — FastAPI, Domain-Driven Design layers:
  - `domain/` — entities, value objects (`Money`, `Role`), domain services
    (`WithdrawalPolicy`, `RoleAssignmentPolicy`), repository interfaces. No
    framework imports.
  - `application/` — use cases that orchestrate the domain through those
    interfaces (`CompleteOnboarding`, `RequestWithdrawal`, `AssignRole`, …).
  - `infrastructure/` — adapters: SQLAlchemy repositories, Telegram
    `initData` verification + bot client, Supabase Storage client, JWT
    sessions.
  - `interfaces/` — FastAPI routers and Pydantic schemas, the only
    framework-aware edge.
- **frontend/** — Next.js App Router, a thin UI layer. All business logic
  lives in the backend; the frontend only calls its API.

Data lives in Postgres (Neon). PDF documents live in Supabase Storage,
accessed only via its REST API with a service-role key (no Supabase
client SDK/RLS/auth is used).

## Local setup

### Backend

```
cd backend
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
copy .env.example .env        # fill in DATABASE_URL, TELEGRAM_BOT_TOKEN, SUPABASE_* — JWT_SECRET is already a generated random value
alembic upgrade head
uvicorn app.main:app --reload
```

Run tests (no database needed — domain/use-case tests use in-memory fakes):

```
pytest
```

### Frontend

```
cd frontend
npm install
copy .env.local.example .env.local   # point NEXT_PUBLIC_API_URL at your backend
npm run dev
```

Outside Telegram, the app immediately redirects to the bot's deep link — to
develop locally in a normal browser, inject a `window.Telegram.WebApp` shim
in devtools before loading the page.

## Deployment

- **Frontend → Vercel**: import the repo, set the root directory to
  `frontend`, add `NEXT_PUBLIC_API_URL` (your Railway backend URL, with
  `/api/v1` appended) and `NEXT_PUBLIC_BOT_USERNAME`.
- **Backend → Railway**: new project from this GitHub repo, root directory
  `backend`. Railway's Nixpacks builder auto-detects Python from
  `requirements.txt`; `railway.json` sets the start command (`alembic
  upgrade head && uvicorn ...`). Add a Postgres plugin or point
  `DATABASE_URL` at your existing Neon database, plus `JWT_SECRET`,
  `TELEGRAM_BOT_TOKEN`, `TELEGRAM_BOT_USERNAME`, `TELEGRAM_WEBHOOK_SECRET`,
  `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`, `CORS_ALLOW_ORIGINS` (your
  Vercel URL) as environment variables in the Railway dashboard — never
  commit real values. Railway assigns a public domain under Settings →
  Networking once deployed.
- Render or Fly.io work the same way if you'd rather use one of those
  instead of Railway.

## Known limitations in this pass

- **Phone number capture**: Telegram's `requestContact` only triggers a
  permission prompt in-app; the phone number itself arrives to the **bot**
  as a contact message, not to the Mini App's JavaScript. The onboarding
  screen currently submits a placeholder phone value. To capture the real
  number, add a bot webhook handler that receives the contact message,
  matches it to the pending invite by `telegram_id`, and stores it — this is
  the next piece of bot-side wiring to build.
- **Bot notifications**: only the "withdrawal requested" notification to the
  admin is wired. Other events (fee reminders, balance updates) are not yet
  sent.
- **Owner/superadmin dashboards**: role assignment and a flat client list
  work; richer analytics/org-chart views are not built yet.
- **Investment growth chart**: not implemented — `balance_history` would
  need to be populated on every balance change to drive it.

## Security note

This repo never contains real secrets. `backend/.env` and
`frontend/.env.local` are git-ignored — put real values only in your local
`.env` files and in Render/Vercel's dashboards.
