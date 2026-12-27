"""Candidate dashboard, interview scheduling and the admin overview (Modules 3 and 5)."""
import secrets

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models, schemas
from ..ai import service
from ..database import get_db
from ..security import require_hr

router = APIRouter(prefix="/api", tags=["candidates"], dependencies=[Depends(require_hr)])


def find_candidate(db, candidate_id):
    candidate = db.get(models.Candidate, candidate_id)
    if not candidate:
        raise HTTPException(404, "Candidate not found")
    return candidate


@router.get("/candidates")
def list_candidates(job_id: int | None = None, db: Session = Depends(get_db)):
    query = select(models.Candidate).order_by(models.Candidate.score.desc(), models.Candidate.id)
    if job_id:
        query = query.where(models.Candidate.job_id == job_id)
    return [schemas.candidate_json(c) for c in db.scalars(query)]


@router.get("/candidates/{candidate_id}")
def get_candidate(candidate_id: int, db: Session = Depends(get_db)):
    return schemas.candidate_json(find_candidate(db, candidate_id), detail=True)


@router.patch("/candidates/{candidate_id}")
def update_candidate(candidate_id: int, body: schemas.CandidateUpdate, db: Session = Depends(get_db)):
    candidate = find_candidate(db, candidate_id)
    for key, value in body.model_dump(exclude_none=True).items():
        setattr(candidate, key, value)
    db.commit()
    return schemas.candidate_json(candidate, detail=True)


@router.delete("/candidates/{candidate_id}", status_code=204)
def delete_candidate(candidate_id: int, db: Session = Depends(get_db)):
    db.delete(find_candidate(db, candidate_id))
    db.commit()


@router.post("/candidates/{candidate_id}/interview")
def schedule_interview(candidate_id: int, body: schemas.Schedule, db: Session = Depends(get_db)):
    """Create the interview (questions + private link), or change its time."""
    candidate = find_candidate(db, candidate_id)
    interview = candidate.interview
    if interview is None:
        questions, _ = service.make_questions(candidate.job)
        interview = models.Interview(candidate=candidate, token=secrets.token_urlsafe(24), questions=questions)
        db.add(interview)
        candidate.status = "interview_scheduled"
    elif interview.status == "completed":
        raise HTTPException(409, "This interview is already completed")
    interview.scheduled_at = body.scheduled_at
    db.commit()
    return schemas.interview_json(interview)


@router.get("/interviews")
def list_interviews(db: Session = Depends(get_db)):
    interviews = db.scalars(select(models.Interview).order_by(models.Interview.id.desc()))
    return [schemas.interview_json(i) for i in interviews]


@router.post("/interviews/{interview_id}/decision")
def decide(interview_id: int, body: schemas.Decision, db: Session = Depends(get_db)):
    """A human approves or rejects the AI recommendation. Nothing is decided automatically."""
    interview = db.get(models.Interview, interview_id)
    if not interview or not interview.report:
        raise HTTPException(404, "No report to review yet")
    interview.hr_decision = body.decision
    advises_advance = interview.report["recommendation"] == "advance"
    if body.decision == "approved" and interview.report["recommendation"] != "hold":
        interview.candidate.status = "selected" if advises_advance else "rejected"
    else:  # HR disagrees, or the advice was "hold": HR sets the status by hand
        interview.candidate.status = "interview_completed"
    db.commit()
    return schemas.interview_json(interview)


@router.get("/dashboard")
def dashboard(db: Session = Depends(get_db)):
    jobs = db.scalars(select(models.Job)).all()
    candidates = db.scalars(select(models.Candidate)).all()
    interviews = db.scalars(select(models.Interview)).all()

    def count(items, field, values):
        return {v: sum(getattr(i, field) == v for i in items) for v in values}

    recent = sorted(candidates, key=lambda c: c.id, reverse=True)[:6]
    return {
        "open_jobs": sum(j.status == "open" for j in jobs),
        "applicants": len(candidates),
        "screening": count(candidates, "screening_result", ["shortlisted", "under_review", "not_shortlisted"]),
        "interviews": count(interviews, "status", ["scheduled", "completed"]),
        "awaiting_review": sum(i.status == "completed" and i.hr_decision == "pending" for i in interviews),
        "recent": [schemas.candidate_json(c) for c in recent],
    }
