"""Instagram follower fetch — demo generator or Instaloader (session cookie)."""

from __future__ import annotations

import hashlib
import logging
import random
import re
import time
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field

from app.config import get_settings
from app.services.ig_client import InstagramAuthError, InstagramFetchError
from app.services.instaloader_client import get_instaloader_for_session

logger = logging.getLogger(__name__)

NICHES = [
    ("founder", "Building in public | SaaS"),
    ("coach", "Business coach | DM for collabs"),
    ("creator", "Content creator | Armenia"),
    ("agency", "Digital marketing agency"),
    ("photographer", "Portrait & lifestyle"),
    ("fitness", "Personal trainer | Online programs"),
    ("fan", "Fan page — not affiliated"),
    ("crypto", "Web3 enthusiast"),
    ("designer", "UI/UX designer | Freelance"),
    ("student", "Student | Learning design"),
]


@dataclass
class FollowerProfile:
    username: str
    full_name: str | None
    profile_pic_url: str | None
    bio: str | None
    follower_count: int
    following_count: int
    post_count: int
    is_business: bool
    external_url: str | None
    is_verified: bool = False
    is_private: bool = False
    business_category: str | None = None
    bio_hashtags: list[str] = field(default_factory=list)
    bio_mentions: list[str] = field(default_factory=list)


def _avatar_url(username: str) -> str:
    seed = hashlib.md5(username.encode()).hexdigest()[:8]
    return f"https://api.dicebear.com/7.x/avataaars/svg?seed={seed}"


def generate_demo_followers(target_username: str, count: int) -> list[FollowerProfile]:
    rng = random.Random(hash(target_username) % (2**32))
    base = target_username.lower().replace(".", "")[:6] or "brand"
    profiles: list[FollowerProfile] = []

    for i in range(count):
        niche, bio_template = rng.choice(NICHES)
        uname = f"{base}_fan_{i}" if i % 7 == 0 else f"{niche}_{base}{i}"
        followers = rng.randint(50, 500_000)
        following = rng.randint(10, 5000)
        posts = rng.randint(0, 2000)
        is_business = niche in ("agency", "coach", "fitness", "photographer") and rng.random() > 0.3
        has_link = is_business or rng.random() > 0.6
        external = f"https://{uname}.com" if has_link else None
        bio = bio_template if rng.random() > 0.15 else ""
        tags = [niche, "armenia"] if rng.random() > 0.5 else [niche]
        mentions = [f"{base}partner"] if rng.random() > 0.7 else []

        profiles.append(
            FollowerProfile(
                username=uname,
                full_name=f"{uname.replace('_', ' ').title()}",
                profile_pic_url=_avatar_url(uname),
                bio=bio,
                follower_count=followers,
                following_count=following,
                post_count=posts,
                is_business=is_business,
                external_url=external,
                is_verified=rng.random() > 0.92,
                is_private=False,
                business_category="Entrepreneur" if is_business else None,
                bio_hashtags=tags,
                bio_mentions=mentions,
            )
        )
    return profiles


_HASHTAG_RE = re.compile(r"#(\w+)")
_MENTION_RE = re.compile(r"@([\w.]+)")


def _nested(node: dict, *keys: str, default=None):
    cur: object = node
    for key in keys:
        if not isinstance(cur, dict):
            return default
        cur = cur.get(key)
    return default if cur is None else cur


def _bio_from_node(node: dict) -> str:
    raw = node.get("biography")
    if isinstance(raw, str):
        return raw
    if isinstance(raw, dict):
        return str(raw.get("text") or "")
    return ""


def _parse_bio_tags(bio: str) -> tuple[list[str], list[str]]:
    if not bio:
        return [], []
    lowered = bio.lower()
    return _HASHTAG_RE.findall(lowered), _MENTION_RE.findall(lowered)


