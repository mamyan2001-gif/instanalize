# Developer notes

## Optional legacy scripts

These are **not** used by the Mini App export flow. They exist for local experiments with `DEMO_MODE=true` or Instaloader.

| Script | Purpose |
|--------|---------|
| `backend/scripts/ig_login.py` | Save instagrapi session file (dev only) |
| `backend/scripts/test_instaloader_login.py` | Debug Instaloader login |

Never commit `backend/.env`, session files, or downloaded exports.

## Environment files

```bash
cp .env.example backend/.env
cp .env.example miniapp/.env.local
```

Edit `backend/.env`:

- `BOT_TOKEN` — from [@BotFather](https://t.me/BotFather)
- `TELEGRAM_AUTH_SKIP=true` for browser-only dev
- `DEMO_MODE=true` only if you want synthetic follower data (no zip upload)

Leave `VITE_API_URL` empty in `miniapp/.env.local` so Vite proxies `/api` to port 8000.

## Telegram Mini App locally

The UI must be served over **HTTPS** inside Telegram. Use `./scripts/start-with-tunnel.sh` or ngrok pointing at the Vite dev server (port 5173).
