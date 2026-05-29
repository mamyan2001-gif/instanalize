import csv
import io
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, Query, Response, UploadFile
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.api.telegram_auth import get_telegram_user
from app.config import get_settings
from app.database import SessionLocal, get_db
from app.models import AnalysisJob, FollowerResult, User
from app.schemas import (
    CreateJobRequest,
    FollowerOut,
    FollowersPage,
    ICPConfig,
    JobSummary,
    TelegramUser,
)
from app.services.ig_export_parser import InstagramExportError
from app.services.jobs import (
    create_import_job,
    create_job,
    delete_job,
    export_csv_rows,
    get_or_create_user,
    job_summary,
    parse_export_zip,
    run_import_job,
    run_job,
)
router = APIRouter(prefix="/api")


def _run_job_background(job_id: int) -> None:
  db = SessionLocal()
  try:
    run_job(db, job_id)
  finally:
    db.close()


def _run_import_job_background(job_id: int) -> None:
  db = SessionLocal()
  try:
    run_import_job(db, job_id)
  finally:
    db.close()


@router.get("/health")
def health():
  return {"status": "ok"}


@router.post("/jobs/import", response_model=JobSummary)
async def create_import_analysis_job(
  background_tasks: BackgroundTasks,
  db: Annotated[Session, Depends(get_db)],
  tg_user: Annotated[TelegramUser, Depends(get_telegram_user)],
  file: UploadFile = File(...),
  icp: str = Form(...),
  account_username: str | None = Form(default=None),
):
  settings = get_settings()
  if not file.filename or not file.filename.lower().endswith(".zip"):
    raise HTTPException(status_code=400, detail="Upload your Instagram export as a .zip file.")

  raw = await file.read()
  max_bytes = settings.import_max_upload_mb * 1024 * 1024
  if len(raw) > max_bytes:
    raise HTTPException(
      status_code=400,
      detail=f"File is too large (max {settings.import_max_upload_mb} MB).",
    )
  if not raw:
    raise HTTPException(status_code=400, detail="The uploaded file is empty.")

  try:
    icp_config = ICPConfig.model_validate_json(icp)
  except ValueError as exc:
    raise HTTPException(status_code=400, detail="Invalid audience rules.") from exc

  try:
    detected_username, followers = parse_export_zip(raw)
  except InstagramExportError as exc:
    raise HTTPException(status_code=400, detail=str(exc)) from exc

  label = (account_username or detected_username or "export").lstrip("@").strip().lower()
  if not label:
    label = "export"

  user = get_or_create_user(db, _telegram_id(tg_user), tg_user.username, tg_user.first_name)
  job = create_import_job(db, user, label, icp_config, followers)
  background_tasks.add_task(_run_import_job_background, job.id)
  return JobSummary(**job_summary(db, job))


@router.post("/jobs", response_model=JobSummary)
def create_analysis_job(
  body: CreateJobRequest,
  background_tasks: BackgroundTasks,
  db: Annotated[Session, Depends(get_db)],
  tg_user: Annotated[TelegramUser, Depends(get_telegram_user)],
):
  settings = get_settings()
  if not settings.demo_mode:
    raise HTTPException(
      status_code=400,
      detail="Upload your Instagram data export (Analyze tab). Live scraping is disabled.",
    )
  user = get_or_create_user(db, _telegram_id(tg_user), tg_user.username, tg_user.first_name)
  job = create_job(db, user, body.target_username, body.icp)
  background_tasks.add_task(_run_job_background, job.id)
  return JobSummary(**job_summary(db, job))


@router.get("/jobs", response_model=list[JobSummary])
def list_jobs(
  db: Annotated[Session, Depends(get_db)],
  tg_user: Annotated[TelegramUser, Depends(get_telegram_user)],
  limit: int = Query(default=20, le=50),
):
  user = db.query(User).filter(User.telegram_id == _telegram_id(tg_user)).first()
  if not user:
    return []
  jobs = (
    db.query(AnalysisJob)
    .filter(AnalysisJob.user_id == user.id)
    .order_by(AnalysisJob.created_at.desc())
    .limit(limit)
    .all()
  )
  return [JobSummary(**job_summary(db, j)) for j in jobs]


