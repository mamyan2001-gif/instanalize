"""Parse Instagram official 'Download your information' ZIP exports."""

from __future__ import annotations

import json
import re
import zipfile
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path

_HREF_USER_RE = re.compile(r"instagram\.com/([A-Za-z0-9._]+)", re.I)


@dataclass
class ParsedInstagramExport:
    account_username: str | None
    followers: list[str]
    following_count: int = 0


class InstagramExportError(ValueError):
    pass


def _username_from_href(href: str) -> str | None:
    match = _HREF_USER_RE.search(href or "")
    return match.group(1).lower() if match else None


def _collect_from_string_list(entries: list) -> list[str]:
    names: list[str] = []
    for block in entries:
        if not isinstance(block, dict):
            continue
        for item in block.get("string_list_data") or []:
            if not isinstance(item, dict):
                continue
            value = (item.get("value") or "").strip()
            href = item.get("href") or ""
            name = value.lstrip("@").lower()
            if not name or name in {"followers", "following"}:
                from_href = _username_from_href(str(href))
                if from_href:
                    name = from_href
            if name and name not in names:
                names.append(name)
    return names


def _extract_followers_from_json(data: object) -> list[str]:
    if not isinstance(data, dict):
        return []

    if "relationships_followers" in data:
        return _collect_from_string_list(data.get("relationships_followers") or [])

    for key, value in data.items():
        if "follower" in key.lower() and isinstance(value, list):
            found = _collect_from_string_list(value)
            if found:
                return found

    return []


def _guess_account_username(zf: zipfile.ZipFile) -> str | None:
    candidates = [
        "personal_information/personal_information.json",
        "personal_information/profile_information.json",
        "account_information/accounts.json",
    ]
    for path in candidates:
        try:
            with zf.open(path) as fh:
                data = json.load(fh)
        except (KeyError, json.JSONDecodeError, OSError):
            continue
        if isinstance(data, dict):
            for key in ("username", "profile_username", "value"):
                val = data.get(key)
                if isinstance(val, str) and val.strip():
                    return val.strip().lstrip("@").lower()
            profile = data.get("profile_user") or data.get("profile")
            if isinstance(profile, list):
                for item in profile:
                    if isinstance(item, dict):
                        mapped = item.get("value") or item.get("string_map_data", {}).get("Username")
                        if isinstance(mapped, str) and mapped.strip():
                            return mapped.strip().lstrip("@").lower()
    return None


def parse_instagram_export_zip(source: bytes | Path) -> ParsedInstagramExport:
    """Read Meta export archive and return deduplicated follower usernames."""
    if isinstance(source, Path):
        zf = zipfile.ZipFile(source)
    else:
        zf = zipfile.ZipFile(BytesIO(source))

    with zf:
        account = _guess_account_username(zf)
        followers: list[str] = []
        following = 0

        for name in zf.namelist():
            lower = name.lower()
            if not lower.endswith(".json"):
                continue
            if "follower" not in lower and "connections" not in lower:
                continue
            if "following" in lower and "follower" not in lower:
                continue

            try:
                with zf.open(name) as fh:
                    payload = json.load(fh)
            except (json.JSONDecodeError, OSError):
                continue

            found = _extract_followers_from_json(payload)
            if found:
                followers = found
            if "following" in lower and isinstance(payload, dict):
                following = len(_collect_from_string_list(payload.get("relationships_following") or []))

        if not followers:
            for name in zf.namelist():
                if not name.lower().endswith(".json"):
                    continue
                try:
                    with zf.open(name) as fh:
                        payload = json.load(fh)
                except (json.JSONDecodeError, OSError):
                    continue
                found = _extract_followers_from_json(payload)
                if found:
                    followers = found
                    break

    if not followers:
        raise InstagramExportError(
            "No followers found in this file. Export again with Followers and following enabled (JSON)."
        )

    return ParsedInstagramExport(
        account_username=account,
        followers=followers,
        following_count=following,
    )
