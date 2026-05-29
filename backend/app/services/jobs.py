import json
import logging
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import AnalysisJob, FollowerResult, JobStatus, User
from app.schemas import ICPConfig
from app.services.ig_client import InstagramAuthError, InstagramFetchError
from app.services.ig_export_parser import InstagramExportError, parse_instagram_export_zip
from app.services.instagram import FollowerProfile, fetch_followers
from app.services.scorer import compute_buckets, score_profile
logger = logging.getLogger(__name__)


def _avatar_url(username: str) -> str:
    return f"https://ui-avatars.com/api/?name={username}&background=262626&color=fff&size=128"


def get_or_create_user(db: Session, telegram_id: int, username: str | None, first_name: str | None) -> User:
    user = db.query(User).filter(User.telegram_id == telegram_id).first()
    if user:
        if username:
            user.username = username
        if first_name:
            user.first_name = first_name
        db.commit()
        db.refresh(user)
        return user
    user = User(telegram_id=telegram_id, username=username, first_name=first_name)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def delete_job(db: Session, job: AnalysisJob) -> None:
    db.delete(job)
    db.commit()


def create_import_job(
    db: Session,
    user: User,
    target_username: str,
    icp: ICPConfig,
    followers: list[str],
) -> AnalysisJob:
    job = AnalysisJob(
        user_id=user.id,
        target_username=target_username.lstrip("@").strip().lower(),
        status=JobStatus.QUEUED,
        progress=0,
        icp_config_json=icp.model_dump_json(),
        match_threshold=icp.match_threshold,
    )
    db.add(job)
    db.commit()
    db.refresh(job)

    settings = get_settings()
    import_dir = Path(settings.import_upload_dir)
    import_dir.mkdir(parents=True, exist_ok=True)
    payload_path = import_dir / f"{job.id}.json"
    payload_path.write_text(json.dumps({"followers": followers}), encoding="utf-8")
    return job


def create_job(db: Session, user: User, target_username: str, icp: ICPConfig) -> AnalysisJob:
    job = AnalysisJob(
        user_id=user.id,
        target_username=target_username.lstrip("@").strip().lower(),
        status=JobStatus.QUEUED,
        progress=0,
        icp_config_json=icp.model_dump_json(),
        match_threshold=icp.match_threshold,
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def _profile_to_row(job_id: int, profile: FollowerProfile, icp: ICPConfig) -> FollowerResult:
    pdata = {
        "bio": profile.bio,
        "follower_count": profile.follower_count,
        "following_count": profile.following_count,
        "post_count": profile.post_count,
        "is_business": profile.is_business,
        "external_url": profile.external_url,
        "is_verified": profile.is_verified,
        "is_private": profile.is_private,
        "business_category": profile.business_category,
        "bio_hashtags": profile.bio_hashtags,
        "bio_mentions": profile.bio_mentions,
    }
    result = score_profile(pdata, icp)
    return FollowerResult(
        job_id=job_id,
        username=profile.username,
        full_name=profile.full_name,
        profile_pic_url=profile.profile_pic_url,
        bio=profile.bio,
        follower_count=profile.follower_count,
        following_count=profile.following_count,
        post_count=profile.post_count,
        is_business=profile.is_business,
        external_url=profile.external_url,
        is_verified=profile.is_verified,
        is_private=profile.is_private,
        business_category=profile.business_category,
        score=result.score,
        excluded=result.excluded,
    )


def _username_to_row(job_id: int, username: str, icp: ICPConfig) -> FollowerResult:
    pdata = {
        "username": username,
        "bio": "",
        "follower_count": 0,
        "following_count": 0,
        "post_count": 0,
        "is_business": False,
        "external_url": "",
        "is_verified": False,
        "is_private": False,
        "business_category": "",
        "bio_hashtags": [],
        "bio_mentions": [],
        "export_only": True,
    }
    result = score_profile(pdata, icp)
    return FollowerResult(
        job_id=job_id,
        username=username,
        full_name=None,
        profile_pic_url=_avatar_url(username),
        bio=None,
        follower_count=0,
        following_count=0,
        post_count=0,
        is_business=False,
        external_url=None,
        is_verified=False,
        is_private=False,
        business_category=None,
        score=result.score,
        excluded=result.excluded,
    )


def run_import_job(db: Session, job_id: int) -> None:
    job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id).first()
    if not job:
        return

    settings = get_settings()
    payload_path = Path(settings.import_upload_dir) / f"{job_id}.json"
    job.status = JobStatus.RUNNING
    job.progress = 10
    db.commit()

    try:
        if not payload_path.exists():
            raise InstagramExportError("Import data missing. Upload the export again.")

        payload = json.loads(payload_path.read_text(encoding="utf-8"))
        usernames = [u.strip().lower() for u in payload.get("followers") or [] if u.strip()]
        if not usernames:
            raise InstagramExportError("No followers in import file.")

        icp = ICPConfig.model_validate_json(job.icp_config_json)
        batch_size = max(settings.ig_db_batch_size, 50)
        pending: list[FollowerResult] = []
        total = len(usernames)

        def flush_batch() -> None:
            nonlocal pending
            if not pending:
                return
            db.add_all(pending)
            db.commit()
            pending = []

        job.progress = 20
        job.total_followers = total
        db.commit()

        for i, username in enumerate(usernames, start=1):
            pending.append(_username_to_row(job.id, username, icp))
            if len(pending) >= batch_size:
                flush_batch()
            if i % settings.ig_progress_every == 0 or i == total:
                job.progress = min(99, 20 + int((i / total) * 79))
                db.commit()

        flush_batch()
        job.total_followers = total
        job.progress = 100
        job.status = JobStatus.COMPLETED
        job.completed_at = datetime.now(timezone.utc)
        db.commit()
    except Exception as exc:
        logger.exception("Import job %s failed", job_id)
        job.status = JobStatus.FAILED
        job.error_message = str(exc)
        db.commit()
    finally:
        payload_path.unlink(missing_ok=True)


