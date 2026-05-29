"""Instaloader session + GraphQL patch (Instagram API doc_id changes)."""

from __future__ import annotations

import logging
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeout
from urllib.parse import unquote

import instaloader
from instaloader.instaloadercontext import InstaloaderContext

from app.services.ig_client import InstagramAuthError

logger = logging.getLogger(__name__)

_STALE_DOC_ID = "25980296051578533"
_FIXED_DOC_ID = "27937681195819736"
_EXTRA_VARS = {
    "__relay_internal__pv__PolarisWebSchoolsEnabledrelayprovider": False,
    "enable_integrity_filters": True,
}
_original_doc_id_query = InstaloaderContext.doc_id_graphql_query
_patch_applied = False


def apply_instaloader_graphql_patch() -> None:
    global _patch_applied
    if _patch_applied:
        return

    def _patched(self, doc_id, variables, referer=None):
        if doc_id == _STALE_DOC_ID:
            doc_id = _FIXED_DOC_ID
            variables = {**variables, **_EXTRA_VARS}
        return _original_doc_id_query(self, doc_id, variables, referer)

    InstaloaderContext.doc_id_graphql_query = _patched
    _patch_applied = True


def _new_loader() -> instaloader.Instaloader:
    apply_instaloader_graphql_patch()
    return instaloader.Instaloader(
        download_pictures=False,
        download_videos=False,
        download_video_thumbnails=False,
        download_geotags=False,
        download_comments=False,
        save_metadata=False,
        compress_json=False,
        quiet=True,
        iphone_support=False,
    )


def _apply_session_cookies(L: instaloader.Instaloader, session_id: str) -> None:
    sid = unquote(session_id.strip())
    if not sid:
        raise InstagramAuthError("Session cookie is empty.")
    uid = sid.split(":")[0] if sid else ""
    for domain in (".instagram.com", "instagram.com"):
        L.context._session.cookies.set("sessionid", sid, domain=domain, path="/")
        if uid:
            L.context._session.cookies.set("ds_user_id", uid, domain=domain, path="/")


def get_instaloader_for_session(session_id: str) -> instaloader.Instaloader:
    L = _new_loader()
    _apply_session_cookies(L, session_id)
    return L


def test_instagram_session(session_id: str, *, timeout_sec: float = 25) -> str:
    """Verify session with Instagram (used on save only — can take several seconds)."""

    def _run() -> str:
        L = get_instaloader_for_session(session_id)
        logged_as = L.test_login()
        if not logged_as:
            raise InstagramAuthError("Session cookie is invalid or expired.")
        return logged_as

    with ThreadPoolExecutor(max_workers=1) as pool:
        future = pool.submit(_run)
        try:
            return future.result(timeout=timeout_sec)
        except FuturesTimeout:
            raise InstagramAuthError(
                "Instagram verification timed out. Check your connection and try again."
            ) from None
        except InstagramAuthError:
            raise
        except Exception as exc:
            raise InstagramAuthError(f"Could not verify session: {exc}") from exc


def reset_instaloader_cache() -> None:
    """No-op — sessions are created per request (no global cache)."""
    return