def _map_profile_minimal(node: dict, username_fallback: str = "") -> FollowerProfile:
    """Map Instaloader follower node without extra GraphQL (fast path)."""
    bio = _bio_from_node(node)
    hashtags, mentions = _parse_bio_tags(bio)
    uname = (node.get("username") or username_fallback or "").lower()
    follower_count = _nested(node, "edge_followed_by", "count", default=node.get("follower_count")) or 0
    post_count = _nested(node, "edge_owner_to_timeline_media", "count", default=node.get("media_count")) or 0
    following_count = _nested(node, "edge_follow", "count", default=node.get("following_count")) or 0
    category = node.get("business_category_name") or node.get("category")

    return FollowerProfile(
        username=uname,
        full_name=node.get("full_name") or None,
        profile_pic_url=_avatar_url(uname),
        bio=bio,
        follower_count=int(follower_count),
        following_count=int(following_count),
        post_count=int(post_count),
        is_business=bool(node.get("is_business_account") or node.get("is_business")),
        external_url=node.get("external_url") or None,
        is_verified=bool(node.get("is_verified")),
        is_private=bool(node.get("is_private")),
        business_category=str(category) if category else None,
        bio_hashtags=hashtags,
        bio_mentions=mentions,
    )


def _map_instaloader_profile(p) -> FollowerProfile:
    """Full profile fetch — triggers Instaloader metadata requests per follower (slow)."""
    return FollowerProfile(
        username=p.username,
        full_name=p.full_name or None,
        profile_pic_url=_avatar_url(p.username),
        bio=p.biography or "",
        follower_count=int(p.followers or 0),
        following_count=int(p.followees or 0),
        post_count=int(p.mediacount or 0),
        is_business=bool(p.is_business_account),
        external_url=p.external_url or None,
        is_verified=bool(p.is_verified),
        is_private=bool(p.is_private),
        business_category=(p.business_category_name or None) or None,
        bio_hashtags=list(p.biography_hashtags or []),
        bio_mentions=list(p.biography_mentions or []),
    )


def _map_follower_profile(p, *, fetch_mode: str) -> FollowerProfile:
    if fetch_mode == "full":
        return _map_instaloader_profile(p)
    node = getattr(p, "_node", None)
    if isinstance(node, dict):
        return _map_profile_minimal(node, getattr(p, "username", "") or "")
    return _map_instaloader_profile(p)


def _friendly_error(exc: Exception, target: str) -> str:
    name = type(exc).__name__
    text = str(exc).lower()
    if "not exist" in text or name == "ProfileNotExistsException":
        return f"Instagram user @{target} was not found."
    if "private" in text and "not followed" in text:
        return (
            f"@{target} is private. Use an Instagram account that follows them, "
            "or pick a public profile."
        )
    if "login" in text or name == "LoginRequiredException":
        return "Instagram session expired. Refresh IG_SESSION_ID from your browser."
    if "wait" in text or "rate" in text or "429" in text or "403" in text:
        return "Instagram rate limit — wait a few minutes and try again."
    return f"Instagram error: {exc}"


def _follower_cap(profile_followers: int, limit: int) -> int:
    """0 limit or 0 max_followers_per_job means fetch all followers on the profile."""
    settings = get_settings()
    reported = max(0, int(profile_followers or 0))
    hard = settings.max_followers_per_job
    if hard > 0 and limit > 0:
        return min(reported, hard, limit) if reported else min(hard, limit)
    if hard > 0:
        return min(reported, hard) if reported else hard
    if limit > 0:
        return min(reported, limit) if reported else limit
    return reported


