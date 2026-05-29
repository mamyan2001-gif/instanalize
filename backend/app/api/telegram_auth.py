import hashlib
import hmac
import json
from urllib.parse import parse_qsl

from fastapi import Header, HTTPException

from app.config import get_settings
from app.schemas import TelegramUser


def validate_init_data(init_data: str, bot_token: str) -> dict:
    """Validate Telegram WebApp initData per official docs."""
    parsed = dict(parse_qsl(init_data, keep_blank_values=True))
    received_hash = parsed.pop("hash", None)
    if not received_hash:
        raise ValueError("Missing hash")

    data_check = "\n".join(f"{k}={v}" for k, v in sorted(parsed.items()))
    secret_key = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    calculated = hmac.new(secret_key, data_check.encode(), hashlib.sha256).hexdigest()
    if calculated != received_hash:
        raise ValueError("Invalid hash")
    return parsed


def get_telegram_user(x_telegram_init_data: str | None = Header(default=None)) -> TelegramUser:
    settings = get_settings()

    if settings.telegram_auth_skip:
        return TelegramUser(id=0, username="dev", first_name="Developer")

    if not x_telegram_init_data or not settings.bot_token:
        raise HTTPException(status_code=401, detail="Missing Telegram authentication")

    try:
        parsed = validate_init_data(x_telegram_init_data, settings.bot_token)
        user_json = parsed.get("user")
        if not user_json:
            raise ValueError("No user in init data")
        user = json.loads(user_json)
        return TelegramUser(
            id=int(user["id"]),
            username=user.get("username"),
            first_name=user.get("first_name"),
        )
    except Exception as exc:
        raise HTTPException(status_code=401, detail=f"Invalid Telegram auth: {exc}") from exc
