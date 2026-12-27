"""Try every AI task once with fictional data:  python ai_check.py"""
import logging
import time
from types import SimpleNamespace

from app.ai import service

logging.basicConfig(level=logging.WARNING, format="  ! %(message)s")


def timed(label, fn):
    start = time.time()
    result = fn()
    print(f"{label}: {time.time() - start:.0f}s", result, flush=True)
    return result


print("provider:", service.provider_name())
draft = timed("job", lambda: service.draft_job(
    "We need 2 Assistant Professors in Computer Science with a Master's degree and 2 years of teaching experience."))
job = SimpleNamespace(**{k: v for k, v in draft[0].items() if k not in ("reply", "is_hiring_request")})
timed("resume", lambda: service.extract_resume(job, "Asha Menon\nasha.menon@example.com\nM.Tech Computer Science, 2021\n"
      "Lecturer, 3 years teaching (2022-2025)\nSkills: Teaching, Research, Algorithms"))
questions = timed("questions", lambda: service.make_questions(job))[0]
timed("evaluation", lambda: service.evaluate_interview(
    job, questions, ["I taught algorithms to second year students and their pass rate improved."] * len(questions)))
