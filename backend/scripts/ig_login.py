#!/usr/bin/env python3
"""One-time Instagram login — saves session for Instanalize backend.

Usage (from backend/):
  cp ../.env.example ../.env   # then set IG_USERNAME, IG_PASSWORD
  source .venv/bin/activate
  pip install instagrapi==2.1.3
  python scripts/ig_login.py
"""

import os
import sys
from pathlib import Path

# Allow running from backend/ or repo root
BACKEND_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_ROOT))
os.chdir(BACKEND_ROOT)

from dotenv import load_dotenv

load_dotenv(BACKEND_ROOT.parent / ".env")
load_dotenv(BACKEND_ROOT / ".env")

login_id = os.getenv("IG_EMAIL", "").strip() or os.getenv("IG_USERNAME", "").strip()
password = os.getenv("IG_PASSWORD", "").strip()
session_path = Path(os.getenv("IG_SESSION_PATH", "data/ig_session.json"))
if not session_path.is_absolute():
    session_path = BACKEND_ROOT / session_path

if not login_id or not password:
    print("Set IG_EMAIL (or IG_USERNAME) and IG_PASSWORD in .env first.")
    sys.exit(1)

try:
    from instagrapi import Client
except ImportError:
    print("Install instagrapi: pip install instagrapi==2.1.3")
    sys.exit(1)

session_path.parent.mkdir(parents=True, exist_ok=True)
cl = Client()

if session_path.exists():
    cl.load_settings(session_path)
    print(f"Loaded existing session from {session_path}")

print(f"Logging in as {login_id}...")
try:
    cl.login(login_id, password)
except Exception as exc:
    print(f"Login failed: {exc}")
    print("If you use 2FA, approve the login on your phone and try again.")
    sys.exit(1)

cl.dump_settings(session_path)
print(f"Session saved to {session_path}")
print("Set DEMO_MODE=false in .env and restart the API.")
