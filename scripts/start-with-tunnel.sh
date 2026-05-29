#!/usr/bin/env bash
# Start API + Mini App + public tunnel (for Telegram). Tunnel URL → dev-tunnel.url
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
export PATH="${HOME}/.local/bin:${ROOT}/.tools/node-v22.22.0-darwin-arm64/bin:${PATH}"

(lsof -ti:8000 2>/dev/null | xargs kill -9 2>/dev/null) || true
(lsof -ti:5173 2>/dev/null | xargs kill -9 2>/dev/null) || true
sleep 1

echo "Starting API on http://127.0.0.1:8000"
cd "$ROOT/backend"
mkdir -p data
source .venv/bin/activate
uvicorn app.main:app --host 127.0.0.1 --port 8000 &
API_PID=$!

echo "Starting Mini App on http://localhost:5173 (proxies /api → backend)"
cd "$ROOT/miniapp"
[[ -f .env.local ]] || echo "VITE_API_URL=" > .env.local
npm run dev -- --host 0.0.0.0 --port 5173 &
WEB_PID=$!

sleep 3
echo "Starting tunnel to port 5173…"
npx --yes localtunnel --port 5173 2>&1 | tee /dev/stderr | while read -r line; do
  if [[ "$line" == *"your url is:"* ]]; then
    url=$(echo "$line" | sed 's/.*your url is: //')
    echo "$url" > "$ROOT/dev-tunnel.url"
    echo ""
    echo "Telegram Mini App URL: $url"
    echo "Set MINI_APP_URL=$url in BotFather / bot env"
  fi
done &
TUNNEL_PID=$!

trap "kill $API_PID $WEB_PID $TUNNEL_PID 2>/dev/null" EXIT
echo "Press Ctrl+C to stop"
wait
