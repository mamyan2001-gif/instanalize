from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class ICPRule(BaseModel):
    id: str
    type: Literal[
        "username_keywords",
        "username_negative",
        "bio_keywords",
        "bio_negative",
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
        # Legacy — ignored by scorer (not used with Instaloader pipeline)
        "bio_regex",
        "following_min",
        "following_max",
        "posts_max",
    ]
    enabled: bool = True
    weight: float = Field(default=10, ge=0, le=100)
    value: str | int | float | bool = ""


class ICPConfig(BaseModel):
    rules: list[ICPRule] = Field(default_factory=list)
    match_threshold: int = Field(default=70, ge=0, le=100)


class CreateJobRequest(BaseModel):
    target_username: str = Field(min_length=1, max_length=128)
    icp: ICPConfig


class JobSummary(BaseModel):
    id: int
    target_username: str
    status: str
    progress: int
    total_followers: int
    match_threshold: int
    matched_count: int = 0
    matched_percent: float = 0.0
    buckets: dict[str, int] = Field(default_factory=dict)
    error_message: str | None = None
    created_at: datetime | None = None
    completed_at: datetime | None = None

    model_config = {"from_attributes": True}


class FollowerOut(BaseModel):
    id: int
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
    score: float
    excluded: bool

    model_config = {"from_attributes": True}


class FollowersPage(BaseModel):
    items: list[FollowerOut]
    total: int
    page: int
    page_size: int


class TelegramUser(BaseModel):
    id: int
    username: str | None = None
    first_name: str | None = None