def parse_export_zip(data: bytes) -> tuple[str | None, list[str]]:
    parsed = parse_instagram_export_zip(data)
    return parsed.account_username, parsed.followers


def run_job(db: Session, job_id: int) -> None:
    job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id).first()
    if not job:
        return

    settings = get_settings()
    job.status = JobStatus.RUNNING
    job.progress = 5
    db.commit()

    try:
        icp = ICPConfig.model_validate_json(job.icp_config_json)
        batch_size = max(settings.ig_db_batch_size, 50)
        pending: list[FollowerResult] = []
        processed = 0
        fetch_total_estimate = 0

        def flush_batch() -> None:
            nonlocal pending
            if not pending:
                return
            db.add_all(pending)
            db.commit()
            pending = []

        def on_fetch_progress(done: int, total: int) -> None:
            nonlocal fetch_total_estimate
            if total <= 0:
                return
            fetch_total_estimate = total
            job.progress = min(40, 5 + int((done / total) * 35))
            db.commit()

        def on_profile(profile: FollowerProfile) -> None:
            nonlocal processed
            pending.append(_profile_to_row(job.id, profile, icp))
            processed += 1
            if len(pending) >= batch_size:
                flush_batch()
            if processed % settings.ig_progress_every == 0:
                total_est = fetch_total_estimate or processed
                job.total_followers = processed
                job.progress = min(94, 45 + int((processed / total_est) * 49))
                db.commit()

        if not settings.demo_mode:
            job.status = JobStatus.FAILED
            job.error_message = "Upload your Instagram data export in the Analyze tab."
            db.commit()
            return

        job.progress = 8
        db.commit()
        profiles = fetch_followers(
            job.target_username,
            limit=0,
            on_progress=on_fetch_progress,
        )
        for profile in profiles:
            on_profile(profile)

        flush_batch()
        job.total_followers = processed
        job.progress = 100
        job.status = JobStatus.COMPLETED
        job.completed_at = datetime.now(timezone.utc)
        db.commit()
    except (InstagramAuthError, InstagramFetchError) as exc:
        logger.warning("Job %s Instagram error: %s", job_id, exc)
        job.status = JobStatus.FAILED
        job.error_message = str(exc)
        db.commit()
    except Exception as exc:
        logger.exception("Job %s failed", job_id)
        job.status = JobStatus.FAILED
        job.error_message = str(exc)
        db.commit()


def job_summary(db: Session, job: AnalysisJob) -> dict:
    flat_scores = [
        row[0]
        for row in db.query(FollowerResult.score)
        .filter(FollowerResult.job_id == job.id, FollowerResult.excluded.is_(False))
        .all()
    ]
    matched = sum(1 for s in flat_scores if s >= job.match_threshold)
    total = len(flat_scores) or job.total_followers
    percent = round((matched / total) * 100, 1) if total else 0.0

    return {
        "id": job.id,
        "target_username": job.target_username,
        "status": job.status.value,
        "progress": job.progress,
        "total_followers": total,
        "match_threshold": job.match_threshold,
        "matched_count": matched,
        "matched_percent": percent,
        "buckets": compute_buckets(flat_scores),
        "error_message": job.error_message,
        "created_at": job.created_at,
        "completed_at": job.completed_at,
    }


def export_csv_rows(db: Session, job_id: int) -> list[dict]:
    rows = (
        db.query(FollowerResult)
        .filter(FollowerResult.job_id == job_id)
        .order_by(FollowerResult.score.desc())
        .all()
    )
    return [
        {
            "username": r.username,
            "profile_pic_url": r.profile_pic_url or "",
            "score": r.score,
            "excluded": r.excluded,
            "full_name": r.full_name or "",
            "bio": (r.bio or "").replace("\n", " "),
            "follower_count": r.follower_count,
            "is_verified": r.is_verified,
            "is_private": r.is_private,
            "business_category": r.business_category or "",
        }
        for r in rows
    ]
