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
  `TELEGRAM_MINI_APP_SHORT_NAME`, `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`,
  `CORS_ALLOW_ORIGINS` (your Vercel URL) as environment variables in the
  Railway dashboard — never commit real values. Railway assigns a public
  domain under Settings → Networking once deployed.
- **Telegram Mini App short name**: in BotFather, run `/newapp` on your bot,
  set its URL to your Vercel deployment, and give it a short name (e.g.
  `app`). Without this, invite links (`t.me/<bot>?startapp=...`) only open a
  chat with the bot instead of launching the Mini App directly — set
  `TELEGRAM_MINI_APP_SHORT_NAME` to that short name so generated invite
  links become `t.me/<bot>/<short_name>?startapp=...`.
- Render or Fly.io work the same way if you'd rather use one of those
  instead of Railway.

## Registering the Telegram webhook

The `/api/v1/telegram/webhook` endpoint only receives updates once Telegram
is told to send them there. A claimed invite stays stuck in "claimed" and
never becomes a real client (the admin never sees them in their client
list) until this is done, because the client record is only created when
that webhook delivers the invitee's shared phone number. Register it once
per deployment by calling, from your own machine (never share your bot
token with anyone else):

```
curl "https://api.telegram.org/bot<TELEGRAM_BOT_TOKEN>/setWebhook?url=<RAILWAY_BACKEND_URL>/api/v1/telegram/webhook&secret_token=<TELEGRAM_WEBHOOK_SECRET>"
```

Then check it took effect:

```
curl "https://api.telegram.org/bot<TELEGRAM_BOT_TOKEN>/getWebhookInfo"
```

`url` should match your backend and `last_error_message` should be empty.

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
