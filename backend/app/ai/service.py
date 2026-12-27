"""The four AI tasks. Picks a provider and falls back to offline rules if it fails."""
import json
import logging

from .. import config
from . import claude_provider, gemini_provider, offline_provider, prompts

log = logging.getLogger("ai")


def provider_name():
    choice = config.AI_PROVIDER
    if choice == "auto":
        choice = "gemini" if config.GEMINI_API_KEY else "claude" if config.ANTHROPIC_API_KEY else "offline"
    return choice


def _run(system, prompt, schema, offline):
    """Return (result, name of what produced it)."""
    name = provider_name()
    if name != "offline":
        provider = {"gemini": gemini_provider, "claude": claude_provider}[name]
        try:
            return provider.generate_json(system, prompt, schema)  # (result, model used)
        except Exception as error:  # network, quota, bad key, bad JSON...
            log.warning("AI call failed, using offline rules: %s", error)
    return offline(), "offline"


def ocr_pdf(data):
    """Text of a scanned PDF, or '' when OCR is not available."""
    if provider_name() != "gemini":
        return ""
    try:
        return gemini_provider.read_scanned_pdf(data)
    except Exception as error:
        log.warning("OCR failed: %s", error)
        return ""


def draft_job(message, current=None):
    prompt = f"Current draft:\n{json.dumps(current)}\n\n" if current else ""
    return _run(
        prompts.JOB_SYSTEM, prompt + f"HR manager's message:\n{message}", prompts.JOB_SCHEMA,
        lambda: offline_provider.draft_job(message, current),
    )


def extract_resume(job, text):
    skills = job.required_skills + job.preferred_skills
    prompt = f"Job: {job.title}\nSkills of interest: {', '.join(skills)}\n\n<resume>\n{text}\n</resume>"
    return _run(
        prompts.RESUME_SYSTEM, prompt, prompts.RESUME_SCHEMA,
        lambda: offline_provider.extract_resume(text, skills),
    )


def make_questions(job):
    prompt = (
        f"Job: {job.title}\nDepartment: {job.department}\nRequired skills: {', '.join(job.required_skills)}\n"
        f"Responsibilities: {'; '.join(job.responsibilities)}"
    )
    result, source = _run(
        prompts.QUESTIONS_SYSTEM, prompt, prompts.QUESTIONS_SCHEMA,
        lambda: {"questions": offline_provider.make_questions(job.title, job.required_skills)},
    )
    return result["questions"][:5], source


def evaluate_interview(job, questions, answers):
    pairs = "\n\n".join(
        f"Q{i}: {q['question']}\nExpected points: {', '.join(q['expected_points'])}\nAnswer: {a}"
        for i, (q, a) in enumerate(zip(questions, answers), 1)
    )
    report, source = _run(
        prompts.EVALUATION_SYSTEM, f"Job: {job.title}\n\n<answers>\n{pairs}\n</answers>",
        prompts.EVALUATION_SCHEMA, lambda: offline_provider.evaluate(questions, answers),
    )
    if len(report["answers"]) != len(questions):
        report, source = offline_provider.evaluate(questions, answers), "offline"
    for item in report["answers"]:
        item["score"] = max(0, min(10, item["score"]))
    report["overall_score"] = round(10 * sum(a["score"] for a in report["answers"]) / len(questions))
    report["evaluated_by"] = source
    return report
