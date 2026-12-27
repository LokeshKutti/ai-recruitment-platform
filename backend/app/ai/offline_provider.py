"""Rule-based stand-in used when no API key is set, so the app still runs.

It is much weaker than a real model, and the screens say when it was used.
"""
import re

KNOWN_SKILLS = [
    "Python", "Java", "JavaScript", "TypeScript", "C++", "C#", "SQL", "React", "Angular", "Node.js",
    "Django", "FastAPI", "Flask", "PostgreSQL", "MySQL", "MongoDB", "HTML", "CSS", "Git", "Docker",
    "AWS", "Azure", "Machine Learning", "Deep Learning", "Data Structures", "Algorithms",
    "Operating Systems", "Computer Networks", "DBMS", "Teaching", "Research", "Communication",
    "Recruitment", "Excel", "Marketing", "Sales", "Accounting",
]

ROLE_SKILLS = {
    "professor": ["Teaching", "Research", "Data Structures", "Algorithms"],
    "python": ["Python", "SQL", "Git"],
    "react": ["React", "JavaScript", "HTML", "CSS"],
    "data": ["Python", "SQL", "Machine Learning"],
    "hr": ["Recruitment", "Communication", "Excel"],
}

DEGREE_PATTERNS = [
    ("phd", r"\bph\.?\s?d\b|\bdoctorate\b"),
    ("masters", r"\bmaster'?s?\b|\bm\.?\s?tech\b|\bm\.?sc\b|\bmca\b|\bmba\b|\bm\.e\.?\b"),
    ("bachelors", r"\bbachelor'?s?\b|\bb\.?\s?tech\b|\bb\.?sc\b|\bbca\b|\bb\.e\.?\b"),
    ("diploma", r"\bdiploma\b"),
]

WORD_NUMBERS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "ten": 10}


def has_phrase(text, phrase):
    return re.search(rf"(?<![\w+#]){re.escape(phrase.lower())}(?![\w+#])", text.lower()) is not None


def find_degree(text):
    for level, pattern in DEGREE_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            return level
    return "none"


def find_years(text):
    values = [float(v) for v in re.findall(r"(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)", text, re.IGNORECASE)]
    return max((v for v in values if v <= 45), default=0)


def draft_job(message, current=None):
    text = message.strip()
    if current is None and not re.search(r"\b(need|hire|hiring|looking|recruit|vacancy|opening|require)", text, re.I):
        return {"is_hiring_request": False, "reply": "Tell me who you want to hire, for example: "
                "'We need 2 Python developers with a Bachelor's degree and 1 year of experience.'"}

    job = dict(current or {
        "title": "", "department": "", "openings": 1, "min_degree": "none", "min_experience": 0,
        "required_skills": [], "preferred_skills": ["Communication"], "responsibilities": [], "summary": "",
    })

    count = re.search(r"\b(?:need|hire|require|for)\s+(\d+|one|two|three|four|five|six|ten)\b", text, re.I)
    if count:
        job["openings"] = WORD_NUMBERS.get(count[1].lower()) or int(count[1])

    title = re.search(
        r"\b(?:need|hire|hiring|recruit|require|looking for)\s+(?:\d+\s+|one\s+|two\s+|three\s+|an?\s+)?"
        r"(.+?)(?=\s+(?:in|with|who|having|for)\b|[.,]|$)", text, re.I,
    )
    if title and not current:
        job["title"] = re.sub(r"s$", "", title[1].strip()).title()

    department = re.search(r"\bin\s+([A-Z][A-Za-z ]+?)(?=\s+with\b|[.,]|$)", text)
    if department:
        job["department"] = department[1].strip()

    if find_degree(text) != "none":
        job["min_degree"] = find_degree(text)
    if find_years(text):
        job["min_experience"] = find_years(text)

    skills = [s for s in KNOWN_SKILLS if has_phrase(text, s)]
    for keyword, extra in ROLE_SKILLS.items():
        if has_phrase(job["title"], keyword):
            skills += extra
    job["required_skills"] = list(dict.fromkeys(job["required_skills"] + skills))

    job["title"] = job["title"] or "New Position"
    job["responsibilities"] = job["responsibilities"] or [
        f"Carry out the day-to-day duties of the {job['title']} role",
        "Work with the team and report progress to the department lead",
    ]
    job["summary"] = (
        f"We are hiring for the {job['title']} role ({job['openings']} opening(s))"
        f"{' in ' + job['department'] if job['department'] else ''}."
    )
    job["is_hiring_request"] = True
    job["reply"] = "I prepared a draft (offline mode, so please check every field before saving)."
    return job


def extract_resume(text, job_skills):
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    email = re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", text)
    phone = re.search(r"\+?\d[\d\s-]{8,}\d", text)
    candidates_skills = list(dict.fromkeys(job_skills + KNOWN_SKILLS))
    return {
        "name": lines[0][:100] if lines else "Unknown",
        "email": email[0].rstrip(".") if email else "",
        "phone": phone[0].strip() if phone else "",
        "education": [line for line in lines if find_degree(line) != "none"][:5],
        "highest_degree": find_degree(text),
        "experience_years": find_years(text),
        "experience": [line for line in lines if re.search(r"\b(19|20)\d{2}\b|\byears?\b", line, re.I)][:6],
        "skills": [s for s in candidates_skills if has_phrase(text, s)],
    }


def make_questions(title, skills):
    topics = (skills or ["your field"])[:3]
    questions = [
        {"question": f"Explain how you have used {topic} in your work or studies. Give one example.",
         "expected_points": [topic, "example", "result"]}
        for topic in topics
    ]
    questions += [
        {"question": "Describe a difficult problem you solved. What did you do?",
         "expected_points": ["problem", "action", "result"]},
        {"question": f"Why are you suitable for the role of {title}?",
         "expected_points": ["experience", "skills", title]},
    ]
    return questions


def evaluate(questions, answers):
    results = []
    for item, answer in zip(questions, answers):
        points = item["expected_points"]
        covered = [p for p in points if p.lower() in answer.lower()]
        length_score = min(len(answer.split()) / 60, 1) * 5
        score = round(length_score + 5 * len(covered) / max(len(points), 1))
        results.append({
            "score": score,
            "feedback": f"{len(answer.split())} words; mentions {len(covered)} of {len(points)} expected keywords.",
        })
    average = sum(r["score"] for r in results) / max(len(results), 1)
    return {
        "answers": results,
        "strengths": ["Answered every question"] if all(a.strip() for a in answers) else [],
        "gaps": ["Offline mode only counts length and keywords; HR should read the answers."],
        "summary": "Basic keyword check, not an AI judgement.",
        "recommendation": "advance" if average >= 7 else "hold" if average >= 4 else "do_not_advance",
    }
