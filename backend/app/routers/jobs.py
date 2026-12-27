"""AI HR assistant and job management (Module 1)."""
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models, resume, schemas, scoring
from ..ai import service
from ..database import get_db
from ..security import require_hr

router = APIRouter(prefix="/api", tags=["jobs"], dependencies=[Depends(require_hr)])


def find_job(db, job_id):
    job = db.get(models.Job, job_id)
    if not job:
        raise HTTPException(404, "Job not found")
    return job


@router.post("/assistant")
def assistant(body: schemas.ChatMessage):
    draft, source = service.draft_job(body.message, body.draft)
    reply = draft.pop("reply", "Here is the draft.")
    if not draft.pop("is_hiring_request", False):
        return {"reply": reply, "draft": body.draft, "source": source}
    return {"reply": reply, "draft": draft, "source": source}


@router.get("/jobs")
def list_jobs(db: Session = Depends(get_db)):
    jobs = db.scalars(select(models.Job).order_by(models.Job.id.desc()))
    return [schemas.job_json(job) for job in jobs]


@router.post("/jobs", status_code=201)
def create_job(body: schemas.JobIn, db: Session = Depends(get_db)):
    job = models.Job(**body.model_dump())
    db.add(job)
    db.commit()
    return schemas.job_json(job)


@router.get("/jobs/{job_id}")
def get_job(job_id: int, db: Session = Depends(get_db)):
    return schemas.job_json(find_job(db, job_id))


@router.put("/jobs/{job_id}")
def update_job(job_id: int, body: schemas.JobIn, db: Session = Depends(get_db)):
    job = find_job(db, job_id)
    for key, value in body.model_dump().items():
        setattr(job, key, value)
    for candidate in job.candidates:  # requirements changed, so re-score everyone
        profile = schemas.row(candidate)
        candidate.score, candidate.score_breakdown, candidate.screening_result = scoring.score_candidate(
            job, profile, candidate.resume_text
        )
    db.commit()
    return schemas.job_json(job)


@router.delete("/jobs/{job_id}", status_code=204)
def delete_job(job_id: int, db: Session = Depends(get_db)):
    db.delete(find_job(db, job_id))
    db.commit()


@router.post("/jobs/{job_id}/resumes", status_code=201)
def upload_resume(job_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Module 2: read the PDF, extract the facts, score them against the job."""
    job = find_job(db, job_id)
    text = resume.read_pdf(file.filename or "", file.file.read(resume.MAX_BYTES + 1))
    if any(c.resume_text == text for c in job.candidates):
        raise HTTPException(409, "This resume is already uploaded for this job")

    profile, source = service.extract_resume(job, text)
    score, breakdown, result = scoring.score_candidate(job, profile, text)
    profile["name"] = profile["name"].strip()[:200] or "Unknown"
    for key, limit in (("email", 200), ("phone", 50)):
        profile[key] = profile[key][:limit]

    candidate = models.Candidate(
        job=job, resume_filename=(file.filename or "resume.pdf")[:255], resume_text=text,
        score=score, score_breakdown=breakdown, screening_result=result, analysed_by=source, **profile,
    )
    db.add(candidate)
    db.commit()
    return schemas.candidate_json(candidate, detail=True)
