from dataclasses import dataclass

from app.schemas import ICPConfig, ICPRule

# Deprecated rule types from legacy instagrapi configs — skipped silently.
DEPRECATED_RULE_TYPES = frozenset(
    {
        "bio_regex",
        "following_min",
        "following_max",
        "posts_max",
    }
)

# Not available in Meta "Download your information" follower exports (usernames only).
EXPORT_UNAVAILABLE_RULE_TYPES = frozenset(
    {
        "bio_hashtag",
        "bio_mention",
        "follower_min",
        "follower_max",
        "posts_min",
        "has_external_url",
        "is_business",
        "is_verified",
        "exclude_private",
        "business_category",
    }
)

NEGATIVE_RULE_TYPES = frozenset({"bio_negative", "username_negative", "exclude_private"})


@dataclass
class ScoreResult:
    score: float
    excluded: bool
    matched_rules: int
    total_weight: float


def _parse_keywords(value: str | int | float | bool) -> list[str]:
    if not isinstance(value, str):
        return []
    return [k.strip().lower() for k in value.split(",") if k.strip()]


def _bool_value(value: str | int | float | bool) -> bool:
    if isinstance(value, bool):
        return value
    return str(value).lower() in ("true", "1", "yes", "on")


def _rule_passes(rule: ICPRule, profile: dict) -> bool | None:
    """Return True/False if rule applies, None if rule disabled or deprecated."""
    if not rule.enabled or rule.type in DEPRECATED_RULE_TYPES:
        return None

    if profile.get("export_only") and rule.type in EXPORT_UNAVAILABLE_RULE_TYPES:
        return True

    bio = (profile.get("bio") or "").lower()
    username = (profile.get("username") or "").lower()
    followers = profile.get("follower_count", 0)
    posts = profile.get("post_count", 0)
    is_business = profile.get("is_business", False)
    external_url = profile.get("external_url") or ""
    is_verified = profile.get("is_verified", False)
    is_private = profile.get("is_private", False)
    business_category = (profile.get("business_category") or "").lower()
    bio_hashtags = [h.lower() for h in profile.get("bio_hashtags") or []]
    bio_mentions = [m.lower() for m in profile.get("bio_mentions") or []]

    match rule.type:
        case "bio_keywords" | "username_keywords":
            keywords = _parse_keywords(rule.value)
            if not keywords:
                return True
            return any(k in bio or k in username for k in keywords)
        case "bio_negative" | "username_negative":
            keywords = _parse_keywords(rule.value)
            if not keywords:
                return True
            return not any(k in bio or k in username for k in keywords)
        case "bio_hashtag":
            keywords = _parse_keywords(rule.value)
            if not keywords:
                return True
            return any(k in bio_hashtags or f"#{k}" in bio for k in keywords)
        case "bio_mention":
            keywords = _parse_keywords(rule.value)
            if not keywords:
                return True
            return any(k in bio_mentions or f"@{k}" in bio for k in keywords)
        case "follower_min":
            return followers >= int(rule.value or 0)
        case "follower_max":
            return followers <= int(rule.value or 0)
        case "posts_min":
            return posts >= int(rule.value or 0)
        case "has_external_url":
            want = _bool_value(rule.value)
            has_url = bool(str(external_url).strip())
            return has_url if want else not has_url
        case "is_business":
            want = _bool_value(rule.value)
            return is_business == want
        case "is_verified":
            want = _bool_value(rule.value)
            return is_verified == want
        case "exclude_private":
            return not is_private
        case "business_category":
            keywords = _parse_keywords(rule.value)
            if not keywords:
                return True
            return any(k in business_category for k in keywords)
        case _:
            return None


def score_profile(profile: dict, icp: ICPConfig) -> ScoreResult:
    """Score a profile 0–100 from weighted ICP rules. Negative rules can exclude."""
    active_rules = [
        r for r in icp.rules if r.enabled and r.type not in DEPRECATED_RULE_TYPES
    ]
    if not active_rules:
        return ScoreResult(score=100.0, excluded=False, matched_rules=0, total_weight=0)

    for rule in active_rules:
        if rule.type in NEGATIVE_RULE_TYPES:
            passed = _rule_passes(rule, profile)
            if passed is False:
                return ScoreResult(score=0.0, excluded=True, matched_rules=0, total_weight=0)

    total_weight = sum(r.weight for r in active_rules if r.type not in NEGATIVE_RULE_TYPES)
    if total_weight <= 0:
        return ScoreResult(score=0.0, excluded=False, matched_rules=0, total_weight=0)

    earned = 0.0
    matched = 0
    for rule in active_rules:
        if rule.type in NEGATIVE_RULE_TYPES:
            continue
        passed = _rule_passes(rule, profile)
        if passed:
            earned += rule.weight
            matched += 1

    score = round(min(100.0, (earned / total_weight) * 100.0), 1)
    return ScoreResult(
        score=score,
        excluded=False,
        matched_rules=matched,
        total_weight=total_weight,
    )


def compute_buckets(scores: list[float]) -> dict[str, int]:
    buckets = {"90-100": 0, "70-89": 0, "50-69": 0, "30-49": 0, "0-29": 0}
    for s in scores:
        if s >= 90:
            buckets["90-100"] += 1
        elif s >= 70:
            buckets["70-89"] += 1
        elif s >= 50:
            buckets["50-69"] += 1
        elif s >= 30:
            buckets["30-49"] += 1
        else:
            buckets["0-29"] += 1
    return buckets