def iter_followers(
    target_username: str,
    limit: int,
    *,
    session_id: str,
    on_progress: Callable[[int, int], None] | None = None,
    on_profile: Callable[[FollowerProfile], None] | None = None,
) -> Iterator[FollowerProfile]:
    import instaloader

    settings = get_settings()
    target = target_username.lstrip("@").strip().lower()

    if not session_id:
        raise InstagramAuthError(
            "Live Instagram fetch is disabled. Upload your data export in the app."
        )

    try:
        L = get_instaloader_for_session(session_id)
        profile = instaloader.Profile.from_username(L.context, target)
    except InstagramAuthError:
        raise
    except instaloader.exceptions.ProfileNotExistsException as exc:
        raise InstagramFetchError(f"Instagram user @{target} was not found.") from exc
    except instaloader.exceptions.PrivateProfileNotFollowedException as exc:
        raise InstagramFetchError(_friendly_error(exc, target)) from exc
    except Exception as exc:
        raise InstagramFetchError(_friendly_error(exc, target)) from exc

    if profile.is_private and not profile.followed_by_viewer:
        raise InstagramFetchError(
            f"@{target} is private. Log in with an account that follows them."
        )

    cap = _follower_cap(profile.followers, limit)
    fetch_mode = (settings.ig_fetch_mode or "minimal").strip().lower()
    logger.info(
        "Fetching up to %s followers for @%s (mode=%s, profile reports %s)",
        cap,
        target,
        fetch_mode,
        profile.followers,
    )

    count = 0
    progress_every = max(settings.ig_progress_every, 1)
    use_delay = fetch_mode == "full" and settings.ig_request_delay_sec > 0
    try:
        for idx, follower in enumerate(profile.get_followers()):
            if cap and idx >= cap:
                break
            try:
                mapped = _map_follower_profile(follower, fetch_mode=fetch_mode)
            except Exception as exc:
                logger.warning("Skip follower @%s: %s", getattr(follower, "username", "?"), exc)
                continue
            count += 1
            if on_profile:
                on_profile(mapped)
            else:
                yield mapped
            if use_delay and settings.ig_batch_size > 0 and count % settings.ig_batch_size == 0:
                time.sleep(settings.ig_request_delay_sec)
            if on_progress and count % progress_every == 0:
                total = cap or profile.followers or count
                on_progress(count, total)
    except Exception as exc:
        if count == 0:
            raise InstagramFetchError(_friendly_error(exc, target)) from exc
        logger.warning("Stopped follower fetch early after %s profiles: %s", count, exc)

    if on_progress:
        total = cap or count or profile.followers or 1
        on_progress(count, total)


def fetch_real_followers(
    target_username: str,
    limit: int,
    on_progress: Callable[[int, int], None] | None = None,
    session_id: str | None = None,
    on_profile: Callable[[FollowerProfile], None] | None = None,
) -> list[FollowerProfile]:
    if not session_id:
        raise InstagramAuthError(
            "Live Instagram fetch is disabled. Upload your data export in the app."
        )
    if on_profile:
        iter_followers(
            target_username,
            limit,
            session_id=session_id,
            on_progress=on_progress,
            on_profile=on_profile,
        )
        return []
    return list(
        iter_followers(
            target_username,
            limit,
            session_id=session_id,
            on_progress=on_progress,
        )
    )


def fetch_followers(
    target_username: str,
    limit: int,
    on_progress: Callable[[int, int], None] | None = None,
    session_id: str | None = None,
    on_profile: Callable[[FollowerProfile], None] | None = None,
) -> list[FollowerProfile]:
    settings = get_settings()
    if settings.demo_mode:
        hard = settings.max_followers_per_job
        if hard > 0 and limit > 0:
            demo_count = min(hard, limit, 500)
        elif hard > 0:
            demo_count = min(hard, 500)
        elif limit > 0:
            demo_count = min(limit, 500)
        else:
            demo_count = 500
        target = target_username.lstrip("@").strip().lower()
        logger.warning("DEMO_MODE is enabled — using synthetic data")
        return generate_demo_followers(target, demo_count)

    logger.info("Fetching followers via Instaloader for @%s (limit=%s)", target_username, limit)
    return fetch_real_followers(
        target_username,
        limit,
        on_progress=on_progress,
        session_id=session_id,
        on_profile=on_profile,
    )
