from functools import lru_cache
from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_BACKEND_DIR = Path(__file__).resolve().parent.parent
_ENV_FILES = (
    _BACKEND_DIR / ".env",
    _BACKEND_DIR.parent / ".env",
)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=tuple(str(p) for p in _ENV_FILES if p.exists()),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = "sqlite:///./data/app.db"
    bot_token: str = ""
    mini_app_url: str = "http://localhost:5173"
    cors_origins: str = "http://localhost:5173,https://web.telegram.org"

    # Instagram (set DEMO_MODE=false for real data)
    ig_username: str = ""  # @handle (optional if ig_email is set)
    ig_email: str = ""  # login email (preferred for login when set)
    ig_password: str = ""
    ig_session_id: str = ""  # optional server-only (instagrapi scripts; not used by the mini app)
    ig_session_path: str = "data/ig_session.json"
    ig_batch_size: int = 25
    ig_request_delay_sec: float = 0.6
    # minimal = follower-list fields only (no per-user profile GraphQL). full = slower, richer.
    ig_fetch_mode: str = "minimal"
    ig_db_batch_size: int = 500
    ig_progress_every: int = 250
    # 0 = no cap — fetch all followers reported on the profile (Instaloader)
    max_followers_per_job: int = 0
    demo_mode: bool = False

    # Official Instagram export uploads
    import_upload_dir: str = "data/imports"
    import_max_upload_mb: int = 100

    # Telegram WebApp auth
    telegram_auth_skip: bool = True  # set False in production

    @field_validator("ig_username", "ig_email", "ig_password", "ig_session_id", mode="before")
    @classmethod
    def strip_credentials(cls, v: object) -> object:
        if isinstance(v, str):
            return v.strip()
        return v

    def ig_login_id(self) -> str:
        """Email or username used for Instagram login."""
        return self.ig_email or self.ig_username


@lru_cache
def get_settings() -> Settings:
    return Settings()


def reload_settings() -> Settings:
    get_settings.cache_clear()
    return get_settings()
