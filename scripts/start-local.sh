#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
export PATH="${HOME}/.local/bin:${ROOT}/.tools/node-v22.22.0-darwin-arm64/bin:${PATH}"

echo "Starting API on http://localhost:8000"
cd "$ROOT/backend"
mkdir -p data
source .venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload &
API_PID=$!

echo "Starting Mini App on http://localhost:5173"
cd "$ROOT/miniapp"
[[ -f .env.local ]] || echo "VITE_API_URL=" > .env.local
npm run dev -- --host 0.0.0.0 --port 5173 &
WEB_PID=$!

trap "kill $API_PID $WEB_PID 2>/dev/null" EXIT
echo ""
echo "Open http://localhost:5173 in your browser"
echo "Press Ctrl+C to stop both servers"
wait
