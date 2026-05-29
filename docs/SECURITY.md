# Security

## What never belongs in git

- `backend/.env`, `miniapp/.env.local`, or any file with real tokens
- Instagram `sessionid` cookies, passwords, or export `.zip` files
- SQLite/PostgreSQL dumps with user data
- `data/imports/`, `backend/data/`, session JSON files

This repository’s `.gitignore` excludes these paths. Before your first push, run:

```bash
git status
git check-ignore -v backend/.env   # should show a .gitignore rule
```

## If secrets were ever committed

1. Rotate the Telegram bot token ([@BotFather](https://t.me/BotFather)).
2. Change your Instagram password and revoke active sessions in account settings.
3. Remove secrets from git history (e.g. `git filter-repo`) or create a fresh repo without history.

## Production

- Set `TELEGRAM_AUTH_SKIP=false` and validate Telegram `initData` on every API request.
- Serve the Mini App and API over HTTPS.
- Store uploads outside the web root; enforce `IMPORT_MAX_UPLOAD_MB`.
- Use PostgreSQL with backups; do not expose the database port publicly.
