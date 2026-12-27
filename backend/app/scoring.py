"""Matching score, calculated by fixed rules so every point can be explained.

The AI only reads facts from the resume. The score is worked out here:
    required skills 50 + preferred skills 10 + experience 25 + education 15 = 100
"""
from .ai.offline_provider import has_phrase
from .ai.prompts import DEGREES

SHORTLIST_AT = 70
REVIEW_AT = 45


def _match(wanted, skills, resume_text):
    listed = {s.lower() for s in skills}
    found = [w for w in wanted if w.lower() in listed or has_phrase(resume_text, w)]
    return found, [w for w in wanted if w not in found]


def _part(label, points, maximum, reason):
    return {"label": label, "points": points, "max": maximum, "reason": reason}


def score_candidate(job, profile, resume_text):
    """Return (score, breakdown, screening_result)."""
    parts = []

    for label, wanted, maximum in (
        ("Required skills", job.required_skills, 50),
        ("Preferred skills", job.preferred_skills, 10),
    ):
        found, missing = _match(wanted, profile["skills"], resume_text)
        points = round(maximum * len(found) / len(wanted)) if wanted else maximum
        reason = f"Found: {', '.join(found) or 'none'}" + (f". Missing: {', '.join(missing)}" if missing else "")
        parts.append(_part(label, points, maximum, reason if wanted else "None asked for"))

    years, needed = profile["experience_years"], job.min_experience
    points = 25 if years >= needed else round(25 * years / needed)
    parts.append(_part("Experience", points, 25, f"{years:g} years found, {needed:g} required"))

    have, need = DEGREES.index(profile["highest_degree"]), DEGREES.index(job.min_degree)
    meets_degree = have >= need
    points = 15 if meets_degree else 7 if have == need - 1 else 0
    parts.append(_part("Education", points, 15,
                       f"Highest degree: {profile['highest_degree']}, required: {job.min_degree}"))

    score = sum(p["points"] for p in parts)
    if score >= SHORTLIST_AT and meets_degree:
        result = "shortlisted"
    elif score >= REVIEW_AT:
        result = "under_review"
    else:
        result = "not_shortlisted"
    return score, parts, result
