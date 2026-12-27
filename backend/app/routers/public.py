"""The candidate's side of the AI interview (Module 4). No HR login: the link is the key."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models, schemas
from ..ai import service
from ..database import get_db

router = APIRouter(prefix="/api/interview", tags=["interview"])


def find_interview(db, token, lock=False):
    query = select(models.Interview).where(models.Interview.token == token)
    interview = db.scalar(query.with_for_update() if lock else query)
    if not interview:
        raise HTTPException(404, "This interview link is not valid")
    return interview


@router.get("/{token}")
def open_interview(token: str, db: Session = Depends(get_db)):
    interview = find_interview(db, token)
    candidate = interview.candidate
    # The candidate never sees expected answers, scores or the report.
    return {
        "candidate_name": candidate.name,
        "job_title": candidate.job.title,
        "scheduled_at": interview.scheduled_at,
        "completed": interview.status == "completed",
        "questions": [q["question"] for q in interview.questions],
    }


@router.post("/{token}")
def submit(token: str, body: schemas.Submission, db: Session = Depends(get_db)):
    interview = find_interview(db, token, lock=True)
    if interview.status == "completed":
        raise HTTPException(409, "You have already submitted this interview")
    if not body.consent:
        raise HTTPException(400, "Consent is required before your answers can be saved")
    answers = [a.strip() for a in body.answers]
    if len(answers) != len(interview.questions) or not all(answers):
        raise HTTPException(400, "Please answer every question")
    if any(len(a) > 4000 for a in answers):
        raise HTTPException(400, "Each answer must be under 4000 characters")

    candidate = interview.candidate
    interview.answers = answers
    interview.consent_at = models.now()
    interview.report = service.evaluate_interview(candidate.job, interview.questions, answers)
    interview.status = "completed"
    interview.completed_at = models.now()
    candidate.status = "interview_completed"
    db.commit()
    return {"message": "Thank you. Your answers have been submitted."}
