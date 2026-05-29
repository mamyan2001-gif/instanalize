#!/usr/bin/env python3
"""Test Instaloader login with credentials from backend/.env."""

from __future__ import annotations

import os
import sys
from pathlib import Path
from urllib.parse import unquote

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))

from dotenv import load_dotenv

load_dotenv(BACKEND / ".env")

import instaloader

from app.services.instaloader_client import apply_instaloader_graphql_patch, get_instaloader_for_session

apply_instaloader_graphql_patch()


def _mask(s: str | None, show: int = 4) -> str:
    if not s:
        return "(empty)"
    if len(s) <= show:
        return "***"
    return s[:show] + "…"


def try_password_login(L: instaloader.Instaloader, username: str, password: str) -> bool:
    print(f"\n[1] Password login as @{username} …")
    try:
        L.login(username, password)
        print("    OK — password login succeeded")
        return True
    except instaloader.exceptions.BadCredentialsException:
        print("    FAIL — bad credentials")
    except instaloader.exceptions.TwoFactorAuthRequiredException:
        print("    FAIL — 2FA required (not configured)")
    except instaloader.exceptions.ConnectionException as e:
        print(f"    FAIL — connection: {e}")
    except Exception as e:
        print(f"    FAIL — {type(e).__name__}: {e}")
    return False


def try_session_file(L: instaloader.Instaloader, username: str) -> bool:
    session_dir = BACKEND / "data"
    session_dir.mkdir(parents=True, exist_ok=True)
    session_file = session_dir / f"session-{username}"
    print(f"\n[2] Load session file {session_file.name} …")
    try:
        L.load_session_from_file(username, str(session_file))
        print("    OK — session file loaded")
        return True
    except FileNotFoundError:
        print("    SKIP — no session file yet")
    except Exception as e:
        print(f"    FAIL — {type(e).__name__}: {e}")
    return False


def try_session_id_cookie(L: instaloader.Instaloader, username: str, session_id: str) -> bool:
    print(f"\n[3] Browser sessionid cookie ({_mask(session_id, 8)}) …")
    sid = unquote(session_id.strip())
    uid = sid.split(":")[0] if sid else ""
    try:
        for domain in (".instagram.com", "instagram.com"):
            L.context._session.cookies.set("sessionid", sid, domain=domain, path="/")
            if uid:
                L.context._session.cookies.set("ds_user_id", uid, domain=domain, path="/")
        L.context.username = username
        logged_as = L.test_login()
        me = instaloader.Profile.from_username(L.context, logged_as)
        print(f"    OK — logged in as @{me.username} ({me.full_name or 'no name'})")
        return True
    except Exception as e:
        print(f"    FAIL — {type(e).__name__}: {e}")
    return False


def smoke_test(L: instaloader.Instaloader, username: str) -> None:
    print(f"\n[4] Smoke test — own profile @{username} …")
    try:
        me = instaloader.Profile.from_username(L.context, username)
        print(f"    username: @{me.username}")
        print(f"    full_name: {me.full_name}")
        print(f"    followers: {me.followers:,}  following: {me.followees:,}  posts: {me.mediacount:,}")
        print(f"    is_private: {me.is_private}  is_business: {me.is_business_account}")
    except Exception as e:
        print(f"    FAIL — {type(e).__name__}: {e}")
        return

    print("\n[5] Fetch up to 5 followers of @instagram (public) …")
    try:
        target = instaloader.Profile.from_username(L.context, "instagram")
        count = 0
        for follower in target.get_followers():
            print(f"    - @{follower.username}")
            count += 1
            if count >= 5:
                break
        print(f"    OK — got {count} follower(s)")
    except Exception as e:
        print(f"    FAIL — {type(e).__name__}: {e}")


def main() -> int:
    username = (os.getenv("IG_USERNAME") or "").strip()
    password = os.getenv("IG_PASSWORD") or ""
    session_id = os.getenv("IG_SESSION_ID") or ""

    if not username:
        print("IG_USERNAME missing in .env")
        return 1

    print("Instaloader", instaloader.__version__)
    print(f"Account: @{username}  email: {_mask(os.getenv('IG_EMAIL'))}")

    logged_in = False
    L: instaloader.Instaloader | None = None
    session_id = os.getenv("IG_SESSION_ID", "").strip()
    if session_id:
        try:
            L = get_instaloader_for_session(session_id)
            logged_in = True
            print("\n[0] Instaloader session from .env …")
            print(f"    OK — @{L.test_login()}")
        except Exception as e:
            print(f"\n[0] Instaloader session from .env …\n    FAIL — {e}")
            L = None

    if not logged_in:
        L = instaloader.Instaloader(
            download_pictures=False,
            download_videos=False,
            download_video_thumbnails=False,
            download_geotags=False,
            download_comments=False,
            save_metadata=False,
            compress_json=False,
            quiet=True,
        )
        if try_session_file(L, username):
            logged_in = True
        elif password and try_password_login(L, username, password):
            session_path = BACKEND / "data" / f"session-{username}"
            L.save_session_to_file(str(session_path))
            print(f"    Saved session to {session_path.name}")
            logged_in = True
        elif session_id and try_session_id_cookie(L, username, session_id):
            logged_in = True

    if not L:
        return 1

    if not logged_in:
        print("\nNo login method succeeded.")
        return 1

    smoke_test(L, username)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