@router.get("/jobs/{job_id}", response_model=JobSummary)
def get_job(
  job_id: int,
  db: Annotated[Session, Depends(get_db)],
  tg_user: Annotated[TelegramUser, Depends(get_telegram_user)],
):
  job = _get_user_job(db, job_id, tg_user)
  return JobSummary(**job_summary(db, job))


@router.delete("/jobs/{job_id}", status_code=204)
def delete_analysis_job(
  job_id: int,
  db: Annotated[Session, Depends(get_db)],
  tg_user: Annotated[TelegramUser, Depends(get_telegram_user)],
):
  job = _get_user_job(db, job_id, tg_user)
  delete_job(db, job)
  return Response(status_code=204)


@router.get("/jobs/{job_id}/followers", response_model=FollowersPage)
def list_followers(
  job_id: int,
  db: Annotated[Session, Depends(get_db)],
  tg_user: Annotated[TelegramUser, Depends(get_telegram_user)],
  page: int = Query(default=1, ge=1),
  page_size: int = Query(default=30, ge=1, le=100),
  min_score: float | None = None,
  max_score: float | None = None,
  search: str | None = None,
  exclude_excluded: bool = True,
  sort: str = Query(default="score_desc"),
):
  job = _get_user_job(db, job_id, tg_user)
  q = db.query(FollowerResult).filter(FollowerResult.job_id == job.id)
  if exclude_excluded:
    q = q.filter(FollowerResult.excluded.is_(False))
  if min_score is not None:
    q = q.filter(FollowerResult.score >= min_score)
  if max_score is not None:
    q = q.filter(FollowerResult.score <= max_score)
  if search:
    term = f"%{search.strip().lower()}%"
    q = q.filter(FollowerResult.username.ilike(term))

  total = q.count()
  if sort == "username_asc":
    q = q.order_by(FollowerResult.username.asc())
  else:
    q = q.order_by(FollowerResult.score.desc())

  items = q.offset((page - 1) * page_size).limit(page_size).all()
  return FollowersPage(
    items=[FollowerOut.model_validate(i) for i in items],
    total=total,
    page=page,
    page_size=page_size,
  )


@router.get("/jobs/{job_id}/export")
def export_job_csv(
  job_id: int,
  db: Annotated[Session, Depends(get_db)],
  tg_user: Annotated[TelegramUser, Depends(get_telegram_user)],
):
  _get_user_job(db, job_id, tg_user)
  rows = export_csv_rows(db, job_id)
  buffer = io.StringIO()
  writer = csv.DictWriter(
    buffer,
    fieldnames=[
        "username",
        "profile_pic_url",
        "score",
        "excluded",
        "full_name",
        "bio",
        "follower_count",
        "is_verified",
        "is_private",
        "business_category",
    ],
  )
  writer.writeheader()
  writer.writerows(rows)
  buffer.seek(0)
  return StreamingResponse(
    iter([buffer.getvalue()]),
    media_type="text/csv",
    headers={"Content-Disposition": f'attachment; filename="instanalize_followers_{job_id}.csv"'},
  )


DEV_TELEGRAM_ID = 1


def _telegram_id(tg_user: TelegramUser) -> int:
    return tg_user.id if tg_user.id else DEV_TELEGRAM_ID


def _get_user_job(db: Session, job_id: int, tg_user: TelegramUser) -> AnalysisJob:
    user = db.query(User).filter(User.telegram_id == _telegram_id(tg_user)).first()
    if not user:
        raise HTTPException(status_code=404, detail="Job not found")
    job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id, AnalysisJob.user_id == user.id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job
