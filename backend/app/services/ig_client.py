"""Instagram session client (instagrapi)."""

from __future__ import annotations

import logging
import threading
from pathlib import Path

from app.config import get_settings

logger = logging.getLogger(__name__)

_lock = threading.Lock()
_client = None


class InstagramAuthError(Exception):
    """Instagram login / session not configured."""


class InstagramFetchError(Exception):
    """Instagram API error while fetching data."""


def _session_path() -> Path:
    settings = get_settings()
    path = Path(settings.ig_session_path)
    if not path.is_absolute():
        path = Path(__file__).resolve().parent.parent.parent / path
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def _verify_session(cl) -> None:
    cl.account_info()


def get_instagram_client():
    """Return a logged-in instagrapi Client (singleton per process)."""
    global _client

    settings = get_settings()
    session_file = _session_path()
    session_id = settings.ig_session_id.strip()
    login_id = settings.ig_login_id()
    has_password = bool(login_id and settings.ig_password)

    if not session_id and not has_password and not session_file.exists():
        raise InstagramAuthError(
            "Instagram is not configured (DEMO_MODE legacy path only). "
            "See docs/DEV.md for optional Instaloader scripts."
        )

    with _lock:
        if _client is not None:
            return _client

        try:
            from instagrapi import Client
        except ImportError as exc:
            raise InstagramAuthError(
                "instagrapi is not installed. Run: pip install instagrapi==2.1.3 Pillow"
            ) from exc

        cl = Client()
        errors: list[str] = []

        # 1) Reuse saved session file
        if session_file.exists():
            try:
                cl.load_settings(session_file)
                _verify_session(cl)
                logger.info("Instagram: using saved session file")
                _client = cl
                return _client
            except Exception as exc:
                errors.append(f"saved session: {exc}")
                cl = Client()

        # 2) Browser session id (manual login — no password API call)
        if session_id:
            try:
                cl.login_by_sessionid(session_id)
                _verify_session(cl)
                cl.dump_settings(session_file)
                logger.info("Instagram: logged in via IG_SESSION_ID")
                _client = cl
                return _client
            except Exception as exc:
                errors.append(f"session id: {exc}")
                cl = Client()

        # 3) Email/username + password
        if has_password:
            try:
                if session_file.exists():
                    try:
                        cl.load_settings(session_file)
                    except Exception:
                        pass
                cl.login(login_id, settings.ig_password)
                _verify_session(cl)
                cl.dump_settings(session_file)
                logger.info("Instagram: logged in with password")
                _client = cl
                return _client
            except Exception as exc:
                errors.append(f"password login: {exc}")

        detail = " | ".join(errors) if errors else "no credentials"
        raise InstagramAuthError(
            f"Could not connect to Instagram ({detail}). "
            "If password login is blocked, log in at instagram.com in your browser "
            "See docs/DEV.md for optional session-based dev login."
        )


