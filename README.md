# Instanalize

Telegram Mini App to score your Instagram **followers** against an ideal audience profile. Users upload Meta’s official [Download your information](https://accountscenter.instagram.com/info_and_permissions/dyi/) export (`.zip`), define username keyword rules, and export ranked results as CSV.

> **Privacy-first:** Analysis uses only data from *your* official export. No Instagram password, session cookie, or scraping flow in the product UI.

## Demo flow

```mermaid
flowchart LR
  A[Export JSON zip from Instagram] --> B[Upload in Mini App]
  B --> C[Parse followers from archive]
  C --> D[Score usernames vs ICP rules]
  D --> E[Filter and download CSV]
```

1. **Export** — Accounts Center → Download your information → JSON, include **Followers and following**. See [docs/EXPORT.md](docs/EXPORT.md).
2. **Upload** — Upload the `.zip` as delivered (do not unzip).
3. **Analyze** — Set include/exclude username keywords and match threshold.

Official exports list **usernames only** (not bios, counts, or verification). Rules match each `@handle`.

## Stack

| Layer | Tech |
|--------|------|
| Mini App | React, Vite, Framer Motion |
| API | FastAPI, SQLAlchemy |
| Bot | aiogram 3 |

## Quick start (local)

### Prerequisites

- Python 3.11+
- Node.js 18+

### 1. Environment

```bash
cp .env.example backend/.env
cp .env.example miniapp/.env.local
```

Edit `backend/.env`: set `BOT_TOKEN` from [@BotFather](https://t.me/BotFather). For browser-only dev, keep `TELEGRAM_AUTH_SKIP=true`.

### 2. Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
mkdir -p data data/imports
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 3. Mini App

```bash
cd miniapp
npm install
npm run dev
```

Open http://localhost:5173. With empty `VITE_API_URL`, Vite proxies `/api` to port 8000.

### 4. Telegram Bot (optional)

```bash
export BOT_TOKEN=...
export MINI_APP_URL=https://your-https-url
cd bot && pip install -r requirements.txt && python main.py
```

Telegram requires **HTTPS** for the Web App. Use `./scripts/start-with-tunnel.sh` or [ngrok](https://ngrok.com) and set the Web App URL in BotFather.

## API (main path)

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/api/jobs/import` | Multipart: `file` (.zip), `icp` (JSON rules), optional `account_username` |
| `GET` | `/api/jobs/{id}` | Job status and summary |
| `GET` | `/api/jobs/{id}/results` | Paginated scored followers |
| `GET` | `/api/jobs/{id}/export.csv` | CSV download |

`POST /api/jobs` (legacy scrape/demo) is available only when `DEMO_MODE=true`.

## Production checklist

1. `TELEGRAM_AUTH_SKIP=false`, valid `BOT_TOKEN`.
2. Host Mini App on HTTPS; set `MINI_APP_URL` and production `VITE_API_URL`.
3. `DEMO_MODE=false` (default) — export upload only.
4. `DATABASE_URL=postgresql://...` for persistent storage.
5. Tune `IMPORT_MAX_UPLOAD_MB` and `IMPORT_UPLOAD_DIR` as needed.

## Project layout

```text
backend/          FastAPI app, export parser, scorer
  app/services/   ig_export_parser.py, scorer.py, jobs.py
bot/              Telegram bot entry
miniapp/          Telegram Web App (React)
docs/             Export guide, dev notes, security
scripts/          Local dev helpers
```

## Publishing to GitHub (portfolio)

```bash
cd /path/to/instanalize
git init
git add .
git status   # confirm backend/.env and data/ are NOT listed
git commit -m "Initial public portfolio release"
git branch -M main
git remote add origin https://github.com/YOUR_USER/instanalize.git
git push -u origin main
```

Suggested repo description: *Telegram Mini App — score Instagram followers from your official Meta data export (privacy-friendly, no scraping).*

Add topics: `telegram`, `telegram-mini-app`, `fastapi`, `react`, `instagram`, `portfolio`.

## License

[MIT](LICENSE)

## Docs

- [Instagram export guide](docs/EXPORT.md)
- [Developer notes](docs/DEV.md)
- [Security](docs/SECURITY.md)
