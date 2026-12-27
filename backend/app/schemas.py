"""Request bodies, validated by Pydantic, and how rows are turned into JSON."""
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class Login(BaseModel):
    username: str
    password: str


class ChatMessage(BaseModel):
    message: str = Field(min_length=3, max_length=2000)
    draft: dict | None = None


class JobIn(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    department: str = Field("", max_length=120)
    openings: int = Field(1, ge=1, le=500)
    min_degree: Literal["none", "diploma", "bachelors", "masters", "phd"] = "none"
    min_experience: float = Field(0, ge=0, le=45)
    required_skills: list[str] = []
    preferred_skills: list[str] = []
    responsibilities: list[str] = []
    summary: str = ""
    status: Literal["open", "closed"] = "open"


class CandidateUpdate(BaseModel):
    screening_result: Literal["shortlisted", "under_review", "not_shortlisted"] | None = None
    status: Literal["screened", "interview_scheduled", "interview_completed", "selected", "rejected"] | None = None
    hr_note: str | None = Field(None, max_length=2000)


class Schedule(BaseModel):
    scheduled_at: datetime | None = None


class Submission(BaseModel):
    consent: bool
    answers: list[str]


class Decision(BaseModel):
    decision: Literal["approved", "rejected"]


def row(obj, *exclude):
    return {c.name: getattr(obj, c.name) for c in obj.__table__.columns if c.name not in exclude}


def job_json(job):
    return row(job) | {"applicants": len(job.candidates)}


def interview_json(interview):
    candidate = interview.candidate
    return row(interview) | {"candidate_name": candidate.name, "job_title": candidate.job.title}


def candidate_json(candidate, detail=False):
    data = row(candidate) if detail else row(candidate, "resume_text", "experience", "education", "score_breakdown")
    data["job_title"] = candidate.job.title
    data["interview"] = interview_json(candidate.interview) if candidate.interview else None
    return data
